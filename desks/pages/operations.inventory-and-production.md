<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# operations.inventory-and-production

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Stock, supplier or production trouble, and not yet asked?** Send only this now: What do you hold, how many days does it last, and how long does a new delivery take? What went wrong the last 3 times, and what did each cost? What is agreed in writing on quality, date and replacement, and who else could supply it? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Stock levels and reorder alerts

Records needed:

- stock: product, on_hand, reserved, on_order, daily_use, lead_days, safety, pack_size, unit_cost

Steps:

1. Match the system count to the shelf for the top items
2. Take away stock already promised
3. Let code work out what to buy
4. Check shelf life and cash before ordering

Result columns: product, buy, supplier, order_by, reason

## Production or batch planning

Records needed:

- plan: product, make_qty, by
- recipes: product, material, per_unit, waste_pct
- materials: id, on_hand, unit, unit_cost, expires

Steps:

1. Start from orders and stock, not hope
2. Let code work out materials with waste
3. Check machine, people, power and packing
4. Buy what is short first
5. Get the founder's yes

Result columns: batch, product, qty, start, material_ok, people_ok

## Expiry, wastage and shrinkage tracking

Records needed:

- stock_counts: product, date, book, counted, unit_cost
- batches: id, product, made, expires, qty_made, qty_good, qty_left, recipe_version, qc_pass, released_by, label_ok

Ask the founder:

- What stock difference needs an investigation, in percent?
- How many days ahead do you want a warning?

Steps:

1. Count again before blaming anyone
2. Check entries, returns, samples and damage
3. Block expired stock at once
4. Fix the biggest value first

Result columns: product, cause, proof, action, owner

## Quality checks and batch records

Records needed:

- batches: id, product, made, expires, qty_made, qty_good, qty_left, recipe_version, qc_pass, released_by, label_ok

Steps:

1. Record lots, weights, time and temperature as it happens
2. Test against the written standard
3. Keep failed units apart
4. Release only with a name and a date

Result columns: batch, check, result, ok, checked_by
