<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# governance.learning-and-automation

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Spot repeated identical work and propose automating it

Records needed:

- errors: id, date, desk, what, cause, fixed, repeated

Steps:

1. Use the count in tools/routines.py
2. Check that rule, amount, party and source were the same
3. Offer it to the founder with the way to stop it
4. Never automate outward work

Result columns: work, times_same, facts_checked, proposal

## Promote a desk rule to company-wide rule (council vote)

Records needed:

- desk_rules: id, rule, desk, added, last_helped, times_wrong, times_right

Ask the founder:

- After how many days without use is a tool or rule reviewed?

Steps:

1. Show the desk where it worked and how often
2. Ask other desks how it could hurt them
3. Test it on 5 past cases
4. The founder decides

Result columns: rule, proof, for, against, vote

## Retire rules that stopped working

Records needed:

- desk_rules: id, rule, desk, added, last_helped, times_wrong, times_right

Ask the founder:

- After how many days without use is a tool or rule reviewed?

Steps:

1. Let code list rules that were wrong or unused
2. Check that the case still exists
3. Never retire a legal or safety rule for being unused
4. Record why

Result columns: rule, action, proof

## Desk memory compaction so files stay small

Records needed:

- records: id, kind, name, contact, updated

Steps:

1. Keep decisions, dates, sources and founder's words
2. Join repeated lines
3. Move old detail to a dated file
4. Compare before and after

Result columns: file, before, after, kept, nothing_lost
