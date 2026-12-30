<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# operations.sourcing-and-suppliers

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Stock, supplier or production trouble, and not yet asked?** Send only this now: What do you hold, how many days does it last, and how long does a new delivery take? What went wrong the last 3 times, and what did each cost? What is agreed in writing on quality, date and replacement, and who else could supply it? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Supplier list with price, quality, lead time scores

Records needed:

- suppliers: id, name, gstin, item, price, lead_days, on_time_pct, reject_pct, critical, licence_end, bank_verified

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Update price, lead time, delivery and rejects from real receipts
2. Let code score them
3. Check licence and bank proof
4. Tell the supplier the 1 thing to improve

Result columns: supplier, action, reason

## Request quotes and compare

Records needed:

- quotes: id, supplier, item, qty, unit_price, tax, freight, lead_days, min_qty, valid_until, meets_spec

Ask the founder:

- How many do you need?
- Within how many days do you need the goods?

Steps:

1. Send the same specification to at least 3 suppliers
2. Ask price, tax, freight, minimum, time and validity
3. Let code compare the landed cost
4. Check a sample before choosing
5. Ask for the founder's yes

Result columns: quote, landed, chosen, reason

## Purchase orders

Records needed:

- purchase_orders: id, date, supplier, item, qty, unit_price, total, due, received_qty, approved

Steps:

1. Check stock and the approved quote
2. Write the specification and inspection terms
3. Use python3 mwid.py legal draft purchase_order
4. Get the founder's yes
5. Confirm that the supplier accepted

Result columns: po_number, item, qty, price, total, due, approved

## Supplier fraud and fake-invoice guard

Records needed:

- supplier_bank_changes: supplier, old_last4, new_last4, asked_by, confirmed_by_known_phone, date

Steps:

1. Match bill, order, receipt and bank details
2. Call a number you already had for any change
3. Look for new urgency, new address or round amounts
4. Hold the payment until proved

Result columns: item, finding, action, proof

## Find backup suppliers for every critical input

Records needed:

- suppliers: id, name, gstin, item, price, lead_days, on_time_pct, reject_pct, critical, licence_end, bank_verified

Steps:

1. Start with the items that stop sales
2. Find 2 more sources that do not share the same maker
3. Test a sample
4. Agree price and time before you need them

Result columns: item, backup, price, lead_days, sample_ok, licence_ok
