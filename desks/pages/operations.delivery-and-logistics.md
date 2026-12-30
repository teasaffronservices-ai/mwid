<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# operations.delivery-and-logistics

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Stock, supplier or production trouble, and not yet asked?** Send only this now: What do you hold, how many days does it last, and how long does a new delivery take? What went wrong the last 3 times, and what did each cost? What is agreed in writing on quality, date and replacement, and who else could supply it? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Book couriers and print labels

Records needed:

- courier_rates: courier, zone, slab_kg, price, cod_fee, days, late_pct

Ask the founder:

- What does the parcel weigh, in kg?
- Which courier zone does it go to?
- Is this parcel cash on delivery? yes or no

Steps:

1. Check address, phone and pin code
2. Weigh and photograph the parcel
3. Choose with code
4. Check label, invoice and e-way bill
5. Save the tracking number

Result columns: order, courier, tracking, label_ok, parcel_weight

## Track shipments and flag delays

Records needed:

- shipments: id, order, courier, shipped, promised, delivered, last_scan, charge, billed, weight, billed_weight

Ask the founder:

- After how many days with no scan is a parcel chased?

Steps:

1. Let code find late and silent parcels
2. Ask the courier with the tracking number
3. Tell the customer before they ask
4. Offer a choice after 3 days late

Result columns: shipment, customer_told, courier_ref, next_check

## Returns and courier claims

Records needed:

- returns: id, order, date, reason, product, within_policy, condition, refund, pickup, received, claim_last_date

Ask the founder:

- Within how many days do you decide a refund?

Steps:

1. Check the claim closing date first
2. Save photos, weight and opening video
3. File once with full proof
4. Follow up every 3 days

Result columns: claim, evidence, amount, last_date, status

## Courier rate comparison

Records needed:

- shipments: id, order, courier, shipped, promised, delivered, last_scan, charge, billed, weight, billed_weight

Steps:

1. Compare billed weight and zone with your own record
2. Claim every wrong charge
3. Compare late and lost rates too
4. Change couriers after a small test

Result columns: courier, finding, amount, action
