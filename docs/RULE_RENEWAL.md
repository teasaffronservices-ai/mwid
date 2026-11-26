# Overdue rule runbook

Checked 2026-11-26 (regenerated from rules/india with the figure matcher, tools/rule_figures.py). Applies to every rule whose `next_check` has passed or is within 7 days. Onboarding stops routing an overdue rule as settled, so use this table instead of guessing.

**Any overdue rule, 3 steps.** (1) From a machine with open internet run `python3 tools/recheck_rules.py --report-source-outages` (re-fetches into private evidence, never renews) and `python3 tools/rule_figures.py` (prints, per rule, the HTTP status and which figures of `value` were or were not found in the source text; it edits nothing). (2) The founder, their CA or the Tax and Compliance desk opens the source, reads amendments, and confirms or corrects `value`; then set `checked` to today, `next_check` by source type (30 days notification driven, 45 state, 60 to 90 slabs), a `confirmed:` line naming what was read and any amending notification, and `confirmed_by: person` (or `figure-match` when only rule_figures.py matched every figure). Keep the spread: no 7-day span may hold over a third of re-verified rules (validate.py enforces it). (3) Meanwhile tell the founder: "This rule was last verified on <checked> and is due for review; I will not treat it as current. Please confirm with your CA or the official source before acting, and I will not file, pay or publish on it."

Never move `next_check` later without a new `checked` date.

