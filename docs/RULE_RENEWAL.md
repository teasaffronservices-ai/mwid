# Overdue rule runbook

Checked 2026-11-27 (table printed by `python3 tools/rule_figures.py --runbook` from rules/india; 4 more rules read by hand that day and renewed with confirmed_by builder-read: Maharashtra shops registration, Monthly GSTR-1 baseline, Meghalaya profession tax routing on a new gazette source, Delhi profession tax after OCR). Applies to every rule whose `next_check` has passed or is within 7 days. Onboarding stops routing an overdue rule as settled, so use this table instead of guessing.

**Any overdue rule, 3 steps.** (1) From a machine with open internet run `python3 tools/recheck_rules.py --report-source-outages` (re-fetches into private evidence, never renews) and `python3 tools/rule_figures.py` (prints, per rule, the HTTP status and which figures of `value` were or were not found in the source text; it edits nothing). (2) The founder, their CA or the Tax and Compliance desk opens the source, reads amendments, and confirms or corrects `value`; then set `checked` to today, `next_check` by source type (30 days notification driven, 45 state, 60 to 90 slabs), a `confirmed:` line naming what was read and any amending notification, and `confirmed_by: person` (or `figure-match` when only rule_figures.py matched every figure). Keep the spread: no 7-day span may hold over a third of re-verified rules (validate.py enforces it). (3) Meanwhile tell the founder: "This rule was last verified on <checked> and is due for review; I will not treat it as current. Please confirm with your CA or the official source before acting, and I will not file, pay or publish on it."

Before committing a renewal, run `python tools/check_all.py --simulate-renewal` from a full Git checkout. It tests the tracked working files in a temporary copy, including the saved simulation replay, which uses its historical provenance dates and needs no regeneration for date-only renewals. The dry run changes only dates in the temporary rules and applies no legal verification. It puts at most five new review dates in any seven-day window, starting thirty days out. See [the build board](../BUILD_BOARD.md), checked 2026-12-02 UTC.

Never move `next_check` later without a new `checked` date.

A missing figure from the matcher means "read the page", never "not in the source": Notification 19/2021 gives its Rs 250, 1000 and 2500 caps in words ("two thousand and five hundred rupees") split across table columns, and the matcher still misses it. Read the source before saying a figure is absent.

The HTTP column is printed by `python3 tools/rule_figures.py --runbook`, never typed by hand, and records what the cloud runner got on 2026-11-27. validate.py treats a rule with a non-200 value here as unreachable and exempts only those from the 7-day spread cap; a rule on a source that answered 200 always counts, read or not. Delete a row when the rule is renewed, and rerun `python3 tools/rule_figures.py --runbook` to refresh the table.

| File | Rule | HTTP | Why unconfirmed | Confirm at (official source) |
|---|---|---|---|---|
| state.yaml | Uttar Pradesh profession tax repeal routing | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://niveshmitra.up.nic.in/eodbp.aspx |
| state.yaml | Jammu and Kashmir profession tax applicability | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://singlewindow.jk.gov.in/assets/pdfs/State_Taxes.pdf |

After updating a rule or the table, run `python tools/validate.py`.
It requires the table to list each unconfirmed India rule exactly once,
with the source URL from the current rule. Remove a row when the rule is
confirmed. A valid row records reachability evidence from the fetch run.
See the [runbook sync acceptance criteria](../BUILD_BOARD.md), checked 2026-11-27.

## New laws and the known list

`python3 tools/new_laws.py show Maharashtra` prints Acts, Bills and Ordinances that are in the PRS lists and not in [legal/laws_known.txt](../legal/laws_known.txt), with the duties each name may change. The daily rules page prints the same for every State. To clear them:

1. Read each law named against a duty. Correct the row in `legal/obligations.yaml` or `legal/state_pages.yaml`, with new words, source and date. Say whether a Bill has started.
2. Run `python3 tools/pages.py`, then `python3 tools/new_laws.py accept`. It refuses if any list did not open. Never accept a law nobody has read against the duties: founders would stop being warned about it.

A founder's AI may also send lines from `python3 mwid.py legal updates` as an issue. Open the source yourself before changing a row. The lists hold no rules, circulars or city orders, so step 1 of every duty is still its own search.

## Grouped expiry warnings

The validator and daily heartbeat review flag more than five expiries in a seven-day window starting within fourteen days or already overdue. The review artifact lists the rule names, due dates and source URLs for grouped expiries. It also names the overdue rules held for Tax review, including sources that are reachable but still need a legal reading. Overdue profession tax decisions remain held for Tax until the operative sources are verified. See the [board requirement](../BUILD_BOARD.md), checked 2026-12-02 UTC.


