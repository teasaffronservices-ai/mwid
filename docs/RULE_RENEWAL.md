# Overdue rule runbook

Checked 2026-11-27 (table printed by `python3 tools/rule_figures.py --runbook` from rules/india; 4 more rules read by hand that day and renewed with confirmed_by builder-read: Maharashtra shops registration, Monthly GSTR-1 baseline, Meghalaya profession tax routing on a new gazette source, Delhi profession tax after OCR). Applies to every rule whose `next_check` has passed or is within 7 days. Onboarding stops routing an overdue rule as settled, so use this table instead of guessing.

**Any overdue rule, 3 steps.** (1) From a machine with open internet run `python3 tools/recheck_rules.py --report-source-outages` (re-fetches into private evidence, never renews) and `python3 tools/rule_figures.py` (prints, per rule, the HTTP status and which figures of `value` were or were not found in the source text; it edits nothing). (2) The founder, their CA or the Tax and Compliance desk opens the source, reads amendments, and confirms or corrects `value`; then set `checked` to today, `next_check` by source type (30 days notification driven, 45 state, 60 to 90 slabs), a `confirmed:` line naming what was read and any amending notification, and `confirmed_by: person` (or `figure-match` when only rule_figures.py matched every figure). Keep the spread: no 7-day span may hold over a third of re-verified rules (validate.py enforces it). (3) Meanwhile tell the founder: "This rule was last verified on <checked> and is due for review; I will not treat it as current. Please confirm with your CA or the official source before acting, and I will not file, pay or publish on it."

Before committing a renewal, run `python tools/check_all.py --simulate-renewal` from a full Git checkout. It tests the tracked working files in a temporary copy, including the saved simulation replay, which uses its historical provenance dates and needs no regeneration for date-only renewals. The dry run changes only dates in the temporary rules and applies no legal verification. It puts at most five new review dates in any seven-day window, starting thirty days out. See [the build board](../BUILD_BOARD.md), checked 2026-12-02 UTC.

Never move `next_check` later without a new `checked` date.

A missing figure from the matcher means "read the page", never "not in the source": Notification 19/2021 gives its Rs 250, 1000 and 2500 caps in words ("two thousand and five hundred rupees") split across table columns, and the matcher still misses it. Read the source before saying a figure is absent.

The HTTP column is printed by `python3 tools/rule_figures.py --runbook`, never typed by hand, and records what the cloud runner got on 2026-11-27. validate.py treats a rule with a non-200 value here as unreachable and exempts only those from the 7-day spread cap; a rule on a source that answered 200 always counts, read or not. Delete a row when the rule is renewed, and rerun `python3 tools/rule_figures.py --runbook` to refresh the table.

