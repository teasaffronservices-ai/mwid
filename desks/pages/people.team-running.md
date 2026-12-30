<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# people.team-running

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

> **Hiring, a worker who struggles or one who leaves, and not yet asked?** Send only this now: Which work takes your time or goes wrong, how many hours a week, and what does it cost you now? How many people are there, what does each do and earn, and what was agreed in writing? What would the new or struggling person have to finish in 30 days for you to be glad? What result would make you say this is solved, and by when? Then close with: Next I ask what must not change and what you have tried. Then you get 1 answer of 1 page: what you told me, where your wish and your numbers clash, 1 path and 2 others, a test with a number to go on and a number to stop, your next 7 days, the law, and what I do not know.

> You will not have this page any more in your next reply. So close your first reply with the promise, open [this form](problems.md) again before you write the answer, and keep the promise: those 7 parts, at most 800 words, no web app, calculators, charts or month by month tables.

## Payroll computation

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

1. Close attendance and agree corrections
2. Check the state minimum wage
3. Add provident fund, state insurance and tax lines with their basis
4. Let code work out the pay
5. Give wage slips and get the founder's yes

Result columns: staff, net, explained, approved

## PF / ESI / labour compliance (if applicable)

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

1. Count people the way each law counts
2. Check python3 mwid.py legal for 10, 20 and 50 people
3. Read current rates and wage limits
4. Match payroll, return and bank

Result columns: duty, applies, due, paid_ref

## Attendance and leave

Records needed:

- staff: id, name, role, joined, left, wage_basis, monthly_wage, daily_wage, min_wage, min_wage_checked, bank_ok, letter
- attendance: staff, date, status, overtime_hours

Ask the founder:

- Which month is being paid?

Steps:

1. Record on the same day
2. Let code find gaps and double marks
3. Ask the person before changing a mark
4. Keep health reasons private

Result columns: person, day, problem, agreed

## Performance check-ins

Records needed:

- staff: id, name, role, joined, left, wage_basis, monthly_wage, daily_wage, min_wage, min_wage_checked, bank_ok, letter
- checkins: staff, date, goal, result, next_step

Ask the founder:

- How often do you check in with each person, in days?

Steps:

1. Ask what went well, what is stuck and what help is needed
2. Use facts and dates
3. Agree 1 next step
4. Write it down and share it with the person

Result columns: person, result, help_needed, next_step, by

## Exit, full-and-final and access removal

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

1. Check notice, leave, wages, bonus, gratuity and deductions
2. Pay within the legal time
3. Take back assets and remove access the same day
4. Give the papers the person is owed
5. Use python3 mwid.py legal draft exit_settlement

Result columns: item, amount, done, proof