## Profession tax rules held for source verification

On 2026-12-02 UTC the cloud proxy returned HTTP 403 at CONNECT for every source below. All entries were due on 2026-12-01. Tax and Compliance owns the hold. In onboarding, the expired rules route to state-rule verification. Before removing a hold, confirm the operative text and amendments for the actual workplace, then follow the renewal steps above. The original dates remain as the record of the missed recheck. A new spread of review dates depends on successful verification.

| Held rule | Last verified | Official source attempted 2026-12-02 UTC |
|---|---|---|
| Maharashtra profession tax schedule | 2026-11-21 | [Source](https://www.mahagst.gov.in/public/uploads/mvatservices/1761635638Schedule%20of%20Rates%20of%20Tax%20on%20Professions%2C%20Trades%2C%20Callings%20and%20Employments.pdf) |
| Uttar Pradesh profession tax repeal routing | 2026-11-22 | [Source](https://niveshmitra.up.nic.in/eodbp.aspx) |
| Rajasthan profession tax notification rescission | 2026-11-22 | [Source](https://www.indiacode.nic.in/bitstream/123456789/18855/1/rtptce%2C_2000.pdf) |
| Mizoram profession tax evidence routing | 2026-11-22 | [Source](https://www.indiacode.nic.in/bitstream/123456789/11813/1/ex-514_1995.pdf) |
| Jammu and Kashmir profession tax applicability | 2026-11-22 | [Source](https://singlewindow.jk.gov.in/assets/pdfs/State_Taxes.pdf) |

Odisha’s hold was released on 2026-12-03 UTC after reading the [Repeal Act](https://finance.odisha.gov.in/sites/default/files/2026-11/PT%20Repeal%20Act%202026.pdf), [preceding ordinance](https://www.igrodisha.gov.in/Admin/News/DocumentView.ashx?id=203#page=2) and [Finance Department index](https://finance.odisha.gov.in/en/notification/tax-profession). The next check is 2027-01-05, brought forward from the state-rule interval to avoid adding to the January expiry cluster. Earlier arrears and proceedings remain for Tax review.

Chhattisgarh’s hold was released on 2026-12-03 UTC after reading the indexed English text of the [exemption notification](https://comtax.cg.nic.in/pages/74.pdf#page=2) and the [state response to the Third State Finance Commission](https://finance.cg.gov.in/state_finance_commission/TSFC/Reports/English/Com_book.pdf#page=57). The next check is 2027-01-02 to keep every seven-day window containing that date within five reviews. Historical periods and separate local levies remain for Tax review.

### Checking a saved quote source

If the cloud proxy blocks retrieval, save the PDF directly from the rule's official source on a machine that can reach it. Run `python tools/rule_figures.py --saved-pdf "Delhi profession tax local-body screening" /path/to/report.pdf`. Use the exact rule name. Save the output with the download URL and date. The output identifies the rule and expected URL, hashes the supplied bytes and checks the quote through the rule's page-specific extraction or OCR. A matching quote verifies the supplied copy. Live retrieval and document provenance still require their own evidence. See [the checker](../tools/rule_figures.py), checked 2026-12-03 UTC.

Gujarat’s evidence-screening hold was released on 2026-12-03 UTC after reading [section 5 of the consolidated Act](https://commercialtax.gujarat.gov.in/vatwebsite/download/rule/Ptact.pdf#page=8), the [eNagar guidance](https://enagar2.gujarat.gov.in/enagarcms/professional-tax) and the [certificate example](https://enagar2.gujarat.gov.in/enagarcms/images/pdf/eNagar2_English_UserManual/eNagar2_Professional_Tax_User_Manual_V1.pdf#page=76). The former schedule source was last verified on 2026-11-22 and its missed 2026-12-01 review remains part of the hold history. The next check is 2026-12-29 to keep all seven-day windows containing it within five reviews. Current rates and individual liability remain for separate Tax verification.

Bihar’s evidence-screening hold was released on 2026-12-03 UTC after reading [section 6 of the Act](https://www.indiacode.nic.in/bitstream/123456789/7872/1/10-11.pdf), the [department registration guide](https://www.biharcommercialtax.gov.in/bweb/download/Help/Guidebook_for_registration.pdf#page=12) and the [published rule 3 amendment](https://upload.indiacode.nic.in/showfile?actid=AC_BR_59_737_00015_00015_1552647472003&filename=23_13.01.2022_profession_tax_rule_amendment.pdf&type=rule#page=3). The original 2026-12-01 review was missed. The next check is 2026-12-26 to keep seven-day windows containing it within five reviews. Current rates and individual liability remain for Tax to verify.

Assam’s evidence-screening hold was released on 2026-12-03 UTC after reading [section 5A](https://tax.assam.gov.in/circular/circular/apt/act/ch1.pdf#page=3), [Form IA](https://tax.assam.gov.in/circular/circular/apt/form/f1a.pdf) and the [Gazette text of the 2021 amendment](https://prsindia.org/files/bills_acts/acts_states/assam/1947/1947Assam6.pdf#page=69), identified in the [Legislative Department record](https://legislative.assam.gov.in/documents-detail/the-assam-professions-trades-callings-and-employments-taxationamendment-act). The original 2026-12-01 review was missed. The next check is 2026-12-23 to keep seven-day windows containing it within five reviews. Current rates and eligibility for deemed registration remain case-specific Tax checks.

Andhra Pradesh’s evidence-screening hold was released on 2026-12-04 UTC after reading [section 6 of the Act](https://www.indiacode.nic.in/bitstream/123456789/16343/1/act_no_22_of_1987.pdf#page=5) and the [state industrial policy](https://apmsmeone.ap.gov.in/Data/ExistingPolicy/2025INDS_35747_MS28_E.pdf#page=27). The original 2026-12-01 review was missed. The next check is 2026-12-23 to keep seven-day windows containing it within five reviews. Current rates, exemptions and individual liability remain for Tax to verify.

Sikkim’s evidence-screening hold was released on 2026-12-04 UTC after reading [rule 5](https://www.sikkimtax.gov.in/wp-content/uploads/2011/08/PT-RULES.pdf#page=4), [Form 2](https://www.sikkimtax.gov.in/wp-content/uploads/2011/08/PT-RULES.pdf#page=15) and the [department public notice](https://eservices.sikkimtax.gov.in/index.php/site/login). The original 2026-12-01 review was missed. The next check is 2026-12-22 to keep seven-day windows containing it within five reviews. Current rates and individual liability remain for Tax to verify.

Tripura’s evidence-screening hold was released on 2026-12-04 UTC after reading [section 5 of the Act](https://taxes.tripura.gov.in/sites/default/files/2024-04/The%20Tripura%20Professions%20Act.pdf#page=5), the [certificate rules](https://taxes.tripura.gov.in/sites/default/files/2024-05/The_Tripura_Professions_rules.pdf#page=3) and the [delegation notice](https://taxes.tripura.gov.in/sites/default/files/2025-07/Delegation%20of%20Powers%20under%20TVAT%2C%20Agri.%20Income%20Tax%2C%20State%20Excise%20%20Profession%20Tax.pdf#page=1). The original 2026-12-01 review was missed. The next check is 2026-12-21 to keep seven-day windows containing it within five reviews. Current rates, exemptions and individual liability remain for Tax to verify.

Madhya Pradesh’s evidence-screening hold was released on 2026-12-04 UTC after reading [section 8 of the Act](https://mptax.mp.gov.in/mpvatweb/download/act/pdf/PTACTRules.pdf#page=4), the [employer certificate form](https://mptax.mp.gov.in/mpvatweb/download/act/pdf/PTACTRules.pdf#page=24) and the [Gazette amendment](https://mptax.mp.gov.in/mpvatweb/download/home/ptadd_and_notification.pdf#page=5). The original 2026-12-01 review was missed. The next check is 2026-12-19 to keep seven-day windows containing it within five reviews. Current rates and individual liability remain for Tax to verify.

West Bengal’s evidence-screening hold was released on 2026-12-04 UTC after reading [section 5 of the Act](https://comtax.wb.gov.in/Act_Rule_Schedule_Form/PT_Act.pdf#page=3). The department’s [separate forms](https://comtax.wb.gov.in/Act_Rule_Schedule_Form/ptforms.htm) were checked on 2026-11-29 UTC. The original 2026-12-01 review was missed. The next check is 2026-12-16 to keep seven-day windows containing it within five reviews. Current rates, amendments affecting an individual case and liability remain for Tax to verify.

Punjab’s evidence-screening hold was released on 2026-12-04 UTC after reading the [department registration listing](https://psdt.punjab.gov.in/) and the [Gazette amendment](https://psdt.punjab.gov.in/docs/Form17Document.pdf#page=2). The original 2026-12-01 review was missed. The next check is 2026-12-16 to keep seven-day windows containing it within five reviews. Current rates, provision-specific commencement and individual liability remain for Tax to verify.

Jharkhand’s evidence-screening hold was released on 2026-12-04 UTC after reading [section 7 of the Act](https://www.indiacode.nic.in/bitstream/123456789/5445/1/the_jharkhand_tax_on_professions%2C_traders%2C_calling_and_employments_act%2C_2011.pdf#page=24) and the [registration forms index](https://upload.indiacode.nic.in/showfile?actid=AC_JH_70_697_00005_00005_1545653616669&filename=jharkhand_professional_tax_rules%2C_2012.pdf&type=rule#page=10). The [Gazette schedule notification](https://ctax.jharkhand.gov.in/documents/10231/104270445/Professional%2BTax%2BNotification/bb0ff82b-0d45-4632-bf45-ea835e1f56db) was checked on 2026-12-01 UTC. The next check is 2026-12-15 to keep seven-day windows containing it within five reviews. Current rates and individual liability remain for Tax to verify.

Manipur’s evidence-screening hold was released on 2026-12-04 UTC after reading the [registration clause](https://manipurtaxes.gov.in/media/filer_public/aa/ef/aaef5eab-6718-4167-8c39-c9462ee25f64/4_pt_5th_amendment.pdf#page=3), [department FAQ](https://professionaltax.mn.gov.in/Files/FAQ_PTax_08032019.pdf) and [Ninth Amendment Gazette](https://manipurgovtpress.nic.in/media/gazzete/EOG_431_06-03-2020.pdf#page=1). The next check is 2026-12-14 to keep seven-day windows containing it within five reviews. Current rates, commencement notices and individual liability remain for Tax to verify.

Puducherry’s local-body screening hold was released on 2026-12-05 UTC after reading the [municipal amendment](https://lad.py.gov.in/sites/default/files/profession-tax-municipalities-act-no.5.pdf#page=2) and [department guidance](https://lad.py.gov.in/sites/default/files/ladprofessionaltaxrules.pdf#page=1). The original 2026-12-01 review was missed. The next check is 2026-12-12 to keep seven-day windows containing it within five reviews. The actual local-body assessment remains for Tax to verify.

Haryana’s screening hold was released on 2026-12-05 UTC after reading the [department statement citing the Excise and Taxation memo](https://www.skill.haryana.gov.in/content/pdfs/Professional%20Tax-%20Haryana.pdf#page=1) and checking for later changes. The [State Finance Commission report](https://haryanadp.gov.in/wp-content/uploads/2025/01/6th-State-Finance-Commission-Report.pdf#page=61) was checked on 2026-12-02. The original review was due 2026-12-01. The next check is 2026-12-09 to keep seven-day windows containing it within five reviews. Other workplace jurisdictions require separate verification.

Karnataka’s online-application hold was released on 2026-12-05 UTC after reading the [Finance Department proceedings](https://gst.kar.nic.in/latestupdates/PTProceedng10225.pdf#page=2). The original review was due 2026-12-01. The next check is 2026-12-09 to keep seven-day windows containing it within five reviews. Current amounts and filing dates remain separate Tax checks.

2026-12-13 IST. Read the FSSAI turnover order and transition FAQ, MSME amendment and CGST section 36 including its proviso. The three corresponding entries in the previous outage history are historical. See [business](../rules/india/business.yaml) and [GST](../rules/india/gst.yaml) for operative scope, locators and review dates. These source readings do not certify founder eligibility or exhaust later amendments.

2026-12-13 IST. Also read [the e-invoice amendment](../rules/india/gst.yaml) and [the phased commencement notification](../rules/india/privacy.yaml). Scope is limited to those instruments.

2026-12-13 IST. Read the e-way bill portal FAQ for ordinary validity and the central threshold. State and cargo exceptions still need confirmation. See [GST source locators](../rules/india/gst.yaml).

2026-12-13 IST. [Income tax](../rules/india/income-tax.yaml) source review covers statement manuals, contractor, professional and goods withholding, advance tax and the return category table. Verify period-specific amendments, applicability and extensions before use.

2026-12-13 IST. Read CGST section 22, Rule 62 amendment, FSSAI labelling Version IX and Maharashtra Schedule I. The portal welcome kit annual GSTR-4 date predates the amended calendar. Retain its quarterly entry only. Check extensions and state-specific scope before use. See [GST](../rules/india/gst.yaml), [labelling](../rules/india/consumer-labelling.yaml) and [state](../rules/india/state.yaml).

2026-12-13 IST. Reviewed five [state routing entries](../rules/india/state.yaml) for Karnataka, Haryana, Rajasthan, Mizoram and Puducherry. Preserve the Uttar Pradesh authority hold and the conflicting Jammu and Kashmir sources for escalation. No determination of actual payroll liability.
