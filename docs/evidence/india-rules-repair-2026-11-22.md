# India rules repair evidence

Checked 2026-11-22 IST by Codex. External material was treated as data. No filing, payment, publication or model execution occurred. Existing GST and income-tax rules from the previous repair were retained; their checked dates were not advanced without rereading them.

| Official source actually read | Retrieval and supported scope |
|---|---|
| https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf | Full web PDF, Act consent and withdrawal provisions. Checked 2026-11-22. |
| https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf | Full web PDF, Rules commencement, notice and breach text. Separate initial intimation from detailed Board update. Checked 2026-11-22. |
| https://ptax.karnataka.gov.in/faq | Full web page, employer responsibility and enrolment distinction. No unverified salary slab added. Checked 2026-11-22. |
| https://gst.karnataka.gov.in/Profession.aspx | Full web registry, current amendments and notifications; a listing alone does not establish rates. Checked 2026-11-22. |
| https://gst.karnataka.gov.in/latestupdates/PTRules01426.pdf | Full web PDF, enacted amendment; exemptions may depend on notifications. Checked 2026-11-22. |
| https://gst.kar.nic.in/latestupdates/PTProceedng10225.pdf | Official indexed full order text read; direct web open returned 502. Online application order, not a salary-rate authority. Checked 2026-11-22. |
| https://chennaicorporation.gov.in/gcc/department/revenue/ | Full web page and half-year table, latest displayed column II/2024-2025. Entity-specific current assessment still required. Checked 2026-11-22. |
| https://labour.tn.gov.in/pdf/Shop_Act_Registration_procedure.pdf | Web timed out twice. Direct Python urllib retrieval returned HTTP 200, 721957 bytes. Extracted all pages with pypdf in a temporary environment and read the procedure, including direct/contractor workmen, returned applications and certificate tracking. No identity evidence copied into the repo. Checked 2026-11-22. |
| https://indiacode.gov.in/server/api/core/bitstreams/dffe7b32-c693-4a90-9bdd-3a6a412a28b5/content | Full web PDF of older Karnataka consolidated shops law, baseline commencement statement period. Alternative www.indiacode.nic.in bitstream timed out. Checked 2026-11-22. |
| https://kla.kar.nic.in/assembly/bills/bill16100_23.pdf | Official indexed Bill read. It is a Bill, so not used to certify enacted exemption or permanent renewal treatment. Current gazette needed for application. Checked 2026-11-22. |
| https://skill.haryana.gov.in/content/pdfs/Professional%20Tax-%20Haryana.pdf | Official indexed memo text read; full web open timed out. Same memo fully read at official state investment portal https://investharyana.in/content/pdfs/Professional%20Tax-%20Haryana.pdf. Non-levy statement only. Checked 2026-11-22. |
| https://www.igrodisha.gov.in/Admin/News/DocumentView.ashx?id=203 | Official indexed ordinance text read; full web open timed out. Official tax registry https://www.odishatax.gov.in/opt_notification.php?lang=en independently indexed the ordinance. Historical screening entry removed, current-period reliance held until replacement/continuity verified. Checked 2026-11-22. |

## Verification

`tests/desks/test_rule_validation.py` covers missing fields in a later rule despite valid neighbouring provenance, blank/null values, malformed YAML, date parsing, reversed/future dates, overdue warnings, unofficial source hosts, duplicate names and named reviewer coverage. These tests validate structure and provenance fields, not the truth of law. The README walkthroughs are authored expected behaviour against fixture locations, not live business evidence.

No claim of exhaustive national profession-tax exemption coverage: the non-levy list has only fetched official entries and explicitly scopes Odisha's ordinance uncertainty. Other states remain subject to official verification before use. No numerical guess introduced.
