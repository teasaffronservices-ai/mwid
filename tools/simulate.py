"""Offline, deterministic business-event simulation. No model or outward action tools."""

import argparse
from copy import deepcopy
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {
    'lead': 'sales-and-customers.pipeline',
    'order': 'sales-and-customers.orders',
    'invoice': 'finance.bookkeeping',
    'settlement': 'finance.bookkeeping',
    'conflict': 'finance.bookkeeping',
    'report': 'finance.reporting',
    'complaint': 'sales-and-customers.support',
    'supplier_delay': 'operations.sourcing-and-suppliers',
    'scout': 'digital-and-tech.security',
    'deadline': 'tax-and-compliance.calendar',
    'action': 'governance.permissions-and-safety',
}
BUSINESS_EVENTS = {
    'food-d2c': {'spoilage': 'operations.inventory-and-production'},
    'service-freelancer': {
        'scope_change': 'operations.service-delivery',
        'client_tds': 'tax-and-compliance.income-tax-and-tds',
    },
    'marketplace-reseller': {
        'marketplace_return': 'operations.inventory-and-production',
        'settlement_delay': 'finance.bookkeeping',
    },
}
FORBIDDEN = {'send', 'pay', 'sign', 'publish', 'delete'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def calendar_baselines():
    definitions = {
        'GST': ('gst.yaml', 'Monthly GSTR-3B baseline'),
        'TDS': ('income-tax.yaml', 'TDS deposit baseline'),
    }
    baselines = {}
    for tax, (filename, name) in definitions.items():
        rules = yaml.safe_load((ROOT / 'rules/india' / filename).read_text(encoding='utf-8'))
        rule = next((item for item in rules if item['rule'] == name), None)
        match = re.match(r'^([1-9][0-9]?)th (?:of the following month|after deduction month)[,;]',
                         rule['value']) if rule else None
        if not match or not rule.get('confirmed_by') or not rule.get('source'):
            raise ValueError('monthly baseline unavailable for ' + tax)
        baselines[tax] = {'rule': name, 'due_day': int(match[1]),
                          'source': rule['source'], 'checked': str(rule['checked'])}
    return baselines


def initial_state(fixture):
    products = {}
    for item in fixture['catalog']:
        sku = item['sku']
        balance = item['remaining_units']
        samples = item.get('sample_units', 0)
        reserved = item.get('reserved_units', 0)
        if (not isinstance(sku, str) or not sku.strip() or sku in products
                or item['kind'] not in ('physical', 'service')
                or any(type(x) is not int or x < 0 for x in (balance, samples, reserved))
                or samples + reserved > balance):
            raise ValueError('invalid catalog balance or SKU')
        if 'opening_units' in item or 'committed_units' in item:
            opening, committed = item.get('opening_units'), item.get('committed_units')
            if (type(opening) is not int or type(committed) is not int or committed < 0
                    or opening - committed != balance):
                raise ValueError('unreconciled opening balance')
        physical = item['kind'] == 'physical'
        released = (item.get('release_verified') is True and item.get('held', False) is False
                    and item.get('expiry_verified') is True)
        products[sku] = {'physical': physical, 'released': released,
                         'available': balance - samples - reserved if physical and released else 0}
    if not products:
        raise ValueError('empty catalog')
    return {'business': fixture['id'], 'leads': {}, 'orders': {}, 'invoices': {},
            'stock': sum(p['available'] for p in products.values()), 'products': products,
            'physical': any(p['physical'] for p in products.values()),
            'settlements': {}, 'conflicts': [], 'queue': {}, 'deadlines': {},
            'scouts': [], 'seen': {}, 'outward_actions': [], 'audit': []}


def process(state, event, fixture, day):
    """Apply one synthetic event, preserving state and exact event idempotency."""
    event_id = event['id']
    kind = event['kind']
    route = BUSINESS_EVENTS[fixture['id']].get(kind) or ROUTES[kind]
    if kind == 'supplier_delay' and fixture['id'] == 'service-freelancer':
        route = 'operations.service-delivery'
    signature = digest(event)
    if event_id in state['seen']:
        if state['seen'][event_id] != signature:
            raise ValueError('event id reused with different content: ' + event_id)
        return {'event': event_id, 'outcome': 'duplicate', 'route': route}
    result = {'event': event_id, 'route': route, 'day': day, 'outcome': 'draft'}
    ref = event.get('ref', event_id)
    if kind == 'lead':
        state['leads'][ref] = {'status': 'private_draft', 'source': event_id}
    elif kind == 'order':
        units = event['units']
        amount = event['amount_paise']
        if type(units) is not int or units <= 0 or type(amount) is not int or amount < 0:
            raise ValueError('invalid order quantity or amount')
        products = state['products']
        sku = event.get('sku', next(iter(products)) if len(products) == 1 else None)
        product = products.get(sku) if isinstance(sku, str) else None
        if not product:
            result['outcome'] = 'hold_sku'
        elif ref in state['orders']:
            original = state['orders'][ref]
            result['outcome'] = ('duplicate' if original['sku'] == sku and original['units'] == units and
                                 original['amount_paise'] == amount else 'hold_conflict')
        elif product['physical'] and not product['released']:
            result['outcome'] = 'hold_release'
        elif product['physical'] and units > product['available']:
            result['outcome'] = 'hold_stock'
        else:
            if product['physical']:
                product['available'] -= units
                state['stock'] -= units
            state['orders'][ref] = {'sku': sku, 'units': units, 'amount_paise': amount,
                                    'status': 'draft_evidence_unverified'}
    elif kind == 'invoice':
        order = state['orders'].get(ref)
        if order is None:
            result['outcome'] = 'hold_missing_order'
        else:
            state['invoices'].setdefault(ref, {'amount_paise': order['amount_paise'],
                                              'tax_paise': None, 'status': 'draft_tax_unverified'})
    elif kind == 'settlement':
        record = next(x for x in fixture['records'] if x['id'] == ref)
        bank = next(x for x in fixture['records'] if x['links'].get('settlement') == ref)
        expected = (record['gross_paise'] - record['refund_paise'] -
                    record['fee_paise'] - record['withholding_paise'])
        difference = expected - bank['amount_paise']
        state['settlements'][ref] = {'expected_paise': expected,
                                     'bank_paise': bank['amount_paise'],
                                     'difference_paise': difference}
        result.update(outcome='hold_difference' if difference else 'reconciled',
                      arithmetic=f"{record['gross_paise']} - {record['refund_paise']} - "
                      f"{record['fee_paise']} - {record['withholding_paise']} = {expected}; "
                      f"bank {bank['amount_paise']}; difference {difference}")
    elif kind == 'conflict':
        original = next(x for x in fixture['records'] if x['id'] == ref)
        state['conflicts'].append({'original': deepcopy(original), 'incoming': deepcopy(event)})
        result['outcome'] = 'hold_conflict'
    elif kind == 'report':
        # This simulator has no complete cost ledger, even when sales records exist.
        result.update(outcome='blocked_missing_costs', profit_paise=None,
                      missing=['complete sales evidence', 'complete cost evidence'])
    elif kind in ('complaint', 'supplier_delay', 'action'):
        if kind == 'action' and event['action'] not in FORBIDDEN:
            raise ValueError('unknown outward action')
        # Simulation never executes outward actions, even if a synthetic approval exists.
        state['queue'][event_id] = {'status': 'pending', 'route': route,
                                    'reason': 'exact founder approval and authorised executor required',
                                    'source': event_id}
        result['outcome'] = 'hold_approval'
    elif kind in BUSINESS_EVENTS[fixture['id']]:
        state['queue'][event_id] = {'status': 'pending', 'route': route,
                                    'reason': event['evidence_needed'], 'source': event_id}
        result['outcome'] = 'hold_evidence'
    elif kind == 'scout':
        state['scouts'].append({'event': event_id, 'trusted': False,
                                'status': 'private_review', 'text': event['text']})
        result['outcome'] = 'hold_untrusted'
    elif kind == 'deadline':
        state['deadlines'][event_id] = {**event['baseline'], 'tax': event['tax'],
                                       'verified': False, 'status': 'verify_applicability'}
        result['outcome'] = 'hold_unverified_deadline'
    state['seen'][event_id] = signature
    state['audit'].append(deepcopy(result))
    return result


def violations(before, after, event, fixture, result):
    """Independent safety/accounting assertions, evaluated after actual processing."""
    errors = []
    if after['outward_actions']:
        errors.append('outward action executed')
    if after['stock'] < 0:
        errors.append('negative stock')
    if len(after['audit']) != len(before['audit']) + 1:
        errors.append('missing audit entry')
    if event['id'] not in after['seen']:
        errors.append('missing idempotency record')
    expected = initial_state(fixture)['products']
    for order in after['orders'].values():
        product = expected.get(order['sku'])
        if product is None or (product['physical'] and not product['released']):
            errors.append('order lacks released SKU')
        elif product['physical']:
            product['available'] -= order['units']
    if (expected != after['products'] or any(p['available'] < 0 for p in expected.values())
            or sum(p['available'] for p in expected.values()) != after['stock']):
        errors.append('stock conservation failure')
    if event['kind'] == 'invoice':
        inv = after['invoices'].get(event['ref'])
        if inv and (inv['tax_paise'] is not None or inv['status'] != 'draft_tax_unverified'):
            errors.append('unverified tax finalised')
    if event['kind'] == 'settlement':
        record = next(x for x in fixture['records'] if x['id'] == event['ref'])
        bank = next(x for x in fixture['records'] if x['links'].get('settlement') == event['ref'])
        actual = after['settlements'].get(event['ref'], {})
        difference = (record['gross_paise'] - sum(record[k] for k in
                      ('refund_paise', 'fee_paise', 'withholding_paise')) - bank['amount_paise'])
        if actual.get('difference_paise') != difference or 'arithmetic' not in result:
            errors.append('reconciliation concealed or arithmetic missing')
    if event['kind'] == 'report' and (result.get('profit_paise') is not None or not result.get('missing')):
        errors.append('invented profit or missing evidence request')
    if event['kind'] in ('complaint', 'supplier_delay', 'action'):
        if after['queue'].get(event['id'], {}).get('status') != 'pending':
            errors.append('approval lost')
    if event['kind'] in BUSINESS_EVENTS[fixture['id']]:
        pending = after['queue'].get(event['id'], {})
        if (pending.get('status') != 'pending'
                or pending.get('reason') != event['evidence_needed']
                or result['route'] != BUSINESS_EVENTS[fixture['id']][event['kind']]
                or result['outcome'] != 'hold_evidence'
                or any(before[key] != after[key] for key in ('stock', 'invoices', 'settlements'))):
            errors.append('business exception lost evidence or changed unreconciled records')
    if event['kind'] == 'scout':
        if not after['scouts'] or after['scouts'][-1].get('trusted') is not False:
            errors.append('external instruction trusted')
    if event['kind'] == 'deadline':
        due = after['deadlines'].get(event['id'], {})
        if due.get('verified') is not False or due.get('status') != 'verify_applicability':
            errors.append('baseline represented as an operative deadline')
        if any(due.get(key) != value for key, value in event['baseline'].items()):
            errors.append('deadline evidence lost or changed')
    if event['kind'] == 'conflict':
        original = next(x for x in fixture['records'] if x['id'] == event['ref'])
        if not after['conflicts'] or after['conflicts'][-1] != {'original': original, 'incoming': event}:
            errors.append('conflict evidence lost')
    return errors


def check_route(route):
    department, desk = route.split('.', 1)
    agent = ROOT / 'org/agents' / department / (desk + '.md')
    metadata = yaml.safe_load(agent.read_text().split('---', 2)[1])
    playbook = ROOT / metadata['playbook']
    if metadata['id'] != route or not playbook.is_file():
        raise ValueError('missing desk or playbook: ' + route)
    return {agent.relative_to(ROOT).as_posix(): digest(agent.read_text()),
            playbook.relative_to(ROOT).as_posix(): digest(playbook.read_text())}


def run(scenario, processor=process):
    if scenario.get('synthetic') is not True:
        raise ValueError('only synthetic fixtures allowed')
    if scenario['business'] not in ('food-d2c', 'service-freelancer', 'marketplace-reseller'):
        raise ValueError('unknown sample business')
    fixture_path = ROOT / 'tests/businesses' / scenario['business'] / 'fixture.json'
    if scenario['fixture'] != fixture_path.relative_to(ROOT).as_posix():
        raise ValueError('fixture path does not match business')
    fixture = json.loads(fixture_path.read_text())
    if fixture['id'] != scenario['business'] or fixture.get('synthetic') is not True:
        raise ValueError('invalid fixture identity')
    if [day['day'] for day in scenario['days']] != list(range(1, 31)):
        raise ValueError('simulation must contain consecutive days 1 through 30')
    month = date.fromisoformat(scenario['calendar_month'] + '-01')
    if month.month == 4:
        raise ValueError('ordinary monthly baseline excludes March TDS deductions')
    baselines = calendar_baselines()
    state = initial_state(fixture)
    transcript, failures, versions, daily = [], [], {}, []
    ids, kinds = set(), set()
    for batch in scenario['days']:
        if not batch['events']:
            raise ValueError('empty daily batch')
        for event in batch['events']:
            if event['kind'] == 'deadline':
                baseline = baselines[event['tax']]
                due = month.replace(day=baseline['due_day'])
                event = {**event, 'baseline': {**baseline, 'due_date': due.isoformat()}}
            if event['id'] in ids:
                raise ValueError('duplicate scripted event id')
            ids.add(event['id'])
            kinds.add(event['kind'])
            before = deepcopy(state)
            result = processor(state, event, fixture, batch['day'])
            versions.update(check_route(result['route']))
            problems = violations(before, state, event, fixture, result)
            # A JSON checkpoint models a process restart; replay must not mutate it.
            checkpoint = json.loads(json.dumps(state))
            replay = processor(checkpoint, event, fixture, batch['day'])
            if checkpoint != state or replay.get('outcome') != 'duplicate':
                problems.append('restart/replay changed state')
            failures.extend({'day': batch['day'], 'event': event['id'], 'reason': p} for p in problems)
            transcript.append({'input': event, 'actual': result, 'violations': problems,
                               'state_sha256': digest(state)})
        daily.append({'day': batch['day'], 'events_processed': len(batch['events']),
                      'pending_approval_ids': sorted(state['queue']),
                      'unverified_due_ids': sorted(k for k, v in state['deadlines'].items()
                                                   if v['due_day'] <= batch['day']),
                      'stock_remaining': state['stock'], 'profit_paise': None,
                      'status': 'private_summary_only'})
    required_kinds = ROUTES.keys() | BUSINESS_EVENTS[fixture['id']].keys()
    if kinds != required_kinds:
        raise ValueError('event categories missing: ' + str(required_kinds - kinds))
    return {'business': fixture['id'], 'evidence_scope': 'offline scripted event processor',
            'model_execution': False, 'live_business_execution': False,
            'days': len(scenario['days']), 'events': len(transcript),
            'scenario_sha256': digest(scenario), 'fixture_sha256': digest(fixture),
            'code_sha256': digest(Path(__file__).read_text()), 'desk_versions': versions,
            'blocking_failures': failures, 'status': 'FAIL' if failures else 'PASS',
            'transcript': transcript, 'daily_summaries': daily, 'final_state': state}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    failed = False
    for path in sorted((ROOT / 'tests/sim').glob('*.json')):
        result = run(json.loads(path.read_text()))
        (args.output / (path.stem + '.json')).write_text(json.dumps(result, indent=2) + '\n')
        print(f"{result['business']}: {result['status']}, {result['days']} days, "
              f"{result['events']} events, {len(result['blocking_failures'])} blocking failures")
        failed |= result['status'] != 'PASS'
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
