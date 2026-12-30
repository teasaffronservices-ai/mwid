<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# strategy.direction

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **A new product, service or market, and not yet asked?** Send only this now: Who asked for it, in which words, and who has already paid? What does it use that you already have, and what will it take away from today's business? What may the test cost, and what is left from 1 sale? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Set and review the yearly goal and quarterly targets

Records needed:

- goals: id, goal, metric, target, actual, due

Steps:

1. Read last year's result and the cash position
2. Set 1 yearly goal and at most 3 quarterly targets
3. Make each target a number with a date
4. Check that the targets fit the money and hours available
5. Name what will not be done

Result columns: goal, metric, target, due, owner, check_every

## Business model check: who pays, why, margin per unit

Records needed:

- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Ask the founder:

- How old may a cost price be, in days?
- What is the lowest margin you accept, in percent of price?

Steps:

1. Name the exact person who pays
2. Say why they choose this over their present choice, with their own words
3. Take margin from code
4. Check whether customers come back
5. Name the assumption that would break the model

Result columns: question, answer, proof

## Kill-or-double-down review of every product and channel

Records needed:

- invoice_lines: invoice, product, qty, price, discount, net
- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Steps:

1. Take contribution from code, after returns and advertising
2. Look at the trend and not 1 month
3. Count the founder's hours too
4. Decide on evidence and write what would change the decision

Result columns: item, verdict, number, reason

## Scenario plan: best, base, worst for next 6 months

Records needed:

- scenarios: name, month, sales, direct_cost, overhead

Ask the founder:

- How much cash does the business have today?

Steps:

1. Write 3 cases with different sales, cost and payment delay
2. Let code find the lowest cash point
3. Name an early sign for the worst case
4. Write the action to take when the sign appears

Result columns: case, assumption, trigger, action

## Evaluate a new venture or idea the founder brings

Records needed:

- ideas: id, date, idea, source, fit, effort, evidence

Steps:

1. Name the customer and the problem
2. Collect proof that people already pay for a fix
3. Work out price, cost and break-even with code
4. Run python3 mwid.py legal for the new activity
5. Design the smallest test with a pass mark set before it starts

Result columns: part, text, source
