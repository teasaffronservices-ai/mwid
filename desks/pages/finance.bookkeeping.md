<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# finance.bookkeeping

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Sales are there but no money is left, and not yet asked?** Send only this now: What does 1 sale bring, and what does it cost: material, delivery, fees, ads, returns, wages by the job? How many sales in a month, and which costs come even with no sale? Is your own pay inside them? Which product or customer do you believe earns the most, and which the least? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Record every sale, expense and receipt

Records needed:

- invoices: id, date, customer, buyer_gstin, place_of_supply, net, cgst, sgst, igst, gross, due, hsn, channel
- expenses: id, date, vendor, category, net, tax, gross, proof, personal

Steps:

1. Record from the document, not from memory
2. Keep sale, tax, fee and refund apart
3. Do not count loans or owner's money as sales
4. Answer every problem code finds

Result columns: entry, fix, proof

## Bank and UPI reconciliation

Records needed:

- bank: id, account, date, description, amount, balance, ref
- receipts: id, date, invoice, amount, mode, ref

Ask the founder:

- How many days apart may a payment and its bank line be?

Steps:

1. Get statements that cover every day
2. Let code match by reference, then amount and date
3. Explain each open line
4. Never add a balancing figure

Result columns: line, match_or_reason, proof

## Invoices raised and sent

Records needed:

- invoices: id, date, customer, buyer_gstin, place_of_supply, net, cgst, sgst, igst, gross, due, hsn, channel
- invoice_lines: invoice, product, qty, price, discount, net
- products: id, name, price, tax_pct, hsn, unit, active, min_price

Steps:

1. Check buyer, GST number, place of supply and code
2. Let code check lines, tax and numbering
3. Get the right document from python3 mwid.py legal draft
4. Send only the approved version

Result columns: invoice, ok, fix

## Bills received, checked and filed

Records needed:

- bills: id, vendor, number, date, due, vendor_gstin, net, cgst, sgst, igst, gross, po, received, paid, small_supplier, critical

Steps:

1. Match bill, order and receipt
2. Let code find doubles and wrong totals
3. Check bank details against the supplier record
4. File the proof where it can be found

Result columns: bill, ok, hold_reason

## Separate personal and business spend

Records needed:

- expenses: id, date, vendor, category, net, tax, gross, proof, personal

Steps:

1. List every unsure item with date and shop
2. Ask the founder once, in 1 list
3. Record personal money as drawings
4. Ask the accountant about split costs

Result columns: expense, verdict, reason, proof
