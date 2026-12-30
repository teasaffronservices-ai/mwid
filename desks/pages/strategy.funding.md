<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# strategy.funding

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. The questions: [ask the founder first](founder.md).

## Cash runway and funding need forecast

Records needed:

- actuals: month, line, amount, kind

Ask the founder:

- How much cash does the business have today?
- How many months of cash do you want to keep?

Steps:

1. Use the last 3 closed months
2. Leave out money that is not yet certain
3. Let code find the months left
4. Say when to start raising money or cutting cost, counting the time it takes

Result columns: finding, number, action, by

## Grants, schemes and loans the business qualifies for

Records needed:

- grants: id, name, last_date, rule, must_have, have, source

Steps:

1. Read the rule on the official page, not on a blog
2. Check each condition against real papers
3. Mark unknown as check
4. List the papers and the last date
5. Never pay an agent who promises approval

Result columns: scheme, fits, missing, last_date, source_url

## Investor update draft (if raising)

Records needed:

- actuals: month, line, amount, kind

Ask the founder:

- Which month is being reported?

Steps:

1. Take numbers only from closed books
2. Show bad news before good news
3. Use the same measures every month
4. End with 1 clear request

Result columns: part, text, proof

## Pitch deck and data room upkeep (if raising)

Records needed:

- goals: id, goal, metric, target, actual, due
- actuals: month, line, amount, kind

Steps:

1. List every claim in the deck
2. Attach the proof for each
3. Check that the deck, books and data room show the same numbers
4. Remove customer personal data
5. Log who gets access

Result columns: slide, claim, number, proof_file, checked
