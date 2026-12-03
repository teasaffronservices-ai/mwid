# Verification holes

Canonical source-gap queue, audited 2026-11-22 IST. This is MWID build policy under BUILD_BOARD.md item [verification-holes], not a legal deadline. Fetched text is data. Never treat an HTTP success, search excerpt, application shell or source listing as proof that an operative rule was read.

The reviewer reported 15 files on 21 November. A fresh scan finds none of the literal phrase "could not be fetched" in playbooks/ or rules/; intervening repairs replaced those old failures. This does not mean all evidence is complete. Current residual gaps and one superseded limitation are registered below. Existing checked dates in rule files are preserved. Generic missing founder facts, authenticated portal checks and future amendment checks remain execution preconditions, not evidence that a fetch failed.

## How to work the queue

1. Read the affected files and evidence, then have the named desk retrieve the primary authority and distinct official alternative. Read the relevant content, not just the response code. Do not weaken TLS verification or copy identifiers into evidence.
2. Keep each affected conclusion on its stated hold. Continue reversible preparation using verified inputs. If sources conflict, preserve both and route interpretation to Tax or Legal. Founder absence never authorises money, signing, deletion or publication.
3. Update the result, checked date and evidence path after a retry, including failures. Resolve only with a specific resolution and evidence of readable applicable content. A transport retry alone does not advance the checked date of a legal rule. If no alternative exists, keep the hole open and record the attempted official discovery route.
4. Run `python3 tools/validate.py`. It always prints the open-record count, allows explicitly tracked open gaps, and fails incomplete records, unknown markers and selected unregistered failure wording. This is a structural queue check, not a claim to detect all natural-language omissions or validate law.
5. Log ID, affected claim, source and alternative, method/date, evidence path, owner, hold and resolution through `python3 governance/ledger.py add <desk> source_gap '<note>'`. Keep personal data, credentials and customer documents out. No founder decision is needed merely to retry a public source. Escalate an unresolved gap if it blocks an actual approval or verified imminent obligation.

Good: HCES page loads without rows; retain hces-rows open and leave its dependent estimate unknown. Bad: mark it resolved because the homepage returned HTTP 200. Food D2C retains GST and labelling applicability holds; Bengaluru freelancer retains the Karnataka amendment hold; Chennai reseller uses its own municipal evidence rather than importing Karnataka rules. These are authored routing examples, not model or live-business tests.

## Registry

One JSON block is the machine contract. `files` and `evidence` are existing repository paths. `checked` is the queue audit date; authority-reading dates remain in the cited evidence. `result` distinguishes current attempts from earlier content reads. A resolved record stays as history with its resolution.

