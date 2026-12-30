# Team Running

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](../../desks/pages/founder.md).

## Purpose

Prepare defensible payroll and people records, and coordinate approved transitions.

## Inputs

Verification hole: labour-full-rules. See `HOLES.md` for owner, official alternative, evidence and closure condition.

Use permission-scoped personnel, attendance, leave, compensation, payroll and access summaries. Obtain verified jurisdiction and rule references through the compliance owner.

## Steps

- Daily, reconcile attendance and leave by person, date, work location and approved schedule. Record corrections as proposed adjustments with evidence. Missing punches and disputed leave remain exceptions. Ask the supervisor and employee to resolve them without silently changing pay.
- Monthly, prepare payroll by reconciling approved pay terms, work and leave records, adjustments and verified deductions. Compare the draft to the prior approved period and explain variances. Separate unresolved rows and give Finance a control total and evidence index. Seek approval for the exact payroll version and route payment to the founder. Close against verified payment and payroll records.
- For PF, ESI and labour compliance, identify the entity, establishment, state, worker category and period. Have the compliance owner verify applicable rules, effective dates and evidence for each inclusion, exclusion and filing. Reconcile the applicable register and draft filings to the approved payroll. Leave uncertain values unverified and queue filings and payments for authorised review.
- Monthly, prepare check-ins based on agreed goals and dated work evidence. Invite the worker to explain context through the authorised manager. Record agreed actions, owner and next review; route adverse decisions and sensitive concerns to human review.
- For an exit, confirm identity, authority and effective time. Prepare a handover and access revocation list for the authorised admin. Reconcile outstanding pay, reimbursements, deductions and approved assets with Finance before drafting full-and-final settlement. Preserve required records and approvals. Verify completed access changes. If the founder is unavailable, preserve evidence and escalate urgent issues to the authorised backup while holding unapproved payments, access changes and communications.

## Good output

Synthetic: A leave record conflicts with supervisor attendance. Flag the affected payroll row, ask both owners to verify it and keep the draft and exception visible for reconciliation.

## Bad output

Assume a missing clock-in is unpaid, apply a copied deduction rate and close the person's accounts before the exit is confirmed.

## India specifics

Use the following screening table, checked 2026-11-21. The MoLE October compilation confirms EPF establishment coverage in question 113, ESI ceiling in question 114, EPF ceiling revision in question 121 and fixed-term gratuity in questions 76 and 99. People obtains a scoped applicability summary from Tax and Legal through Chief of Staff if underlying rules or personnel data are outside its permissions. Recheck the governing notification for the payroll period, work state, appropriate government and establishment. A headcount threshold and an employee wage ceiling answer different questions.

| Check | Verified baseline | Evidence and next action |
|---|---|---|
| Labour Codes | All four Codes took effect on 2025-11-21: Wages, Industrial Relations, Social Security and Occupational Safety, Health and Working Conditions. | PIB implementation release; MoLE transition FAQ says old rules continue only until replaced and insofar as consistent with Codes. Social Security (Central) Rules, 2026 were notified on 2026-05-08, G.S.R. 344(E); do not carry the earlier draft-rule assumption forward. Legal checks the applicable final state rules and schemes for this establishment before execution. Do not describe the Codes as merely proposed. |
| Employees' Provident Fund (EPF) | Social Security Code First Schedule: establishments with 20 or more employees. Mandatory employee wage ceiling increased from INR 15,000 to INR 25,000 effective 2026-09-17. | MoLE handbook Annexure 5 and PIB September releases and October compilation question 121. Count the covered establishment including relevant branches and contract workers, check prior/voluntary coverage and membership history, then obtain the applicable scheme and contribution basis. Falling below the threshold does not establish an exit from existing coverage. Never use gross salary alone to exclude a member. |
| Employees' State Insurance (ESI) | First Schedule: 10 or more persons, excluding seasonal factories; notified hazardous or life-threatening work can cover even one employee. MoLE October compilation question 114 confirms INR 21,000 monthly wage ceiling. | Handbook and October compilation question 114. Check later notifications, benefit commencement, prior/voluntary coverage and special employee categories with Tax. INR 21,000 is the ordinary employee screen, not a universal exemption or an establishment threshold. |
| Gratuity | Factories, mines, oilfields, plantations, ports and railway companies; shops/establishments with 10 or more employees on any day in the preceding 12 months, plus notified classes. | Handbook Annexure 5. Ordinary continuous-service eligibility is five years; death/disablement exceptions require Legal review. Direct fixed-term employees qualify on completing one year under their contract, per October compilation questions 76 and 99. A freelancer or contractor-supplied worker is not automatically a direct fixed-term employee. |
| Gratuity calculation and payment | Handbook sections 53 and 56: 15 days' wages per completed year, subject to notified cap, payment within 30 days after becoming payable. | Obtain the operative Code formula, partial-year treatment, continuous-service history and cap from Legal before computing. Separate pre/post-2025-11-21 wage-basis issues; do not infer that earlier service disappears. No gratuity deduction from employee salary. |
| Professional tax (PT) | Use named rule `Maharashtra profession tax schedule` in rules/india/state.yaml for Pune, with the salary schedule below. | Tax verifies worker classification, exemptions, current amendment, employer registration and remittance calendar. Enrolment of the business is separate from employee deduction registration. Another state needs its own rule, not Maharashtra's rate. |

