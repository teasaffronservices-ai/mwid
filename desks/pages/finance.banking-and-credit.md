<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# finance.banking-and-credit

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Loan, machine, new branch or other large spending, and not yet asked?** Send only this now: What will it cost at once and every month, and what will it save or bring on each sale? How many sales in a month today, what is left from 1, and what are the fixed costs? What is in the bank, what is already owed, and what proves the extra sales? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Loan and credit card dues

Records needed:

- loans: id, lender, balance, emi, due, rate_pct, limit, used

Ask the founder:

- How many days ahead do you want a warning?
- Warn when how much of a credit limit is used, in percent?

Steps:

1. Check the lender's own statement
2. Let code list dates and use of limit
3. Check money 3 days before
4. Ask the lender early if it will be late

Result columns: loan, pay_from, ready, risk

## Credit score and limits watch

Records needed:

- loans: id, lender, balance, emi, due, rate_pct, limit, used

Ask the founder:

- How many days ahead do you want a warning?
- Warn when how much of a credit limit is used, in percent?

Steps:

1. Get the free report from the credit bureau
2. Check each loan, limit and late mark
3. Report mistakes with proof
4. Do not apply to many lenders at once

Result columns: item, finding, action

## Insurance cover review

Records needed:

- insurance: id, kind, insurer, covers, end, premium, insured_sum, activity_matches

Ask the founder:

- How many days ahead do you want a warning?
- Which kinds of insurance do you need? A list, such as [fire, product, vehicle]

Steps:

1. List what a fire, theft, injury, claim or illness would cost
2. Match activity, address and sum
3. Let code show ended and missing cover
4. Compare exclusions, not only price
5. Tell the truth on every form

Result columns: cover, gap, quote, action, by
