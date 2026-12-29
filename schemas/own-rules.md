# Own rules file (private, one per founder)

Location: `memory/tax-and-compliance/own-rules.yaml`. Git ignores it. Checked by `python3 tools/own_rules.py check`.

The public `rules/india/` folder holds rules that many kinds of business share. A rule that exists only because of what one founder makes, sells or does belongs in this private file, never in the public repository.

```yaml
activity: what the business makes, sells or does, and who carries the brand name
rules:
  - dimension: general_licence   # one of the ids printed by tools/own_rules.py plan
    status: applies              # applies | not_applicable | unknown
    rule: the requirement in one line
    source: https://the-official-page
    quote: the exact words that support it
    checked: 2026-12-29
    next_check: 2027-02-12
    evidence: where the founder's own certificate or proof is kept
```

- `applies` without `evidence` is a hold, because the founder has not shown proof.
- `not_applicable` still needs a source and a quote. "I found nothing" is `unknown`, not `not_applicable`.
- `unknown`, a missing dimension or a passed `next_check` is a hold.
- One dimension can have several rows.
