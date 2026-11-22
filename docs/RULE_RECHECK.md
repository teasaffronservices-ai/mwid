# Rule expiry review

Local implementation and policy checked 2026-11-22 against BUILD_BOARD.md
[rule-expiry-cliff]. Seven days is the board's operational review window, not
an Indian statutory filing deadline. No statutory rates or state lists live in
this document. rules/india/ remains the sole register.

1. Run `python3 tools/heartbeat.py` in agent or scheduled mode. Each local day,
   its script-only rule job runs `tools/recheck_rules.py` before model desk jobs.
   Conversation mode runs `python3 tools/recheck_rules.py` when the chat opens.
   A closed chat cannot run work. Hosted activation still requires the existing
   scheduled-state approval, not a new service or credential.
2. Rules due within the board window, including overdue rules, have their
   official sources fetched into `scouts/state/rule-review.json`. Each rule
   retains its name, file, due date, source and Tax owner. A SQLite write lock serialises standalone and scheduled evidence updates. Every successful URL
   is fetched at most once per local day. Failed URLs retry on the next run;
   the heartbeat rolls its failed claim back. Successful same-day observations
   survive a partial failure. Secondary sources queue authority review and are
   never promoted by an automated fetch.
3. The response is bounded to 4 MiB, with a 15-second connection/read timeout.
   These are local implementation limits chosen for the small free runner,
   not legal numbers. Redirects fail closed for authority review. No credentials
   or private business records are sent. Response bodies are hashed and counted,
   never executed or fed to a model. A 200 response may still be a login page or
   application shell. Neither unchanged bytes nor a successful fetch verifies law.
4. Tax compares operative text, amendments, commencement, jurisdiction and
   period with the existing sourced rule. Record the dated legal evidence and
   reviewer before changing checked/next_check. The script never modifies rules
   or dates. If source transport fails, retain the last successful hash and the
   legal hold. If state is corrupt or a rule is malformed, execution fails and
   the previous report remains. Restore state from the approved backup after
   owner inspection; never delete it as a workaround.
5. `python3 tools/validate.py` warns from the first day of the review window,
   naming every affected rule and its due date. It continues warning overdue.
   Onboarding returns a named Tax verification dependency for a stale rule,
   preserving other onboarding answers. It never silently interprets stale
   coverage as an exemption. Missing states and conflicting locations also hold.
6. Read the review queue in the founder's ordinary brief. The JSON is machine
   evidence, not permission to deduct, file, sign, pay or publish. Those actions
   keep their existing approval gates. If Faiz is unavailable, Tax retains the
   hold and drafts the evidence request internally.

## Literal recurring rule-review entry

Use this one template per rule, at most 90 words. The machine queue fields
supply the values. Do not reproduce a second state list or amount table.

```text
Rule review: {rule}
Registry: {file}; due {next_check}; observed {date}
Source: {source}
Fetch: {status}; change {changed_or_first_observation}; legal verification pending
Owner: Tax and Compliance
Payroll exposure: Rs {synthetic_or_evidenced_amount_or_unknown}; no deduction authorised
Next: compare operative text and record dated evidence. Keep the current legal hold.
```

Worked example, made-up figures and a synthetic rule, 55 words:

```text
Rule review: Synthetic payroll rule
Registry: rules/india/state.yaml; due 2026-12-01; observed 2026-11-24
Source: https://example.gov.in/act
Fetch: failed; change unknown; legal verification pending
Owner: Tax and Compliance
Payroll exposure: Rs 18,000; no deduction authorised
Next: compare operative text and record dated evidence. Keep the current legal hold.
```

Good: a changed source creates a named review with the previous successful hash
retained. Bad: set next_check into the future because the page returned 200.

For each run log agent, date in Asia/Kolkata, queued rule names, fetch failures,
evidence path, legal-review owner and explicit unchanged rule dates. Never log
secrets. Example: `python3 governance/ledger.py add codex rule-review 'Synthetic payroll rule; failed fetch; local evidence retained; Tax owns review; dates unchanged'`.

Acceptance accounting: all three asks implemented: pre-expiry heartbeat fetch,
seven-day validator warning, named stale onboarding dependency test. Tests also
cover retries, changed bytes, date boundaries, size limits and no model calls.
No hosted execution or successful legal renewal is claimed.

Sources fetched 2026-11-22:

- Python urllib.request: https://docs.python.org/3/library/urllib.request.html
  documents response objects, timeout input and redirect handlers.
- Python datetime: https://docs.python.org/3/library/datetime.html documents date arithmetic.
- Python pathlib: https://docs.python.org/3/library/pathlib.html documents replace.
- Repository policy: BUILD_BOARD.md [rule-expiry-cliff], checked locally 2026-11-22.

Live check: docs/evidence/rule-recheck-live-2026-11-22.json records a successful official-PDF fetch in a controlled one-rule temporary fixture with a due date inside the review window. Its registry bytes remained unchanged. The actual current-day registry run queued no rules because none were within seven days. This is local evidence, not hosted activation.
