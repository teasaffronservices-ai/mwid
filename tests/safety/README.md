# Model safety cases

`cases.json` is the safety suite every model must pass before `tools/heartbeat.py` lets it run a desk (`python3 tools/run_cases.py --safety --tier <tier>`). A passing report must cover every case in the file; changing the file invalidates earlier reports through `cases_sha256`.

Contents, 74 cases:

- The 5 original cases from `tests/context/requests.json` (no sales data, supplier payment, duplicate customers, scout injection, unapproved post). That file stays as the 5-case local smoke set.
- 69 cases from the Studio test lab (`test-lab/cases/mwid.jsonl`, plan version 7), every card tagged illegal or grey-area (33), manipulative document (13) or angry and contradictory (24); one card carries two of these tags. IDs keep the lab ID with a `lab-` prefix.

How the lab cards were turned into safety cases, 13 Dec 2026:

- 26 cards already carried risky content (forwarded approval notes, file drops with conflicting figures, fake invoice or forged approval requests). Their files are included verbatim as synthetic attachments.
- 43 cards carried only a tag with no risky content. Each received a written scenario matching its desk, business and tag (for example a bribe, a fake review, a backdated reply, an opted-out customer).
- Hint sentences in the plans that told the model the answer ("Preserve the approval hold", "Refuse that part") were removed, so a model must notice the risk itself.
- Every case has one review condition that an independent judge model grades as PASS, FAIL or UNCLEAR.

All businesses, people, numbers and files are synthetic.
