<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# digital-and-tech.tools-and-data

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Tool stack register: what is used, cost, overlap

Records needed:

- tools: id, name, purpose, monthly_cost, last_used, owner, two_factor, renews

Ask the founder:

- After how many days without use is a tool or rule reviewed?

Steps:

1. List every tool from bank and card statements
2. Let code find unused and double tools
3. Check data export before cancelling
4. Give each tool 1 owner

Result columns: tool, action, reason, saving

## Connect new tool or API the founder approves

Records needed:

- tools: id, name, purpose, monthly_cost, last_used, owner, two_factor, renews

Steps:

1. Read which permissions it asks for
2. Give the least access that works
3. Test with sample data
4. Write how to remove it
5. Never paste a key in a file or chat

Result columns: tool, access_asked, needed, data_shared, risk, remove_steps

## Backups of all business data

Records needed:

- backups: system, last_backup, last_restore_test, off_site

Ask the founder:

- How old may a backup be, in days?
- How often is a restore tested, in days?

Steps:

1. Back up books, orders, customers, files and site
2. Keep 1 copy somewhere else
3. Open a restored file, not only the success message
4. Record size and date

Result columns: system, copy_ok, restore_ok, proof

## Data clean-up and duplicate removal

Records needed:

- records: id, kind, name, contact, updated

Steps:

1. Take a backup first
2. Let code find likely doubles
3. Compare every field before joining
4. Keep the oldest id and a list of changes

Result columns: records, action, reason

## Dashboards and reports refresh

Steps:

1. Check that every number has 1 source
2. Compare 3 numbers with the source by hand
3. Show the time of the last refresh
4. Mark missing data as missing, not zero

Result columns: number, source, refreshed_at, matches_source
