<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# strategy.pricing

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Which price to ask, or whether to raise it, and not yet asked?** Send only this now: What do you charge now, what does 1 sale cost you, and how many do you sell in a month? What do your best customers say they pay you for, and what did the last person who said no say? Whom do they compare you with? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Unit cost and margin per product kept current

Records needed:

- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Ask the founder:

- How old may a cost price be, in days?
- What is the lowest margin you accept, in percent of price?

Steps:

1. Update every cost with its bill and date
2. Include packing, payment fee, delivery, returns and wastage
3. Let code work out the margin
4. Send every product under the floor to the founder

Result columns: product, change, reason, approval_needed

## Price test proposals

Records needed:

- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Ask the founder:

- What discount do you want to test, in percent?
- What is the lowest margin you accept, in percent of price?
- What does 1 order cost you besides the product: advertising, payment fee, delivery, packing?

Steps:

1. Choose 1 product and change only the price
2. Set the pass mark and the stop mark first
3. Check that the new price is above the safe price
4. Check pack price, marketplace price and reduced price rules
5. Run it long enough to judge

Result columns: product, old_price, new_price, people_needed, run_days, pass_mark, stop_mark

## Discount and offer guardrails

Records needed:

- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Ask the founder:

- What discount do you want to test, in percent?
- What is the lowest margin you accept, in percent of price?
- What does 1 order cost you besides the product: advertising, payment fee, delivery, packing?

Steps:

1. List every discount, free item, coupon and delivery offer that can be used together
2. Test the worst mix with code
3. Set the lowest safe price for each product
4. Check that the claimed earlier price is true

Result columns: offer, allowed, limit, reason