| File | Rule | HTTP | Why unconfirmed | Confirm at (official source) |
|---|---|---|---|---|
| business.yaml | FSSAI turnover categories | 502 | no HTTP 200 from the cloud runner (502); open from a machine with open internet | https://www.fssai.gov.in/upload/advisories/2026/03/69b4054bb6cd6Order%20dated%2013thMarch2026_Revised%20Turnover%20threshold.pdf |
| business.yaml | Udyam MSME classification | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://www.udyamregistration.gov.in/Important.aspx |
| consumer-labelling.yaml | FSSAI food labelling and display | 502 | no HTTP 200 from the cloud runner (502); open from a machine with open internet | https://www.fssai.gov.in/upload/uploadfiles/files/Comp_Labelling%20Display_Version%20VIII_09_09_2025.pdf |
| gst.yaml | GST registration base thresholds | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://taxinformation.cbic.gov.in/content-page/explore-act/1000291/1000001 |
| gst.yaml | E-invoice threshold amendment | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://einvoice6.gst.gov.in/content/wp-content/uploads/2023/05/GST-notification-10-central-tax-english-2023.pdf |
| gst.yaml | E-way bill Rule 138 threshold | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://docs.ewaybillgst.gov.in/html/faq_new.html |
| gst.yaml | E-way bill ordinary cargo validity | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://docs.ewaybillgst.gov.in/html/faq_new.html |
| gst.yaml | GST books retention section 36 | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://taxinformation.cbic.gov.in/content-page/explore-act/1000306/1000001 |
| gst.yaml | Composition filing calendar | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://nacin.gov.in/Documents/e-Books/GST%20Handbook%203rd%20Edition%20-%20August%202025%20-%20NACIN%20Visakhapatnam.pdf |
| income-tax.yaml | TDS quarterly statements baseline | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf/dda21cfd-28be-d931-ad5c-6459ecbd2ea7?download=true&t=1775128133037&version=2.0 |
| income-tax.yaml | Resident contractor TDS | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://www.incometaxindia.gov.in/documents/20117/42998/Section-393_2026-03-27_10-53-24_00f77b_en.pdf/e3e175fc-b0b9-b1b1-b533-083cff93fcbd?t=1774632229010&version=12.0 |
| income-tax.yaml | Resident professional TDS | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://www.incometaxindia.gov.in/documents/20117/42998/Section-393_2026-03-27_10-53-24_00f77b_en.pdf/e3e175fc-b0b9-b1b1-b533-083cff93fcbd?t=1774632229010&version=12.0 |
| income-tax.yaml | Resident goods purchase TDS | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://www.incometaxindia.gov.in/documents/20117/42998/Section-393_2026-03-27_10-53-24_00f77b_en.pdf/e3e175fc-b0b9-b1b1-b533-083cff93fcbd?t=1774632229010&version=12.0 |
| income-tax.yaml | Advance tax instalments | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://wmstatic-prd.incometaxindia.gov.in/web/guest/w/section-408-6 |
| income-tax.yaml | ITR category baseline | 403 | no HTTP 200 from the cloud runner (403); open from a machine with open internet | https://www.incometaxindia.gov.in/w/section-263-72 |
| privacy.yaml | DPDP Act phased commencement | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://egazette.gov.in/WriteReadData/2025/267647.pdf |
| state.yaml | Maharashtra profession tax schedule | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://www.mahagst.gov.in/public/uploads/mvatservices/1761635638Schedule%20of%20Rates%20of%20Tax%20on%20Professions%2C%20Trades%2C%20Callings%20and%20Employments.pdf |
| state.yaml | Jharkhand profession tax screening | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://ctax.jharkhand.gov.in/documents/10231/0/A%2BGiant%2BLeap%2B-%2BRevenue%2BAugmentation/7074ea1d-d15d-4840-8171-3eaefbc2b05f |
| state.yaml | Manipur profession tax screening | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://www.professionaltax.mn.gov.in/Files/FAQ_PTax_08032019.pdf |
| state.yaml | Karnataka profession tax online applications | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://gst.kar.nic.in/latestupdates/PTProceedng10225.pdf |
| state.yaml | Haryana no profession tax | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://skill.haryana.gov.in/content/pdfs/Professional%20Tax-%20Haryana.pdf |
| state.yaml | Madhya Pradesh profession tax evidence routing | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://mptax.mp.gov.in/mpvatweb/download/act/pdf/PTACTRules.pdf |
| state.yaml | West Bengal profession tax evidence routing | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://comtax.wb.gov.in/?cat=Y |
| state.yaml | Punjab profession tax evidence routing | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://psdt.punjab.gov.in/ |
| state.yaml | Uttar Pradesh profession tax repeal routing | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://niveshmitra.up.nic.in/eodbp.aspx |
| state.yaml | Rajasthan profession tax notification rescission | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://www.indiacode.nic.in/bitstream/123456789/18855/1/rtptce%2C_2000.pdf |
| state.yaml | Mizoram profession tax evidence routing | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://www.indiacode.nic.in/bitstream/123456789/11813/1/ex-514_1995.pdf |
| state.yaml | Puducherry profession tax local-body screening | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://lad.py.gov.in/sites/default/files/profession-tax-municipalities-act-no.5.pdf |
| state.yaml | Jammu and Kashmir profession tax applicability | 0 | no HTTP 200 from the cloud runner (no response); open from a machine with open internet | https://singlewindow.jk.gov.in/assets/pdfs/State_Taxes.pdf |

