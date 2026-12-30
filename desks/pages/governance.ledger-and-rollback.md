<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# governance.ledger-and-rollback

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Append every action, decision and file change to the ledger

Steps:

1. Write what was done, by which desk and why
2. Leave out personal data, keys and full account numbers
3. Never edit an old line
4. Count that every closed request has a line

Result columns: action, agent, note, logged

## Daily snapshot so any day can be restored

Records needed:

- backups: system, last_backup, last_restore_test, off_site

Ask the founder:

- How old may a backup be, in days?
- How often is a restore tested, in days?

Steps:

1. Run python3 governance/rollback.py snapshot
2. Check that the file list matches
3. Keep the number of days the founder chose
4. Test 1 restore each month

Result columns: snapshot, files, check_ok

## Roll back a change on founder request

Steps:

1. Show what will change and what will be lost
2. Take a new snapshot first
3. Get the founder's typed yes
4. Restore only the named files
5. Check that work continues

Result columns: file, from_snapshot, reason, approved, checked
