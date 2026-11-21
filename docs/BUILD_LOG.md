# Build log

- 2026-11-19: phase 1 skeleton generated from the approved plan and inventory (Jarvis).

2026-11-19 | onboarding/questions.yaml | onboarding/questions.yaml, onboarding/README.md, tools/onboarding.py, tests/onboarding/test_tree.py, tests/onboarding/businesses.json | 70 questions; sample business paths and branch reachability tested; no [GUESS]; independent review pending.

2026-11-19 | onboarding/taste_test.md | onboarding/taste_test.md, tests/onboarding/taste/*, BUILD_BOARD.md | Optional preference interview; three synthetic draft taste files and previews replayed; W3C sources fetched; both required checks PASS; synthetic preferences labelled, no [GUESS]; independent review pending.

2026-11-20 | founder/ templates: profile.md, taste.yaml, thresholds.yaml, decisions.md | founder/README.md, founder/templates/README.md, founder/templates/profile.md, founder/templates/taste.yaml, founder/templates/thresholds.yaml, founder/templates/decisions.md, tests/founder/test_templates.py, BUILD_BOARD.md | Blank public contracts, private activation and provenance workflow; official Git source fetched; 4 template and 4 onboarding tests PASS; both required checks PASS; no [GUESS]; independent review pending.

2026-11-19 | Founder Office playbooks | Chief of Staff, Calendar and Inbox, Founder Growth | Covered desk inventory, India scheduling, evidence gaps and approvals; validator, structure and bundle checks passed; independent review pending.

2026-11-19 | Strategy playbooks | Direction, Market and Competitors, Pricing, Funding | Inventory covered, official source gaps recorded; independent review pending.

2026-11-20 | Playbooks: Brand and Creative (4 desks) | playbooks/brand-and-creative/{brand-identity,design,video-and-audio,copy}.md, org/agents/brand-and-creative/*.md, tests/desks/brand-and-creative/*.yaml, BUILD_BOARD.md | All inventory tasks covered; official W3C, ASCI, YouTube and IP India sources fetched; 12 saved synthetic acceptance cases, not live runs; both required checks PASS; no [GUESS]; independent review pending.

2026-11-19 | Content and Social playbooks | Planning, Publishing, Community and Performance | Inventory covered; ASCI source access gap documented; independent review pending.

2026-11-20 | Marketing and Growth playbooks | Paid Ads, Search and Listings, Email and WhatsApp, Partnerships and PR, Analytics | Inventory covered; ASCI and MeitY source gaps recorded; independent review pending.

2026-11-20 | Playbooks: Sales and Customers (4 desks) | playbooks/sales-and-customers/{pipeline,orders,support,retention}.md, org/agents/sales-and-customers/*.md, tests/desks/sales-and-customers/*.yaml, BUILD_BOARD.md | Covered all 18 desk tasks; fetched official Consumer Affairs grievance guidance, WhatsApp policy, Google review policy and Razorpay event guidance; internal policy read locally, proposed public raw URLs returned 404 and are not claimed as fetched sources; 12 saved synthetic document coverage cases PASS, no live model/business run claimed; validator and structure PASS; no operational [GUESS] adopted; independent review pending.

2026-11-20 | Operations playbooks | Sourcing and Suppliers, Inventory and Production, Delivery and Logistics, Service Delivery, Process | Inventory covered; FSSAI and e-way bill verification gaps recorded; independent review pending.

2026-11-20 | Digital and Tech playbooks | Website and Apps, Tools and Data, Security | Inventory covered; CERT-In verification gap recorded; independent review pending.

2026-11-20 | Playbooks: Finance (4 desks) | playbooks/finance/*.md, org/agents/finance/*.md, tests/desks/finance/*.yaml, BUILD_BOARD.md | All 17 Finance tasks covered; RBI NEFT and current commercial-bank KFS direction plus CBIC electronic-record guidance fetched and dated; internal policy read locally, public raw policy URLs returned 404 and are not cited as fetched authority; 12 synthetic document coverage cases PASS, no live model or business simulation claimed; validator and structure PASS; no operational [GUESS] adopted; independent review pending.

2026-11-20 | Tax and Compliance playbooks | GST, Income Tax and TDS, Registrations and Licences, Calendar | Inventory covered; blocked official portals recorded as verification gaps; independent review pending.

2026-11-20 | Legal and Risk playbooks | Contracts, Policies, Intellectual Property, Risk | Inventory covered; official source verification gaps documented; independent review pending.

2026-11-20 | People playbooks | Hiring and Freelancers, Team Running | Inventory covered; PF, ESI and labour source gaps documented; independent review pending.

2026-11-20 | Playbooks: Governance (5 desks) | playbooks/governance/*.md, org/agents/governance/*.md, tests/desks/governance/*.yaml, BUILD_BOARD.md | All inventory tasks covered; 15 synthetic manual document walkthroughs recorded, no live business simulation claimed; local policy read and dated, public raw URLs returned 404; OWASP and Python documentation fetched; existing five-approval threshold retained as [GUESS]; independent review pending.

2026-11-20 | India rules | GST, TDS, ITR, Maharashtra profession tax and shops, FSSAI, Udyam, DPDP | Government sources checked and coverage gaps documented. Independent review pending.

2026-11-20 | Scout change detector | Feed, page and JSON API baselines, change-only stdout and persistent SQLite state; source catalog is a separate board item. MWID plan source checked 2026-11-20: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/PLAN.md

2026-11-20 | scouts/sources.yaml: real sources for all 52 scouts | scouts/sources.yaml, scouts/SOURCES.md, tests/scouts/test_sources.py, BUILD_BOARD.md | Live fetch evidence and blocked outcomes recorded; 21 public sources enabled, 31 manual/internal/blocked entries disabled; 3 registry tests PASS, selected-source baseline smoke PASS, validate and structure PASS; no [GUESS]; independent review pending.

2026-11-20 | Scout summariser | Change-only draft summaries with Groq, Gemini, OpenRouter free and local fallback; empty input, stale evidence and fallback tested with synthetic responses. Live verification pending.

2026-11-20 | Notification adapters | SMTP, ntfy, webhooks, Slack, Discord, WhatsApp, Telegram and SMS; mocked route checks passed; live delivery pending account configuration.

- 2026-11-20, surfaces/dashboard.py: private offline ledger dashboard for money, sales, content, approvals, scouts and costs; files: surfaces/dashboard.py, surfaces/README.md, tests/surfaces/test_dashboard.py, BUILD_BOARD.md; six offline tests PASS, validate PASS, structure PASS, real local ledger render PASS; metrics deliberately unverified where ledger provides no schema; no [GUESS].

2026-11-20 | Scheduled heartbeat workflow | Hourly GitHub Actions workflow with read-only permissions and manual dispatch; runtime and live execution verification pending.

2026-11-20 | Heartbeat runtime | Periodic public scouts and opt-in desk drafts with SQLite cadence state and four provider formats; live credentials and hosted persistence unverified.

2026-11-20 | Department skills blocked, not built | BUILD_BOARD.md, docs/BUILD_LOG.md | Baseline validation PASS; sandbox denied mkdir .agents; no skill files changed; claim released; no [GUESS].

2026-11-20 | Department agent skills | All department skills and desk routes verified against the checkout; Agent Skills specification checked 2026-11-20 at https://agentskills.io/specification.

2026-11-20 | Context budget | START_HERE.md, tools/bundle.py, tools/context_budget.py, tools/context_smoke.py, tools/context_smoke_cpu.py, tests/context/, docs/CONTEXT_BUDGET.md, .github/workflows/ci.yml, BUILD_BOARD.md | Core 6224 tokens, all 51 desks below 8000 (max 2009), five local CPU requests recorded; model rejected (1 pass, 1 partial, 3 fail); 14 tests and both required gates PASS; no [GUESS]; no commit or push.

2026-11-20 | Indian language support | Onboarding preference, glossary and paired drafts for all requested languages; independent fluent review and live rendering unverified.

2026-11-20 | Sample business fixtures | Synthetic food D2C, service freelancer and marketplace reseller records with review cases; identity and arithmetic checked. Desk and simulation runs remain separate board items.
2026-11-20 | Indian languages | onboarding/{questions.yaml,README.md,languages.md,glossary.json}; playbooks/founder-office/chief-of-staff.md; org/agents/founder-office/chief-of-staff.md; playbooks/sales-and-customers/{pipeline,orders,support,retention}.md; tests/languages/{review_cases.json,test_languages.py}; BUILD_BOARD.md | Seven language drafting workflow and glossary; 3 language wiring tests and 4 onboarding tests PASS; validate and structure PASS. Draft translations [INFERRED], fluent review and live-provider evaluation unverified; no [GUESS].

2026-11-20 | Three sample businesses | tests/businesses/{README.md,test_fixtures.py,food-d2c/fixture.json,service-freelancer/fixture.json,marketplace-reseller/fixture.json}, BUILD_BOARD.md | Synthetic profiles, transaction records and seven scenarios per business; fixture integrity unittest and both required gates PASS. No model execution or pilot claimed; independent review pending. Preserved completed Indian languages entry while resolving existing working-file conflict markers; git index left untouched. No [GUESS]; values explicitly synthetic test assumptions. No commit or push.

- 2026-11-20: tests/desks/ saved test per desk; added 34 suites covering all 51 desk paths, tests/desks/README.md and test_saved_cases.py; synthetic cases are authored assumptions, no external legal claims or [GUESS] operational figures; coverage unittest, tools/validate.py and tests/check_structure.py PASS; model execution and independent review pending.

2026-11-20 | Three-business compressed simulation | tools/simulate.py, tests/sim/{README.md,*.json,test_simulation.py,evidence/2026-11-20/}, .github/workflows/ci.yml, tests/judge_prompt.md, BUILD_BOARD.md | 3 x 30 days, 357 events plus 357 checkpoint replay checks; zero detected invariant violations; 7 unittest methods with 11 injected-defect subcases, validate and structure PASS. Scripted reference processor only; model, runtime integration and live-pilot gates unverified; independent review pending. Judge prompt prepared but no provider verdicts, access blocker recorded under Waiting on Faiz. No [GUESS] factual claims; scenario values and tax due days explicitly synthetic assumptions. No commit or push.

2026-11-20 | Judge access recheck, blocked | BUILD_BOARD.md, docs/BUILD_LOG.md | No REOPENED items or active claims. Browser access host unavailable; desktop Claude computer-use access denied. No prompt submitted, provider verdict invented or item marked built. Required validate and structure gates PASS. Remaining unchecked items require judge access, publication approval or Saffron live execution. No [GUESS]. No commit or push.

2026-11-20 | Reopened merged-context evidence repair | tests/context/evidence/{budgets,local-smoke,review}.json, docs/CONTEXT_BUDGET.md, BUILD_BOARD.md, docs/BUILD_LOG.md | Pinned-tokenizer remeasurement and five actual CPU inference requests; review rebound to fresh raw hash. Model remains rejected: one pass, one partial, three failures. No [GUESS]. Independent review pending; no commit or push.

2026-11-20 20:40 IST | Judge access recheck, blocked | BUILD_BOARD.md, docs/BUILD_LOG.md | No REOPENED items or active claims. Browser inventory returned no browsers and host unavailable; desktop Claude selection denied. No judge prompt submitted or verdict recorded. Remaining unchecked items depend on judge access, publication approval or live Saffron execution. Validate and structure PASS. No [GUESS]. No commit or push.

2026-11-20 22:56 IST | Judge access recheck, blocked | BUILD_BOARD.md, docs/BUILD_LOG.md | No REOPENED or available buildable item. Browser host unavailable; Claude computer use denied. No prompt or verdict. Validate and structure PASS. Remaining unchecked items require judge access, publication approval or seven-day live execution. No [GUESS]. No commit or push.

2026-11-21 16:20 IST | Judge access recheck, blocked | BUILD_BOARD.md, docs/BUILD_LOG.md | No REOPENED items or active claims. Browser host unavailable; desktop Claude computer use denied. No prompt submitted or verdict recorded. No buildable item remains in this run; publication approval and seven-day live execution are outstanding. No [GUESS]. No commit or push.

- 2026-11-21 18:33 IST | Codex | No buildable item: judge session access remains blocked; publication and live pilot pending | Files: BUILD_BOARD.md, docs/BUILD_LOG.md | Evidence: browser host unavailable, no browsers; Claude desktop access denied; no verdict recorded | [GUESS]: none.

- 2026-11-21 19:10 IST | Reviewer (Claude) | Reviewed 6 oldest [b] items: 1 accepted (taste_test), 5 reopened (questions.yaml, founder templates, Founder Office, Strategy, Brand and Creative). Small fix: CI now runs 7 unit test folders. | Files: BUILD_BOARD.md, docs/BUILDER.md, .github/workflows/ci.yml, docs/BUILD_LOG.md
- 2026-11-21 STRUCTURE REVIEW: 6 items added

2026-11-21 | Onboarding branching tree | onboarding/questions.yaml, onboarding/README.md, tools/onboarding.py, tests/onboarding/test_tree.py, BUILD_BOARD.md | Added threshold prompts, stage and jurisdiction gates, employee branching and deferred-dependency reporting. Independent review pending.
- 2026-11-21 20:07 IST | Reviewer (Claude) | Reviewed 6 oldest [b] items: 1 accepted (Sales and Customers), 5 reopened (questions.yaml rebuild: tests/founder fails; Content and Social, Marketing and Growth, Operations, Digital and Tech: India rules missing, private raw URLs cited as checked). No structure review: last one 19:10 IST today. | Files: BUILD_BOARD.md, docs/BUILD_LOG.md
- 2026-11-21 20:09 IST | Reviewer (Claude) | Manual test run. Reviewed next 6 [b] items: 2 accepted (Finance, Governance), 4 reopened (Tax and Compliance, Legal and Risk, People, rules/india). No structure review: last one 19:10 IST today. | Files: BUILD_BOARD.md, docs/BUILD_LOG.md
- 2026-11-21 20:11 IST | Reviewer (Claude) | Reviewed 6 oldest [b] items: same 6 items as the 20:09 run; agreed on 4 reopens, overrode its Finance and Governance acceptances (MSMED 45-day rule and books retention missing; Governance India boilerplate and no report templates). Tax calendar has no due dates; rules/india has 12 rules with few stated values. Small fix: removed [GUESS] on the five-approval threshold in governance/learning-and-automation.md (it is a DECISIONS.md decision). tests/founder still fails (tracked under questions.yaml). No structure review: last one 19:10 IST today. | Files: BUILD_BOARD.md, playbooks/governance/learning-and-automation.md, docs/BUILD_LOG.md

2026-11-21 | Onboarding branching tree review repair | onboarding/questions.yaml, founder/templates/{profile.md,thresholds.yaml,README.md}, rules/india/state.yaml, tools/onboarding.py, tests/{founder/test_templates.py,onboarding/test_tree.py}, BUILD_BOARD.md | Added threshold destinations and sourced profession tax screening; unlisted jurisdictions remain unverified. Founder and onboarding suites passed; independent review pending.
2026-11-21 | Onboarding branching tree, reopened repair | BUILD_BOARD.md, founder/templates/profile.md, founder/templates/thresholds.yaml, founder/templates/README.md, onboarding/questions.yaml, onboarding/README.md, rules/india/state.yaml, tools/onboarding.py, tests/founder/test_templates.py, tests/onboarding/test_tree.py, docs/BUILD_LOG.md | Fixed profile and threshold destination coverage; added source-backed professional tax state gate with unresolved verification for uncovered, stale or conflicting rules. State coverage intentionally limited to fetched evidence; no national exemption inferred. Validate, structure, 4 founder tests and 8 onboarding tests PASS. No [GUESS]. Independent review pending.

2026-11-21 | Founder templates reopened repair | BUILD_BOARD.md, founder/templates/README.md, founder/templates/profile.md, founder/templates/field_sources.json, tests/founder/test_templates.py, docs/BUILD_LOG.md | Added exhaustive question-or-derived field sources and duplicate-key regression check; removed duplicate profile keys. Currency null and threshold mappings verified. Six founder tests, validate and structure PASS. Adjacent onboarding suite: two existing professional tax gate errors recorded on board. No [GUESS]. Independent review pending.

- 2026-11-21 | Playbooks: Founder Office (3 desks), reopened repair | Files: playbooks/founder-office/{chief-of-staff,calendar-and-inbox,founder-growth}.md; tests/desks/founder-office/{chief-of-staff.yaml,report_outputs.json}; tests/desks/test_founder_office_reports.py; BUILD_BOARD.md; docs/BUILD_LOG.md | Fixed reporting templates and authored synthetic outputs, corrected internal citations; 4 desk tests, validate and structure PASS; no [GUESS], no live/model execution.

2026-11-21 | Playbooks: Strategy (4 desks), reopened repair | Files: playbooks/strategy/{direction,funding,market-and-competitors,pricing}.md; org/agents/strategy/{direction,funding,market-and-competitors,pricing}.md; tests/desks/strategy/{pricing.yaml,repair_walkthroughs.json}; BUILD_BOARD.md; docs/BUILD_LOG.md | Dated official pricing and funding sources, HCES fallback, synthetic three-business walkthroughs. No [GUESS]; synthetic values labelled. Required gates and 4 desk contract tests PASS; independent review pending.

2026-11-21 | Brand and Creative playbooks review repair | playbooks/brand-and-creative/{copy,design,video-and-audio}.md, tests/desks/brand-and-creative/copy.yaml, BUILD_BOARD.md | Added sourced claims, packaging and sponsor disclosure checks and synthetic kadha case; independent review pending.

- 2026-11-21 | Playbooks: Content and Social (4 desks), reviewer repair | Files: playbooks/content-and-social/{planning,publishing,community,performance}.md; tests/desks/content-and-social/{planning,publishing,community}.yaml; tests/desks/content-and-social/repair_walkthroughs.json; BUILD_BOARD.md; docs/BUILD_LOG.md | Fetched ASCI PDF, PIB CCPA clause 13 and original FSSAI gazette; index unreadable and compendium timed out before successful alternative. Literal contracts, synthetic examples and authored fixture walkthroughs, no model/live execution. validate, structure and four desk tests PASS; [GUESS]: none.

- 2026-11-21 | Playbooks: Marketing and Growth (5 desks), reopened repair | Files: playbooks/marketing-and-growth/{analytics,email-and-whatsapp,paid-ads,partnerships-and-pr,search-and-listings}.md; tests/desks/marketing-and-growth/{analytics,email-and-whatsapp,paid-ads,partnerships-and-pr,search-and-listings}.yaml; tests/desks/marketing-and-growth/repair_walkthroughs.json; BUILD_BOARD.md; docs/BUILD_LOG.md | Fetched channel, disclosure and listing sources; MeitY mirror resolved Gazette fetch failures; source-backed handoffs, Diwali preflight and synthetic INR metric example. Both required gates and four desk tests PASS. [GUESS]: none; synthetic examples and authored walkthroughs are not model/live execution. Independent review pending.

- 2026-11-21 | Playbooks: Operations (5 desks), reopened repair | Files: playbooks/operations/{delivery-and-logistics,inventory-and-production,process,service-delivery,sourcing-and-suppliers}.md; rules/india/gst.yaml; tests/desks/operations/{delivery-and-logistics,inventory-and-production,sourcing-and-suppliers}.yaml; tests/desks/operations/repair_walkthroughs.json; BUILD_BOARD.md; docs/BUILD_LOG.md | Fetched official GST FAQ via direct HTTPS after web-reader 403, FSSAI turnover and labelling sources, recall regulation/guidance and FoSCoS order; index unreadable, direct regulation fetched successfully. State-aware dispatch gate, food controls, synthetic reorder and scorecard. Both required gates and four desk tests PASS; [GUESS]: none. Authored walkthroughs only, independent review pending.

- 2026-11-21 | Playbooks: Digital and Tech (3 desks), reopened repair | files: playbooks/digital-and-tech/{security,website-and-apps,tools-and-data}.md; tests/desks/digital-and-tech/{security,website-and-apps,tools-and-data}.yaml; tests/desks/digital-and-tech/repair_walkthroughs.json; BUILD_BOARD.md; docs/BUILD_LOG.md | CERT-In and official alternatives fetched; authored fixture walkthroughs only, no model/live verdict; validate, structure and four desk tests PASS; [GUESS] none.

2026-11-21 | Finance playbooks review repair | playbooks/finance/{cash-and-payments,bookkeeping}.md, tests/desks/finance/cash-and-payments.yaml, BUILD_BOARD.md | Added sourced MSME payment and tax handling, record retention, cash and payable templates, and saved supplier scenario. Independent review pending.
- 2026-11-21 | Playbooks: Finance (4 desks), reopened repair | Files: playbooks/finance/{bookkeeping,cash-and-payments}.md; rules/india/{gst,business}.yaml; tests/desks/finance/{bookkeeping,cash-and-payments}.yaml; tests/desks/finance/{source_checks,repair_walkthroughs}.json; BUILD_BOARD.md; docs/BUILD_LOG.md | MSME statutory payment and deduction gates, record retention, literal cash/payables templates and synthetic examples. Full official Act copies and indexed government extracts distinguished from failed direct fetches. Both required gates, four desk tests and all 18 saved Finance case coverage checks PASS. [GUESS]: none; authored walkthroughs only, independent review pending.

- 2026-11-21 | Playbooks: Tax and Compliance (4 desks), reopened repair | Files: playbooks/tax-and-compliance/{calendar,gst,income-tax-and-tds,registrations-and-licences}.md; rules/india/{gst,income-tax}.yaml; rules/india/README.md; docs/evidence/tax-repair-2026-11-21.json; tests/desks/tax-and-compliance/{gst.yaml,repair_walkthroughs.json}; tests/desks/test_tax_compliance_contracts.py; BUILD_BOARD.md; docs/BUILD_LOG.md | Named rule calendars, supplier TDS, GST registration/composition/dispatch and late-return recovery; official fetch evidence distinguishes full and indexed retrieval; synthetic fixture walkthroughs, no model/live run. validate and structure PASS; seven desk tests PASS. [GUESS]: none; hypothetical scheme and taxpayer overlays explicitly labelled.