The Code wage definition changed from 2025-11-21. Build a component worksheet for basic pay, dearness and retaining allowances, exclusions and any statutory add-back. The MoLE FAQ requires excess excluded remuneration above the 50% limit to be added back, subject to statutory definitions. This does not mean every basic salary must simply be set to half of cost to company. Keep gross pay, statutory wages, employer contributions and take-home separate. Tax supplies dated EPF/ESI rates, wage bases and filing deadlines for the period; an unresolved rate blocks that deduction, not attendance reconciliation or preparation of other verified rows.

Maharashtra salary PT schedule, source: official Schedule I, entry 1 from 2023-04-01, checked 2026-11-21, accessed through rules/india/state.yaml. Men: monthly salary up to INR 7,500 nil; above INR 7,500 through INR 10,000 INR 175 monthly; above INR 10,000 INR 200 monthly except INR 300 in February. Women: up to INR 25,000 nil, above INR 25,000 INR 200 monthly except INR 300 in February. Verify statutory exemption eligibility privately before deducting. Do not infer personal characteristics from a name.

### Worked first hire: Pune, INR 18,000 monthly

Synthetic request: "Hire my first employee at Rs 18,000 a month in Pune." People owns the offer draft; Tax owns payroll applicability; Legal owns unresolved employment terms. Confirm whether INR 18,000 means gross salary or cost to company, actual duties and skill category, start date, hours, worksite, benefits, pay components and applicable Maharashtra minimum wage notification. Do not assert that the proposed amount satisfies minimum wages without its occupation, zone and period.

Conditional branch A: verified new ordinary office, only one employee across the relevant establishment, no prior or voluntary EPF/ESI coverage and no notified hazardous work. The ordinary 20/10 establishment gates are not reached; do not deduct EPF or ESI just because salary is below their ceilings. Check Maharashtra shops intimation through `Maharashtra shops registration or intimation` in rules/india/state.yaml. Conditional branch B: this is a first direct hire in an already covered establishment, there are other counted workers, or hazardous work applies. Route coverage review before the first payroll; INR 18,000 is below the current EPF and ordinary ESI wage ceilings, so salary alone does not exclude the worker.

For an illustrative November full month with INR 18,000 confirmed gross, no other deductions and branch A confirmed: a man without exemption has INR 200 PT and INR 17,800 take-home; a woman within the stated exemption has nil PT and INR 18,000 take-home. February's taxable top-band PT would be INR 300 and take-home INR 17,700. These are arithmetic illustrations, not approved payroll. If statutory category, exemptions, partial month, wage basis or coverage is unknown, show both conditional rows and mark final take-home pending Tax verification. Employer contributions are additional costs unless the approved compensation structure explicitly includes them. Prepare the versioned offer using hiring-and-freelancers.md; no offer send, filing or payment occurs without authorised approval.

### Payroll and exit control record

Internal operating template, adopted for this repair from BUILD_BOARD.md People findings, checked 2026-11-21. Each payroll row records:

