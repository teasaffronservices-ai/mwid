<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# sales-and-customers.retention

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Customers leave or do not come back, and not yet asked?** Send only this now: How many customers do you have, how many join and how many leave in a month, and what does each pay? What did the last 10 who left say, or what did they stop doing first? Which kind of customer leaves most? What do you spend each month, and what is left for you? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Review and rating requests after delivery

Records needed:

- orders: id, date, customer, channel, total, paid, mode, pin, address_ok, phone_ok, past_returns, status, promised
- tickets: id, opened, customer, question, kind, value, angry, acknowledged, closed, answer

Ask the founder:

- How many days after delivery do you ask for a review?

Steps:

1. Ask only after delivery
2. Ask every customer the same way, happy or not
3. Never pay for, buy or write reviews
4. Fix open problems first

Result columns: customer, message, sent_after_delivery

## Reply to public reviews

Records needed:

- reviews: id, date, place, stars, text, replied, customer

Steps:

1. Thank or say sorry in the first line
2. Answer the real point
3. Keep order and personal details private
4. Offer 1 clear way to fix it
5. Report fake reviews with proof

Result columns: review, reply, private_facts_removed, to_founder

## Repeat-purchase reminders

Records needed:

- customers: id, first, last, orders, spent, margin_pct, consent, segment, unhappy

Ask the founder:

- After how many days does a customer usually buy again?

Steps:

1. Use the product's real use-up time
2. Message only people who code marks may message
3. Remind once and then stop
4. Remind before you discount

Result columns: customer, reason, message, send_on

## Churn and lost-deal reasons analysis

Records needed:

- leads: id, date, name, channel, contact, need, budget, decision, when_days, last_touch, next_step, value, status, reason

Steps:

1. Ask in their own words why they left
2. Separate price, product, service and timing
3. Look for a reason that grows
4. Give each top reason 1 fix

Result columns: reason, count, quote, fix, owner

## Customer segments and lifetime value

Records needed:

- customers: id, first, last, orders, spent, margin_pct, consent, segment, unhappy

Ask the founder:

- After how many days does a customer usually buy again?

Steps:

1. Group by behaviour, never by sensitive facts
2. Use margin and not sales for worth
3. Do not predict from 1 order
4. Choose 1 action for each group

Result columns: group, count, worth, action
