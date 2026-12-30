<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# legal-and-risk.contracts

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Draft contracts from templates (vendor, client, freelancer, NDA)

Records needed:

- contracts: id, party, kind, start, end, notice_days, auto_renews, value, signed, file

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Collect parties, scope, price, dates and power to sign
2. Start with python3 mwid.py legal draft
3. Fill every field and choice
4. Check stamp duty and registration
5. Have a lawyer check high value or unusual terms

Result columns: clause, text, choice_for_founder

## Review incoming contracts and flag risky clauses

Records needed:

- contracts: id, party, kind, start, end, notice_days, auto_renews, value, signed, file

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Read every page, annex and link
2. Check payment, liability, indemnity, ownership, exclusivity, notice, renewal and disputes
3. Compare with what was agreed
4. Write the change to ask for
5. Send high risks to a lawyer

Result columns: clause, risk, why, ask_for

## Contract register with renewal and exit dates

Records needed:

- contracts: id, party, kind, start, end, notice_days, auto_renews, value, signed, file

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Record start, end, notice and price change dates
2. Let code find the last day to act
3. Ask the founder to keep, change or end it
4. Send notice the way the contract says

Result columns: contract, act_by, decision

## Signing

Records needed:

- contracts: id, party, kind, start, end, notice_days, auto_renews, value, signed, file

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Check that this is the approved version
2. Check names, blanks, annexes and dates
3. Check power to sign and stamp duty
4. The founder signs
5. Save the full signed copy

Result columns: contract, version, signer, power_ok, stamp_ok