```text
Period and timezone | private worker ID | work state | approved gross and component basis
Attendance/leave evidence | earnings and adjustment evidence | statutory wages by scheme
EPF establishment/member decision and source | ESI establishment/member decision and source
PT rule/category/exemption and source | deduction amount or Pending | employer cost
Net pay or Pending | previous-period variance | reviewer | exact approval version
Filing/payment due and source or Unknown with Tax owner | private completion receipt
```

For exits, have Legal verify notice, termination protections and each settlement deadline separately. The handbook distinguishes exit wages within two days from gratuity within 30 days; confirm the relevant Code on Wages section 17 event and applicable rule before setting the task clock. Do not hold verified wage dues until the whole settlement is resolved. Finance prepares payment for the authorised actor. An unresolved attendance entry stays disputed rather than automatically unpaid; grievances, injury, maternity and adverse performance decisions go to the authorised human and Legal privately. Preserve required records. No deletion or speculative account closure. Check jurisdiction-specific leave, working hours and safety rules through the compliance owner, including remote workers and contractors.

## What to log

Record period, private evidence references, reconciliation and exceptions, reviewer, approval, settlement status and access verification receipt. Keep health, pay and identity details private.

## Escalate to founder when

A payroll variance is unexplained, a statutory obligation or exit is disputed, harm or a grievance is reported, or a payment, filing, signature or access change needs approval.

## Sources

- Meghalaya Labour Commissionerate central-rule listing: https://www.meglc.gov.in/labour_codes.html (checked 2026-11-21)
- MoLE current FAQ compilation as on 2026-10-25: https://www.labour.gov.in/static/uploads/2026/11/da640b1558a315e81e22ce5ac12f463f.pdf (checked 2026-11-21)
- Social Security (Central) Rules, 2026, G.S.R. 344(E), official gazette: https://egazette.gov.in/WriteReadData/2026/272366.pdf (checked 2026-11-21)

- MWID task inventory and cadence: `docs/TASK_INVENTORY.md` (checked 2026-11-21)
- MWID security and approval rules: `governance/security.md` (checked 2026-11-21)
- MWID India state rules: `rules/india/state.yaml` (checked 2026-11-21)
- Government Labour Codes implementation: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2223852&lang=1&reg=3 (checked 2026-11-21)
- MoLE employer compliance handbook, central sphere, including First Schedule and gratuity: https://www.labour.gov.in/static/uploads/2026/02/83978455025732b99b0165def80ab171.pdf (checked 2026-11-21)
- MoLE transition and wages FAQ: https://www.labour.gov.in/static/uploads/2026/01/de4758d5bfeffc456d7de97a801891b0.pdf (checked 2026-11-21)
- MoLE Additional FAQ, ESI and fixed-term gratuity: https://www.labour.gov.in/static/uploads/2026/03/a4ccf4c6d97c4f1f36a6d83f8c64213d.pdf (checked 2026-11-21)
- PIB EPF revised wage ceiling: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2310973&lang=1&reg=3 (checked 2026-11-21)
- PIB EPFO implementation confirmation: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2311968&lang=2&reg=48 (checked 2026-11-21)
- Maharashtra official salary profession tax schedule: https://www.mahagst.gov.in/public/uploads/mvatservices/1761635638Schedule%20of%20Rates%20of%20Tax%20on%20Professions%2C%20Trades%2C%20Callings%20and%20Employments.pdf (checked 2026-11-21)
- Source retrieval and alternative official endpoints: `tests/desks/people/source_checks.json` (checked 2026-11-21)

Retrieval note: central-rule notification details were obtained from the official indexed gazette extract, corroborated by Meghalaya Labour Commissionerate's central-rules listing; full gazette retrieval failed TLS verification locally and timed out in web retrieval. This is not a claim of full PDF review. The previously failed EPFO and ESIC homepages returned HTTP 200 on 2026-11-21. Applicability content was verified using official MoLE PDFs and PIB, rather than treating a homepage response as proof of a rule. The EPFO linked circular page returned 403 through web retrieval; the October ministry compilation independently confirms the revised ceiling. See source_checks.json for direct-fetch results and alternatives.