```json
[
  {
    "id": "rule-quote-live-fetch",
    "status": "open",
    "files": [
      "tools/rule_figures.py",
      "rules/india/gst.yaml",
      "rules/india/state.yaml"
    ],
    "gap": "Live quote matching needs the original GST late fee notification and Delhi Cantonment report PDFs.",
    "owner": "tax.compliance",
    "checked": "2026-12-03",
    "source": "https://gstcouncil.gov.in/sites/default/files/2024-05/notfctn-19-central-tax-english-2021.pdf",
    "alternative": "https://cdnbbsr.s3waas.gov.in/s30f46c64b74a6c964c674853a89796c8e/uploads/2025/03/20250313722768798.pdf",
    "result": "Both official PDFs returned proxy CONNECT HTTP 403 and no origin HTTP response. The second URL is the separate Delhi source. curl exposes CONNECT status via https://curl.se/docs/manpage.html under --write-out, checked 2026-12-03.",
    "evidence": [
      "BUILD_BOARD.md",
      "tests/structure/test_figure_match.py"
    ],
    "close_when": "Run python tools/rule_figures.py with access to both PDFs and record found for the two cited quotes.",
    "hold": "Keep live extraction verification open. A proxy denial cannot show that the quoted text changed."
  },
  {
    "id": "hces-rows",
    "status": "open",
    "files": [
      "playbooks/strategy/market-and-competitors.md"
    ],
    "gap": "HCES dynamic catalogue exposes no table rows.",
    "owner": "strategy.market-and-competitors",
    "checked": "2026-11-22",
    "source": "https://esankhyiki.mospi.gov.in/catalogue-main/catalogue?page=0&product=HCES",
    "alternative": "https://www.mospi.gov.in/household-consumption-expenditure-survey-2023-24",
    "result": "Web alternative inaccessible; no table extracted. HTTP status alone cannot close this gap.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json"
    ],
    "close_when": "Read the official table download and record table, period, units, state and exact row.",
    "hold": "Keep source-dependent market size unknown; use the documented bottom-up fallback."
  },
  {
    "id": "karnataka-amendments",
    "status": "open",
    "files": [
      "rules/india/README.md",
      "rules/india/state.yaml"
    ],
    "gap": "Older consolidated shops law and a Bill do not establish enacted current renewal and exemption provisions.",
    "owner": "tax-and-compliance.registrations-and-licences",
    "checked": "2026-11-22",
    "source": "https://kla.kar.nic.in/assembly/bills/bill16100_23.pdf",
    "alternative": "https://labour.karnataka.gov.in/",
    "result": "Web alternative returned 502; no enacted amendment verified.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json",
      "docs/evidence/india-rules-repair-2026-11-22.md"
    ],
    "close_when": "Read enacted gazette, commencement and applicable exemptions for the workplace and period.",
    "hold": "No final renewal or exemption advice from the older text or Bill."
  },
  {
    "id": "odisha-continuity",
    "status": "resolved",
    "files": [
      "rules/india/README.md",
      "rules/india/state.yaml"
    ],
    "gap": "Repeal ordinance continuity or replacement Act remains unverified for later periods.",
    "owner": "tax-and-compliance.registrations-and-licences",
    "checked": "2026-11-22",
    "source": "https://www.igrodisha.gov.in/Admin/News/DocumentView.ashx?id=203",
    "alternative": "https://www.odishatax.gov.in/opt_notification.php?lang=en",
    "result": "Web alternative read; notification heading has no readable rows. No continuity evidence obtained.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json",
      "docs/evidence/india-rules-repair-2026-11-22.md",
      "docs/evidence/onboarding-state-gate-2026-11-22.md"
    ],
    "close_when": "Read enacted replacement or authoritative continuity evidence for the relevant period.",
    "hold": "No current-period non-levy conclusion from the ordinance alone.",
    "resolution": "Finance Department replacement Act downloaded and read on 2026-11-22: gazette 2026-10-23 notification 14298, sections 1(2) and 2. Registry now uses the Act and retains historical savings."
  },
  {
    "id": "gst-coverage",
    "status": "open",
    "files": [
      "rules/india/README.md",
      "rules/india/gst.yaml"
    ],
    "gap": "Annual regular return applicability, complete goods exemption jurisdiction/product matrix and full e-invoice exclusions lack a complete current-source sweep.",
    "owner": "tax-and-compliance.gst",
    "checked": "2026-11-22",
    "source": "https://cbic-gst.gov.in/pdf/10112020_CGST-Rules-2017_Part-A_Rules.pdf",
    "alternative": "https://www.gst.gov.in/",
    "result": "Direct retrieval retried; saved byte/hash results show transport only. Portal home is not a notification or entity-specific determination.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json",
      "docs/evidence/tax-repair-2026-11-21.json"
    ],
    "close_when": "Read applicable notifications and current amendments; map exclusions and return duties to entity and period.",
    "hold": "Existing named baseline rules remain conditional; hold unsupported applicability conclusions."
  },
  {
    "id": "tds-transition",
    "status": "open",
    "files": [
      "playbooks/tax-and-compliance/income-tax-and-tds.md",
      "playbooks/tax-and-compliance/calendar.md"
    ],
    "gap": "Full transition FAQ was not retrieved in prior repair; current forms and period-specific extensions need confirmation.",
    "owner": "tax-and-compliance.income-tax-and-tds",
    "checked": "2026-11-22",
    "source": "https://www.incometaxindia.gov.in/documents/20117/43120/Updated-FQAs-on-Interplay%26Transitions.pdf/dda21cfd-28be-d931-ad5c-6459ecbd2ea7?download=true&t=1775128133037&version=2.0",
    "alternative": "https://traces61contents.tdscpc.gov.in/en/faq-general-tds.html",
    "result": "Official alternative retried; prior full FAQ supports ordinary statement dates, not all new-period forms. No new legal conclusion.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json",
      "docs/evidence/tax-repair-2026-11-21.json"
    ],
    "close_when": "Read full transition authority and reconcile form/period with authorised accountant portal evidence.",
    "hold": "No final new-period form selection or extension claim from an indexed excerpt."
  },
  {
    "id": "labour-full-rules",
    "status": "open",
    "files": [
      "playbooks/people/team-running.md"
    ],
    "gap": "Full central Social Security Rules gazette retrieval failed previously; indexed material is not a full PDF review.",
    "owner": "people.team-running",
    "checked": "2026-11-22",
    "source": "https://egazette.gov.in/WriteReadData/2026/272366.pdf",
    "alternative": "https://www.meglc.gov.in/labour_codes.html",
    "result": "Both endpoints retried with certificate verification enabled; see fetch evidence. Alternative listing corroborates a reference, not the full operative text.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json",
      "tests/desks/people/source_checks.json"
    ],
    "close_when": "Read full operative rules and relevant current amendments before a section-specific settlement or contribution determination.",
    "hold": "Retain conditional payroll branches and human compliance review."
  },
  {
    "id": "scheme-live-window",
    "status": "open",
    "files": [
      "playbooks/strategy/funding.md"
    ],
    "gap": "Scheme PDFs support screening criteria but do not verify current intake, allocation or lender terms.",
    "owner": "strategy.funding",
    "checked": "2026-11-22",
    "source": "https://seedfund.startupindia.gov.in/",
    "alternative": "https://www.myscheme.gov.in/",
    "result": "Official portals retried; application shells or homepages do not prove an open funded window. No application submitted.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json"
    ],
    "close_when": "Read scheme-specific current intake/allocation evidence and obtain applicable lender or incubator terms.",
    "hold": "Do not forecast grant cash or promise eligibility, sanction or an application deadline."
  },
  {
    "id": "privacy-act-retrieval",
    "status": "resolved",
    "files": [
      "playbooks/legal-and-risk/policies.md",
      "rules/india/privacy.yaml"
    ],
    "gap": "The legal playbook retained an older Act full-fetch limitation.",
    "owner": "legal-and-risk.policies",
    "checked": "2026-11-22",
    "source": "https://egazette.gov.in/WriteReadData/2025/267647.pdf",
    "alternative": "https://www.meity.gov.in/static/uploads/2024/06/2bf1f0e9f04e6fb4f8fef35e82c42aa5.pdf",
    "result": "Earlier 22 November repair records full official Act and Rules reading. Current transport retry retained separately.",
    "evidence": [
      "docs/evidence/verification-holes-fetch-2026-11-22.json",
      "docs/evidence/india-rules-repair-2026-11-22.md"
    ],
    "close_when": "Full official Act and relevant Rules read and registry updated.",
    "hold": "Always match commencement and actual processing; no universal current duty claim.",
    "resolution": "rules/india/privacy.yaml and docs/evidence/india-rules-repair-2026-11-22.md record full official reads for consent, notice and breach. Earlier failed fetch remains historical evidence."
  },
  {
    "id": "contract-stamping",
    "status": "open",
    "files": [
      "playbooks/legal-and-risk/contracts.md"
    ],
    "gap": "Full Stamp Act retrieval was not successful; state/instrument application is unresolved.",
    "owner": "legal-and-risk.contracts",
    "checked": "2026-11-22",
    "source": "https://upload.indiacode.nic.in/showfile?actid=AC_CEN_2_2_00036_189902_1523339055436&filename=a1899-2_.pdf&type=actfile",
    "alternative": "https://dor.gov.in/stamp-duty",
    "result": "Alternative official landing page read on 22 November; links to introduction, not a full applicable state statute.",
    "evidence": [
      "docs/evidence/verification-holes-web-2026-11-22.md",
      "tests/desks/legal-and-risk/source_checks.json"
    ],
    "close_when": "Read operative state statute and instrument-specific timing, duty and remediation provisions.",
    "hold": "No signature clearance or universal duty amount from an indexed section."
  },
  {
    "id": "contract-esign",
    "status": "open",
    "files": [
      "playbooks/legal-and-risk/contracts.md"
    ],
    "gap": "Full IT Act and schedule-amendment PDFs failed in earlier repair; index is not instrument clearance.",
    "owner": "legal-and-risk.contracts",
    "checked": "2026-11-22",
    "source": "https://upload.indiacode.nic.in/showfile?actid=AC_CEN_45_76_00001_200021_1517807324077&filename=a2000-21.pdf&type=actfile",
    "alternative": "https://www.cca.gov.in/eSign_gazette_notification.html",
    "result": "CCA official index reread on 22 November, distinguishes First and Second Schedule amendments; full instrument eligibility remains unverified.",
    "evidence": [
      "docs/evidence/verification-holes-web-2026-11-22.md",
      "tests/desks/legal-and-risk/source_checks.json"
    ],
    "close_when": "Read applicable Act and amendments and verify proposed instrument with counsel.",
    "hold": "Keep electronic execution eligibility and signing pending."
  },
  {
    "id": "consumer-amendment-full",
    "status": "open",
    "files": [
      "playbooks/legal-and-risk/policies.md",
      "playbooks/digital-and-tech/website-and-apps.md"
    ],
    "gap": "Full future e-commerce amendment Gazette was not read in prior repair.",
    "owner": "legal-and-risk.policies",
    "checked": "2026-11-22",
    "source": "https://egazette.gov.in/WriteReadData/2026/276125.pdf",
    "alternative": "https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2308759&lang=1&reg=3",
    "result": "PIB official release reread via web, supports staged preparation; not a full Gazette review.",
    "evidence": [
      "docs/evidence/verification-holes-web-2026-11-22.md",
      "tests/desks/legal-and-risk/source_checks.json"
    ],
    "close_when": "Read full Gazette and map each operative amendment before releasing an amended compliance policy.",
    "hold": "Preserve current duties separately; no complete-amendment compliance claim."
  },
  {
    "id": "privacy-act-commencement",
    "status": "open",
    "files": [
      "playbooks/legal-and-risk/policies.md",
      "playbooks/digital-and-tech/website-and-apps.md",
      "rules/india/privacy.yaml"
    ],
    "gap": "Full Act commencement notification remains unsuccessful in desk evidence, distinct from successful Act substantive-text retrieval.",
    "owner": "legal-and-risk.policies",
    "checked": "2026-11-22",
    "source": "https://egazette.gov.in/WriteReadData/2025/267647.pdf",
    "alternative": "https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf",
    "result": "Full Rules PDF reread through web. Rules commencement is not a substitute for section-by-section Act commencement.",
    "evidence": [
      "docs/evidence/verification-holes-web-2026-11-22.md",
      "tests/desks/legal-and-risk/source_checks.json"
    ],
    "close_when": "Read full Act commencement instrument and any corrigenda; reconcile specific section before reliance.",
    "hold": "No claim that a specific Act duty is operative solely because a Rules mirror loaded."
  },
  {
    "id": "profession-tax-jurisdiction-coverage",
    "status": "open",
    "files": [
      "onboarding/README.md",
      "rules/india/state.yaml"
    ],
    "gap": "Current profession tax coverage remains unresolved for the listed jurisdictions.",
    "profession_tax_jurisdictions": [
      "Arunachal Pradesh",
      "Goa",
      "Himachal Pradesh",
      "Uttarakhand",
      "Andaman and Nicobar Islands",
      "Chandigarh",
      "Dadra and Nagar Haveli and Daman and Diu",
      "Ladakh",
      "Lakshadweep"
    ],
    "owner": "tax-and-compliance.registrations-and-licences",
    "checked": "2026-11-22",
    "source": "https://www.indiacode.nic.in/",
    "alternative": "https://www.mea.gov.in/india-at-glance.htm",
    "result": "India Code returned a migration page. The MEA jurisdiction directory is useful for routing but does not establish tax treatment. Search surfaced an older Uttarakhand finance commission submission, not a current applicability notice. Goa printing press gazette retrieval returned HTTP 403. No present levy or exemption inferred for any listed jurisdiction.",
    "evidence": [
      "onboarding/README.md"
    ],
    "close_when": "Read a current official applicability statement or operative legislation and any commencement, exemption and local notifications for each jurisdiction.",
    "hold": "Route to Tax as unverified. Do not infer a levy or exemption from a missing registry entry."
  },
  {
    "id": "build-branch-protection",
    "scope": "repository-control",
    "status": "open",
    "files": [
      ".github/workflows/ci.yml",
      "docs/BUILDER.md"
    ],
    "gap": "The repository setting that rejects force pushes to build could not be verified.",
    "owner": "repository maintainer",
    "checked": "2026-11-23",
    "source": "https://api.github.com/repos/teasaffronservices-ai/mwid/branches/build/protection",
    "alternative": "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#allow-force-pushes",
    "result": "The branch protection API returned HTTP 403. GitHub documentation describes the setting but does not establish current enforcement for this branch.",
    "evidence": [
      "docs/BUILDER.md",
      "tests/structure/test_ci_coverage.py"
    ],
    "close_when": "A maintainer shows the active build protection rule or ruleset blocks force pushes for every actor with write access, including any bypass actors.",
    "hold": "Preserve the remote history and report both tips on a detected rewrite. CI failure alone does not prevent the ref update."
  },
  {
    "id": "rule-renewal-unverified-2026-11",
    "status": "open",
    "gap": "37 of 77 rules in rules/india have no confirmed_by on 2026-11-27 (after the fifth pass); all 37 sources answered a non-200 result to the cloud runner (no response, 403, 502), so none could be read; the other 40 were read by hand or figure-matched and renewed. docs/RULE_RENEWAL.md lists the same 37 rows.",
    "owner": "Faiz or the Tax and Compliance desk",
    "checked": "2026-11-27",
    "source": "https://www.gstcouncil.gov.in/en/node/4096",
    "alternative": "https://taxinformation.cbic.gov.in/content-page/explore-act/1000291/1000001",
    "result": "tools/rule_figures.py (new, with tests) fetched every source: 23 rules renewed with confirmed_by figure-match or builder-read and a staggered next_check; 4 rules that an earlier run called confirmed (Legal Metrology, GSTR-3B daily late fee, GST interest, AY 2026-27 audit extension) did not reproduce, so their checked and next_check were restored and the confirmed line removed. The remaining 37 keep next_check 2026-12-01 and follow docs/RULE_RENEWAL.md; the fifth pass read Maharashtra shops, GSTR-1 (new GST portal source), Meghalaya PT (new gazette source) and Delhi PT (OCR), and moved the FSSAI food labelling source to the regulations pdf, which returned 502.",
    "evidence": [
      "rules/india/gst.yaml",
      "tools/recheck_rules.py",
      "tests/structure/test_rule_renewal_spread.py"
    ],
    "close_when": "Each of the 41 rules has its official source opened by a human or an unrestricted runner, the value confirmed or corrected, and checked and next_check updated.",
    "hold": "Onboarding keeps routing those rules as due for review; do not treat them as freshly verified.",
    "files": [
      "rules/india/gst.yaml",
      "rules/india/state.yaml",
      "rules/india/income-tax.yaml",
      "rules/india/business.yaml",
      "rules/india/privacy.yaml",
      "rules/india/consumer-labelling.yaml"
    ]
  },
  {
    "id": "uttar-pradesh-profession-tax-repeal-authority",
    "source": "https://niveshmitra.up.nic.in/eodbp.aspx",
    "alternative": "https://www.indiacode.nic.in/handle/123456789/21601",
    "gap": "Independent authority or a dated original-source digest is missing for Uttar Pradesh profession tax repeal.",
    "result": "The India Code index identifies the repealing Act and links to this record. The record could not be opened through web retrieval and direct retrieval returned proxy CONNECT HTTP 403. The index identifies the instrument but does not verify its operative text. Index checked 2026-12-03 (https://www.indiacode.nic.in/handle/123456789/2180/simple-search?etal=0&order=desc&query=&rpp=10&sort_by=score&start=4580). A PRS-hosted copy checked 2026-12-03 shows section 2 of UP Act 36 of 1970 on PDF page 12. It limits the repeal to tax liability for income accruing after 1971-03-31. Use it to locate the Uttar Pradesh Gazette Extraordinary dated 1970-12-30. The PRS copy is a discovery lead. Both India Code and the PRS PDF returned proxy CONNECT HTTP 403 to the shell, and no full official document was hashed. PRS copy (https://prsindia.org/files/bills_acts/acts_states/uttar-pradesh/1965/1965UP21.pdf#page=12).",
    "status": "open",
    "files": [
      "rules/india/state.yaml"
    ],
    "evidence": [
      "BUILD_BOARD.md",
      "docs/RULE_RENEWAL.md"
    ],
    "owner": "tax-and-compliance.registrations-and-licences",
    "checked": "2026-12-03",
    "close_when": "Read a distinct official authority that supports this specific gate, or save dated evidence with a SHA-256 of the full retrieved official document.",
    "hold": "Keep the rule in Tax verification and verify the workplace jurisdiction before making a payroll decision.",
    "profession_tax_jurisdictions": ["Uttar Pradesh"]
  },
  {
    "id": "jammu-kashmir-profession-tax-nonlevy-authority",
    "source": "https://singlewindow.jk.gov.in/assets/pdfs/State_Taxes.pdf",
    "alternative": "https://enyayasarathi.jk.gov.in/jklawData/StaActs/Professions%2C%20Trades%2C%20Callings%20and%20Employment%20Tax%20Act%2C%202005.pdf#page=6",
    "gap": "The Jammu and Kashmir State Taxes inventory marks profession tax inapplicable, while the official Act as adapted for the Union Territory contains a levy provision.",
    "result": "Read the official statute page showing the levy provision and the adapted territorial scope on 2026-12-03. These do not reconcile with the inventory. The current operative exemption, repeal or other explanation remains unverified.",
    "status": "open",
    "files": [
      "rules/india/state.yaml"
    ],
    "evidence": [
      "BUILD_BOARD.md",
      "docs/RULE_RENEWAL.md"
    ],
    "owner": "tax-and-compliance.registrations-and-licences",
    "checked": "2026-12-03",
    "close_when": "Identify and read the operative instrument that reconciles the levy provision with the State Taxes Department inventory for the current workplace and period.",
    "hold": "Route to Tax for verification. Avoid deduction or a non-levy determination until the conflict is resolved.",
    "profession_tax_jurisdictions": [
      "Jammu and Kashmir"
    ]
  }
]
```
