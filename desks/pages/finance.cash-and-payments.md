<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# finance.cash-and-payments

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Cash is short or customers pay late, and not yet asked?** Send only this now: What is in the bank today, what must be paid in the next 30 days and to whom, by date? Who owes you, how much, since when, and what was agreed in writing? What comes in for certain in the next 30 days? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Cash position and 13-week cash forecast

Records needed:

- cash_plan: week_start, line, inflow, outflow, certain

Ask the founder:

- What is the bank and cash balance today?
- Below what cash balance do you want a warning?

Steps:

1. Start from the real bank balance
2. Use likely payment dates, not hopes
3. Add tax, salary, rent and loan dates
4. Let code find the lowest week
5. Give 1 action for each week below the floor

Result columns: week, risk, action, by

## Receivables chase

Records needed:

- invoices: id, date, customer, buyer_gstin, place_of_supply, net, cgst, sgst, igst, gross, due, hsn, channel
- receipts: id, date, invoice, amount, mode, ref

Steps:

1. Check for payments not yet matched
2. Let code sort by days late
3. Send the right tone for the stage
4. Ask for a date and record it
5. Stop when paid or disputed

Result columns: invoice, message, next_date, stop_when

## Payables schedule: what to pay when

Records needed:

- bills: id, vendor, number, date, due, vendor_gstin, net, cgst, sgst, igst, gross, po, received, paid, small_supplier, critical

Ask the founder:

- How much cash can be used to pay bills this week?
- Within how many days must a micro or small supplier be paid? Read MSMED Act section 15 first

Steps:

1. Pay only bills that passed the check
2. Put legal limits and critical suppliers first
3. Let code show what the cash covers
4. Call suppliers before a delay
5. Get the founder's yes for the list

Result columns: bill, pay_on, amount, reason

## Make payments

Records needed:

- bills: id, vendor, number, date, due, vendor_gstin, net, cgst, sgst, igst, gross, po, received, paid, small_supplier, critical

Ask the founder:

- How much cash can be used to pay bills this week?
- Within how many days must a micro or small supplier be paid? Read MSMED Act section 15 first

Steps:

1. Match payee, amount, purpose and last 4 digits
2. The founder makes the payment
3. Save the reference
4. Match it to the bank the next day

Result columns: payee, amount, purpose, bank_last4, approved, paid_ref

## Payment gateway settlement and fee check

Records needed:

- settlements: id, date, gross, refunds, fees, tax_on_fees, withheld, net, bank_ref

Steps:

1. Get the full report, not only the net amount
2. Let code tie sales, refunds, fees and tax to the bank
3. Compare the fee with your contract
4. Claim every difference

Result columns: settlement, finding, amount, action