| File | Rule | Confirm at (official source) |
|---|---|---|
| business.yaml | FSSAI turnover categories | https://www.fssai.gov.in/upload/advisories/2026/03/69b4054bb6cd6Order%20dated%2013thMarch2026_Revised%20Turnover%20threshold.pdf |
| business.yaml | Udyam MSME classification | https://www.udyamregistration.gov.in/Important.aspx |
| business.yaml | Company books retention section 128 | https://indiacode.gov.in/server/api/core/bitstreams/95902c38-5947-4457-a431-5062e234cab0/content |
| consumer-labelling.yaml | Legal Metrology packaged commodity declarations | https://www.pib.gov.in/PressReleasePage.aspx?PRID=1602472 |
| consumer-labelling.yaml | FSSAI food labelling and display | https://www.pib.gov.in/PressReleasePage.aspx?PRID=2227420 |
| consumer-labelling.yaml | CCPA misleading advertisements and endorsements | https://www.pib.gov.in/PressReleasePage.aspx?PRID=1897389 |
| gst.yaml | GST registration base thresholds | https://taxinformation.cbic.gov.in/content-page/explore-act/1000291/1000001 |
| gst.yaml | Monthly GSTR-1 baseline | https://tutorial.gst.gov.in/downloads/news/welcome_kit_for_new_taxpyers.pdf |
| gst.yaml | E-invoice threshold amendment | https://einvoice6.gst.gov.in/content/wp-content/uploads/2023/05/GST-notification-10-central-tax-english-2023.pdf |
| gst.yaml | E-way bill Rule 138 threshold | https://docs.ewaybillgst.gov.in/html/faq_new.html |
| gst.yaml | E-way bill ordinary cargo validity | https://docs.ewaybillgst.gov.in/html/faq_new.html |
| gst.yaml | GST books retention section 36 | https://taxinformation.cbic.gov.in/content-page/explore-act/1000306/1000001 |
| gst.yaml | Composition filing calendar | https://nacin.gov.in/Documents/e-Books/GST%20Handbook%203rd%20Edition%20-%20August%202025%20-%20NACIN%20Visakhapatnam.pdf |
| gst.yaml | GSTR-3B daily late fee | https://gstcouncil.gov.in/sites/default/files/2024-05/notfctn-76-central-tax-english-2018.pdf |
| gst.yaml | GSTR-3B late fee caps | https://gstcouncil.gov.in/sites/default/files/2024-05/notfctn-19-central-tax-english-2021.pdf |
| gst.yaml | GST delayed payment interest | https://www.gstcouncil.gov.in/sites/default/files/2024-04/notfctn-13-central-tax-english.pdf |
| gst.yaml | Small goods seller ECO exemption | https://gstcouncil.gov.in/sites/default/files/2024-05/gst-ct-34-2023.pdf |
| gst.yaml | Composition credit and collection restriction | https://tgct.gov.in/tgportal/GST/GstHandbook/Composition_GST_%28Feb%2026%29.pdf |
| income-tax.yaml | TDS quarterly statements baseline | https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf/dda21cfd-28be-d931-ad5c-6459ecbd2ea7?download=true&t=1775128133037&version=2.0 |
| income-tax.yaml | Resident contractor TDS | https://www.incometaxindia.gov.in/documents/20117/42998/Section-393_2026-03-27_10-53-24_00f77b_en.pdf/e3e175fc-b0b9-b1b1-b533-083cff93fcbd?t=1774632229010&version=12.0 |
| income-tax.yaml | Resident professional TDS | https://www.incometaxindia.gov.in/documents/20117/42998/Section-393_2026-03-27_10-53-24_00f77b_en.pdf/e3e175fc-b0b9-b1b1-b533-083cff93fcbd?t=1774632229010&version=12.0 |
| income-tax.yaml | Resident goods purchase TDS | https://www.incometaxindia.gov.in/documents/20117/42998/Section-393_2026-03-27_10-53-24_00f77b_en.pdf/e3e175fc-b0b9-b1b1-b533-083cff93fcbd?t=1774632229010&version=12.0 |
| income-tax.yaml | Advance tax instalments | https://wmstatic-prd.incometaxindia.gov.in/web/guest/w/section-408-6 |
| income-tax.yaml | ITR category baseline | https://www.incometaxindia.gov.in/w/section-263-72 |
| income-tax.yaml | AY 2026-27 audit category extension | https://www.incometax.gov.in/iec/foportal/sites/default/files/2026-09/Circular-7-2026.pdf |
| privacy.yaml | DPDP Act phased commencement | https://egazette.gov.in/WriteReadData/2025/267647.pdf |
| privacy.yaml | DPDP consent and withdrawal | https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf |
| privacy.yaml | DPDP notice content | https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf |
| state.yaml | Maharashtra profession tax schedule | https://www.mahagst.gov.in/public/uploads/mvatservices/1761635638Schedule%20of%20Rates%20of%20Tax%20on%20Professions%2C%20Trades%2C%20Callings%20and%20Employments.pdf |
| state.yaml | Maharashtra shops registration or intimation | https://old-lj.maharashtra.gov.in/Site/Upload/Acts/Mah_Act_No_61_of_2017_02-03-26.pdf |
| state.yaml | Jharkhand profession tax screening | https://ctax.jharkhand.gov.in/documents/10231/0/A%2BGiant%2BLeap%2B-%2BRevenue%2BAugmentation/7074ea1d-d15d-4840-8171-3eaefbc2b05f |
| state.yaml | Manipur profession tax screening | https://www.professionaltax.mn.gov.in/Files/FAQ_PTax_08032019.pdf |
| state.yaml | Nagaland profession tax screening | https://nagaland.gov.in/storage/actRules/A9AmtfE27n6JFe0dptN1Uof7p9NCNJLnJY5NArC5.pdf |
| state.yaml | Karnataka profession tax routing | https://ptax.karnataka.gov.in/faq |
| state.yaml | Karnataka profession tax online applications | https://gst.kar.nic.in/latestupdates/PTProceedng10225.pdf |
| state.yaml | Haryana no profession tax | https://skill.haryana.gov.in/content/pdfs/Professional%20Tax-%20Haryana.pdf |
| state.yaml | Odisha profession tax repeal | https://finance.odisha.gov.in/sites/default/files/2026-11/PT%20Repeal%20Act%202026.pdf |
| state.yaml | Andhra Pradesh profession tax evidence routing | https://www.indiacode.nic.in/bitstream/123456789/16343/1/act_no_22_of_1987.pdf |
| state.yaml | Assam profession tax evidence routing | https://www.tax.assam.gov.in/content/assam_professional_tax.html |
| state.yaml | Bihar profession tax evidence routing | https://www.indiacode.nic.in/bitstream/123456789/7872/1/10-11.pdf |
| state.yaml | Gujarat profession tax evidence routing | https://commercialtax.gujarat.gov.in/vatwebsite/download/schedule/Rate_of_Profession_Tax.pdf |
| state.yaml | Madhya Pradesh profession tax evidence routing | https://mptax.mp.gov.in/mpvatweb/download/act/pdf/PTACTRules.pdf |
| state.yaml | Meghalaya profession tax evidence routing | https://megtaxation.nic.in/acts_1.html |
| state.yaml | Sikkim profession tax evidence routing | https://www.sikkimtax.gov.in/category/acts-rules/acts/the-sikkim-tax-on-professions-trades-callings-and-employments-act-2006/ |
| state.yaml | Tripura profession tax evidence routing | https://taxes.tripura.gov.in/sites/default/files/2024-04/PTAX_NOTF_1.pdf |
| state.yaml | West Bengal profession tax evidence routing | https://comtax.wb.gov.in/?cat=Y |
| state.yaml | Punjab profession tax evidence routing | https://psdt.punjab.gov.in/ |
| state.yaml | Uttar Pradesh profession tax repeal routing | https://niveshmitra.up.nic.in/eodbp.aspx |
| state.yaml | Delhi profession tax local-body screening | https://cdnbbsr.s3waas.gov.in/s30f46c64b74a6c964c674853a89796c8e/uploads/2025/03/20250313722768798.pdf |
| state.yaml | Rajasthan profession tax notification rescission | https://www.indiacode.nic.in/bitstream/123456789/18855/1/rtptce%2C_2000.pdf |
| state.yaml | Mizoram profession tax evidence routing | https://www.indiacode.nic.in/bitstream/123456789/11813/1/ex-514_1995.pdf |
| state.yaml | Puducherry profession tax local-body screening | https://lad.py.gov.in/sites/default/files/profession-tax-municipalities-act-no.5.pdf |
| state.yaml | Chhattisgarh state profession tax exemption | https://comtax.cg.nic.in/pages/74.pdf |
| state.yaml | Jammu and Kashmir profession tax applicability | https://singlewindow.jk.gov.in/assets/pdfs/State_Taxes.pdf |
