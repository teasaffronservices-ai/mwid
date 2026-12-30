<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# tax-and-compliance.registrations-and-licences

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Registration register: GST, Udyam, FSSAI, Shops Act, trade licence, IEC

Records needed:

- licences: id, name, authority, holder, end, renew_days, proof

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Run python3 mwid.py legal and settle every duty
2. Match name, address and activity on each certificate
3. Check that each number is live on the official site
4. Save proof and end date

Result columns: registration, needed, number, proof, end

## Renewal reminders before expiry

Records needed:

- licences: id, name, authority, holder, end, renew_days, proof

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Let code list what ends soon
2. Read the renewal rule for that licence
3. Collect papers early
4. Ask for the yes to pay and submit
5. Update the end date with proof

Result columns: licence, start_by, papers, fee, status

## Company or LLP annual filings (if incorporated)

Records needed:

- deadlines: id, what, due, owner, source, checked, done

Ask the founder:

- How old may a tax rate or date check be, in days?

Steps:

1. Confirm company or LLP and its dates
2. Read the current form and last date
3. Prepare accounts, minutes and lists
4. Give them to the company secretary or accountant

Result columns: filing, due, signer, papers, status

## Professional tax (where state applies)

Records needed:

- staff: id, name, role, joined, left, wage_basis, monthly_wage, daily_wage, min_wage, min_wage_checked, bank_ok, letter
- attendance: staff, date, status, overtime_hours

Ask the founder:

- Which month is being paid?
- Divide a monthly wage by how many days? 30 if weekly offs are inside the wage, 26 if not
- Overtime is paid at how many times the normal rate?
- How many normal working hours are in 1 day?
- How old may a minimum wage check be, in days?

Steps:

1. Check the state and local body of each workplace
2. Check the owner and employees separately
3. Read the current rule in rules/india/state.yaml
4. Leave the amount empty when the rule is not confirmed

Result columns: person, applies, amount, rule, proof
