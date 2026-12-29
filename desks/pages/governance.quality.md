<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# governance.quality

## Second-agent check before anything leaves the company

Steps:

1. Use a fresh reader who did not write it
2. Check facts, numbers, names, dates, law, tone and links
3. Try to prove it wrong
4. Send it back with exact fixes
5. Release only the version that was checked

Result columns: check, ok, fix

## Scenario tests on every playbook change

Records needed:

- errors: id, date, desk, what, cause, fixed, repeated

Steps:

1. Write 1 normal, 1 missing fact, 1 wrong input and 1 unsafe case
2. Run them before and after the change
3. Compare every result
4. Undo the change if any case gets worse

Result columns: case, expected, got, ok

## Error log review and fix proposals

Records needed:

- errors: id, date, desk, what, cause, fixed, repeated

Steps:

1. Group the same errors
2. Ask why until the real cause is found
3. Fix the cause, not the case
4. Add a test that fails without the fix

Result columns: error, cause, fix, test_added