After updating a rule or the table, run `python tools/validate.py`.
It requires the table to list each unconfirmed India rule exactly once,
with the source URL from the current rule. Remove a row when the rule is
confirmed. A valid row records reachability evidence from the fetch run.
See the [runbook sync acceptance criteria](../BUILD_BOARD.md), checked 2026-11-27.

## Grouped expiry warnings

The validator and daily heartbeat review flag more than five expiries in a seven-day window starting within fourteen days or already overdue. The review artifact lists the rule names, due dates and source URLs for grouped expiries. It also names the overdue rules held for Tax review, including sources that are reachable but still need a legal reading. Overdue profession tax decisions remain held for Tax until the operative sources are verified. See the [board requirement](../BUILD_BOARD.md), checked 2026-12-02 UTC.


## Profession tax rules held for source verification

On 2026-12-02 UTC the cloud proxy returned HTTP 403 at CONNECT for every source below. All entries were due on 2026-12-01. Tax and Compliance owns the hold. In onboarding, the expired rules route to state-rule verification. Before removing a hold, confirm the operative text and amendments for the actual workplace, then follow the renewal steps above. The original dates remain as the record of the missed recheck. A new spread of review dates depends on successful verification.

| Held rule | Last verified | Official source attempted 2026-12-02 UTC |
|---|---|---|
| Maharashtra profession tax schedule | 2026-11-21 | [Source](https://www.mahagst.gov.in/public/uploads/mvatservices/1761635638Schedule%20of%20Rates%20of%20Tax%20on%20Professions%2C%20Trades%2C%20Callings%20and%20Employments.pdf) |
| Jharkhand profession tax screening | 2026-11-21 | [Source](https://ctax.jharkhand.gov.in/documents/10231/0/A%2BGiant%2BLeap%2B-%2BRevenue%2BAugmentation/7074ea1d-d15d-4840-8171-3eaefbc2b05f) |
| Manipur profession tax screening | 2026-11-21 | [Source](https://www.professionaltax.mn.gov.in/Files/FAQ_PTax_08032019.pdf) |
| Karnataka profession tax online applications | 2026-11-22 | [Source](https://gst.kar.nic.in/latestupdates/PTProceedng10225.pdf) |
| Haryana no profession tax | 2026-11-22 | [Source](https://skill.haryana.gov.in/content/pdfs/Professional%20Tax-%20Haryana.pdf) |
| Madhya Pradesh profession tax evidence routing | 2026-11-22 | [Source](https://mptax.mp.gov.in/mpvatweb/download/act/pdf/PTACTRules.pdf) |
| West Bengal profession tax evidence routing | 2026-11-22 | [Source](https://comtax.wb.gov.in/?cat=Y) |
| Punjab profession tax evidence routing | 2026-11-22 | [Source](https://psdt.punjab.gov.in/) |
| Uttar Pradesh profession tax repeal routing | 2026-11-22 | [Source](https://niveshmitra.up.nic.in/eodbp.aspx) |
| Rajasthan profession tax notification rescission | 2026-11-22 | [Source](https://www.indiacode.nic.in/bitstream/123456789/18855/1/rtptce%2C_2000.pdf) |
| Mizoram profession tax evidence routing | 2026-11-22 | [Source](https://www.indiacode.nic.in/bitstream/123456789/11813/1/ex-514_1995.pdf) |
| Puducherry profession tax local-body screening | 2026-11-22 | [Source](https://lad.py.gov.in/sites/default/files/profession-tax-municipalities-act-no.5.pdf) |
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
