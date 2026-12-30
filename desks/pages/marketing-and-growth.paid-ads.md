<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# marketing-and-growth.paid-ads

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Advertising, reels or posts bring nothing, and not yet asked?** Send only this now: What did you spend or post in the last 30 days, and how many asked and bought because of it? Which 3 brought the most buyers, not the most views, and what was in them? Who should stop and watch, and what should they do next? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Campaign setup drafts (Meta, Google, marketplaces)

Records needed:

- products: id, name, price, tax_pct, hsn, unit, active, min_price
- costs: product, item, amount, source, checked

Ask the founder:

- What discount do you want to test, in percent?
- What is the lowest margin you accept, in percent of price?
- What does 1 order cost you besides the product: advertising, payment fee, delivery, packing?

Steps:

1. Work out what 1 new customer may cost, using code
2. Choose 1 goal
3. Test the tracking with a real order
4. Write the stop rule first
5. Prepare it switched off for the founder's yes

Result columns: campaign, goal, audience, place, budget_day, budget_total, stop_rule, tracking_ok, claim_ok

## Daily spend and cost-per-result watch with auto-pause rule

Records needed:

- ads: date, campaign, creative, spend, impressions, clicks, results, revenue, frequency

Ask the founder:

- What is the most you will pay for 1 order or lead?
- What is the most you will spend on advertising in 1 day?
- How many results before a campaign is judged?

Steps:

1. Export yesterday's numbers
2. Let code compare them with your limits
3. Pause only inside the approved rule
4. Check stock, page and tracking before blaming the ad
5. Tell the founder what was paused

Result columns: campaign, action, reason

## Creative fatigue detection and refresh

Records needed:

- ads: date, campaign, creative, spend, impressions, clicks, results, revenue, frequency

Ask the founder:

- How far may a click rate fall before a creative is refreshed, in percent?
- How many views before a creative is judged?

Steps:

1. Compare the same audience before and after
2. Check that the views are enough
3. Separate a tired ad from a season or a price change
4. Prepare 2 new ideas before stopping the old one

Result columns: creative, action, new_idea, reason

## Budget reallocation proposal

Records needed:

- ads: date, campaign, creative, spend, impressions, clicks, results, revenue, frequency

Ask the founder:

- What is the most you will pay for 1 order or lead?
- What is the most you will spend on advertising in 1 day?
- How many results before a campaign is judged?

Steps:

1. Use margin, not only sales
2. Move money only from results that are clear
3. Move at most a fifth at a time
4. Keep some budget for tests
5. Ask for the founder's yes

Result columns: from_campaign, to_campaign, amount, reason, risk
