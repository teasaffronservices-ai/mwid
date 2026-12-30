<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# tax-and-compliance.income-tax-and-tds

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## TDS deduction and deposit (if applicable)

Records needed:

- tds_payments: id, date, payee, pan_ok, section, amount, year_total_before, single_limit, year_limit, rate_pct, deducted, deposited, rule_checked

Ask the founder:

- How old may a tax rate or date check be, in days?

Steps:

1. Name what each payment is really for
2. Read the current limit and rate at the source
3. Let code apply single and yearly limits
4. Check PAN
5. Prepare the deposit for the founder

Result columns: payment, section, rate_checked, deduct, deposit_by

## TDS returns and certificates

Records needed:

- tds_payments: id, date, payee, pan_ok, section, amount, year_total_before, single_limit, year_limit, rate_pct, deducted, deposited, rule_checked

Ask the founder:

- How old may a tax rate or date check be, in days?

Steps:

1. Match deductions, deposits and challans
2. Check each PAN and section
3. Correct mistakes before filing
4. Issue certificates and record the date

Result columns: form, payee, amount, tax, pan_ok

## Advance tax estimate and reminders

Records needed:

- tax_estimate: quarter_due, income, cost, tax_rate_pct, credits, paid, due_share_pct, rule_checked

Ask the founder:

- How old may a tax rate or date check be, in days?

Steps:

1. Update income and cost to date
2. Read the current rate and shares
3. Let code work out what is due
4. Check credits in the tax statement
5. Remind 7 days and 1 day before

Result columns: quarter, pay, assumption, accountant_ok

## Income tax return pack

Records needed:

- tax_statement: id, payer, kind, amount, tax, in_books_amount, in_books_tax

Steps:

1. Collect books, bank interest, other income, investments and tax proof
2. Match every entry in the tax statement
3. List choices for the accountant
4. Do not file without the founder's yes

Result columns: paper, ready, figure, proof

## 26AS / AIS cross-check

Records needed:

- tax_statement: id, payer, kind, amount, tax, in_books_amount, in_books_tax

Steps:

1. Download both statements
2. Let code list the gaps
3. Ask the payer to correct wrong entries
4. Send feedback on the portal after approval

Result columns: entry, reason, action, proof
