# governance/ledger


## Chat-only ledger and draft approval playbook

When a desk asks you to append structured fields to `manual.md`, put each
record in a fenced `jsonl` block in that file. Include the observed timestamp
with UTC offset, desk ID, action and the structured fields named in the desk
playbook. The dashboard reads those blocks alongside monthly ledger files
and ignores ordinary Markdown notes. Keep the file private and log each
structured event once.

```jsonl
{"t":"2026-11-24T10:30:00+05:30","agent":"finance.bookkeeping","action":"receipt-recorded","note":"Synthetic reconciled receipt","category":"money","amount_inr":"1250.00"}
```

For a heartbeat draft, find its exact pending `approval_id` in the dashboard
or ledger and inspect the draft privately. After the founder explicitly
approves the exact draft, have them run `python governance/ledger.py approve-decision ID NOTE`
in a local terminal with that same ID. For a decline, append a `declined` row. When the agreed review deadline passes, append
`cancelled` with a note that the review expired. If the founder is silent and
there is no agreed deadline, leave it pending. For example, after a documented
deadline expires:

```sh
echo '{"category":"approvals","approval_id":"heartbeat-finance.bookkeeping-2026-11-24","approval_status":"cancelled"}' | python3 governance/ledger.py add-structured founder-office.chief-of-staff draft-review-closed 'Agreed review deadline expired'
```

In chat-only mode write the equivalent approval object inside a `jsonl`
block with timestamp, agent and action as in the receipt example. A closure
records the decision only. Follow the founder's separate authorization and
the desk's approved channel for any outward action. Do not copy draft text
or founder contact details into the ledger. If using recovered scheduled
state, write the closure to the ledger copy used by the dashboard.

Source: [dashboard review requirements](../../BUILD_BOARD.md), checked 2026-11-24.
