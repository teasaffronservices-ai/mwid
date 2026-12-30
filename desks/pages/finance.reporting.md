<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# finance.reporting

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Sales are there but no money is left, and not yet asked?** Send only this now: What does 1 sale bring, and what does it cost: material, delivery, fees, ads, returns, wages by the job? How many sales in a month, and which costs come even with no sale? Is your own pay inside them? Which product or customer do you believe earns the most, and which the least? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Profit and loss, balance sheet

Records needed:

- actuals: month, line, amount, kind

Ask the founder:

- Which month is being reported?

Steps:

1. Close bank, bills, stock and salary first
2. Let code build the lines and check the balance
3. Explain every large change
4. Mark estimates
5. Have the accountant review the first time

Result columns: line, comment, proof

## Budget vs actual and variance reasons

Records needed:

- budget: month, line, amount
- actuals: month, line, amount, kind

Ask the founder:

- Which month is being reported?
- How large may a budget gap be before it is explained, in percent?

Steps:

1. Compare the same month and basis
2. Let code list the gaps
3. Separate price, quantity, timing and mistakes
4. Change the forecast, not the old budget

Result columns: line, reason, action, owner

## Product and channel profitability

Records needed:

- invoice_lines: invoice, product, qty, price, discount, net
- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Steps:

1. Include discount, fee, delivery, return and ad cost
2. Let code find items that lose money
3. Check whether 1 odd order caused it
4. Suggest 1 change for each losing item

Result columns: item, action, reason

## Year-end closing pack for the accountant

Records needed:

- actuals: month, line, amount, kind

Ask the founder:

- Which month is being reported?

Steps:

1. List books, bank, loans, stock, assets, tax and salary papers
2. Match each closing balance to proof
3. List open questions for the accountant
4. Send only by a safe way after the founder's yes

Result columns: paper, ready, missing, owner
