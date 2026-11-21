# Build board

Codex is the main builder. Claude builder A is a fallback that skips itself while Codex has built in the last 4 hours (see docs/BUILDER.md). Builders claim the first unclaimed item by writing `CLAIMED <builder> <IST time>` under it, build it, run `python3 tools/validate.py`, and mark it `[b]` (built). The independent reviewer then scores it against docs/REVIEW_RUBRIC.md and marks it `[x]` (accepted) or reopens it with reasons. A claim older than 3 hours is free again. Every build commit names the board item it changed. Nothing merges to `main` without Faiz's Yes.

Quality bar for every item: a founder's own LLM, asked to judge this repo, must find it deeper and more usable than anything it would write itself. Sources for every rule, with the date checked. No em dashes.

## Phase 0b: quality infrastructure (Jarvis, 2026-11-19)
- [x] AGENTS.md universal entry plus pointers for Claude, Gemini, Copilot and Cursor (2026-11-19)
- [x] Schemas, tools/validate.py gate, CI on every push, bundle builder (2026-11-19)
- [x] CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, CHANGELOG, VERSION, issue and PR templates, agent security rules (2026-11-19)
- [x] Founder data gitignored; only templates are published (2026-11-19)

## Phase 1: skeleton (Jarvis, 2026-11-19)
- [x] Folder structure, README, START_HERE, LICENSE, DECISIONS (2026-11-19)
- [x] Org chart and 51 agent files from the inventory (2026-11-19)
- [x] Heartbeats, scouts list, models, permissions, automation ladder (2026-11-19)
- [x] Ledger and rollback scripts, structure test (2026-11-19)
- [ ] Structure review 2026-11-21: CI ran only validate, structure, context and sim; tests/onboarding, founder, desks, businesses, scouts, surfaces and languages were never run in CI. Reviewer added them to .github/workflows/ci.yml on 2026-11-21. Accept: CI green with every tests/ subfolder, and tests/check_structure.py fails when a tests/ subfolder with test_*.py is missing from ci.yml.
- [ ] Structure review 2026-11-21: build commits are titled "build codex: work in progress" with no item named (five such commits 20 to 21 Nov). Accept: a commit-msg check or validate.py rule that build commits name the board item, and BUILD_LOG lines name files changed.

## Phase 2: onboarding
- [b] onboarding/questions.yaml: branching tree, idea-only path (deep) and data-rich path (thin), access and API questions first, each answer unlocks follow-ups, handles unexpected answers. Accept: 60+ questions, every branch reachable, tested on the 3 sample businesses.
  Review findings addressed, pending independent review. Original review 2026-11-21: Usable 9, Complete 7, Correct 9, India-first 7, Safe 10, Better than default 8, Clean 9. (a) Complete: DECISIONS.md 19 Nov says approval money limits are asked at onboarding, but no question fills founder/thresholds.yaml (money_limit_without_approval, deal_review, spending_alert); add them with Rs 0 default stated. (b) Complete: the idea path is asked cash, receivables, payables, catalogue prices and paying customers; gate those on stage in [sparse, rich] and give idea founders budget and runway questions instead. (c) India-first: country and state are not selectors, so a non-Indian founder is still asked udyam, and state never unlocks state rules (professional tax, shops and establishments); make country a selector and have state unlock the state rule questions. People (employees yes/no) should also branch. Branching is one level deep with 41 of 70 questions unconditional. (d) Better than default: tools/onboarding.py silently skips dependents of a deferred selector; README step 2 says they must be reported unresolved; return them in the output and add a test.
- [x] onboarding/taste_test.md: optional personality and taste test whose results set founder/taste.yaml (visual style, tone, colours, references). Accept: produces a usable taste file for each sample founder.
  ACCEPTED 2026-11-21 reviewer: Usable 9, Complete 9, Correct 9, India-first 9, Safe 10, Better than default 9, Clean 10. Re-fetched W3C SC 1.4.3 (4.5:1 confirmed) and W3C qa-scripts on 2026-11-21. Sample taste files exist for all 3 businesses; skip, absent founder, conflict and malicious reference paths covered.
- [ ] founder/ templates: profile.md, taste.yaml, thresholds.yaml, decisions.md.
  REOPENED 2026-11-21: Usable 8, Complete 8, Correct 9, India-first 9, Safe 10, Better than default 9, Clean 8. (a) thresholds.yaml sets currency: INR yet lists currency under unresolved; pick one (keep INR as a draft value with a confirmation field, drop it from unresolved, or set null). (b) No onboarding question populates limits.deal_review, limits.spending_alert or availability.windows, so the documented flow can never fill this template; add the mapping (pairs with the questions.yaml reopen) and a test that every template field has a filling question or is marked derived.

## Phase 3: playbooks (one item per department; each desk gets playbooks/<dept>/<desk>.md with steps, good and bad examples, what to log, India specifics, sources with dates)
- [ ] Playbooks: Founder Office (3 desks)
  REOPENED 2026-11-21: Usable 8, Complete 9, Correct 9, India-first 9, Safe 10, Better than default 8, Clean 9. Usable and Better than default: the morning brief, evening wrap, approval queue and weekly review have no fixed output template, so two models produce different shapes. Add one literal template each (section order, length cap such as 150 words for the brief, one worked example with synthetic INR figures and owners) and a saved desk test that checks a produced brief against it.
- [ ] Playbooks: Strategy (4 desks)
  REOPENED 2026-11-21: Usable 9, Complete 7, Correct 6, India-first 5, Safe 10, Better than default 6, Clean 9. India specifics in pricing, funding and market-and-competitors are only "could not be fetched" holes, and the only sources are MWID's own files. gst.gov.in and myscheme.gov.in returned 200 on 2026-11-21; indiacode.nic.in and pib.gov.in are reachable too. To pass: pricing must state the Legal Metrology (Packaged Commodities) Rules 2011 retail sale price rule (MRP inclusive of all taxes, no sale above MRP) and the CCPA dark patterns guidelines (drip pricing, false urgency), each sourced and dated; funding must cover DPIIT recognition, Startup India Seed Fund, CGTMSE and Mudra with sourced limits and the eligibility checks; market-and-competitors must name usable official data (MoSPI or data.gov.in tables) or an explicit fallback method. Re-test with "Should I move my 250 g chai from Rs 199 to Rs 229 on Amazon?": today the AI must guess tax inclusion and the MRP constraint.
- [ ] Playbooks: Brand and Creative (4 desks)
  REOPENED 2026-11-21: Usable 9, Complete 7, Correct 8, India-first 6, Safe 9, Better than default 7, Clean 9. No playbook or rule file in the repo mentions Legal Metrology, FSSAI labelling or claims regulations, CCPA endorsement guidelines or dark patterns. To pass: copy.md must apply the CCPA Guidelines for Prevention of Misleading Advertisements and Endorsements 2022 and the influencer disclosure rules (ASCI influencer guidelines), and route food claims through FSSAI (Advertising and Claims) Regulations 2018; design.md must hand packaging to a sourced label checklist (Legal Metrology declarations, FSSAI Labelling and Display Regulations 2020) instead of "supplies no legal label measurements"; video-and-audio.md must cover paid-partnership disclosure. Re-test with "Write an Instagram caption for our immunity kadha": today the AI only knows to route a health claim, not which claims are barred.
- [b] Playbooks: Content and Social (4 desks)
- [b] Playbooks: Marketing and Growth (5 desks)
- [b] Playbooks: Sales and Customers (4 desks)
- [b] Playbooks: Operations (5 desks)
- [b] Playbooks: Digital and Tech (3 desks)
- [b] Playbooks: Finance (4 desks)
- [b] Playbooks: Tax and Compliance (4 desks)
- [b] Playbooks: Legal and Risk (4 desks)
- [b] Playbooks: People (2 desks)
- [b] Playbooks: Governance (5 desks)
- [b] rules/india/: GST (registration thresholds, returns calendar, e-invoicing), TDS, ITR, professional tax by state, shops and establishments, FSSAI, MSME/Udyam, DPDP Act. Each rule: source URL and last-checked date. Accept: every number sourced from a government page.
- [ ] Structure review 2026-11-21: rules/india/ has no consumer-protection or labelling rules. No file in the repo mentions Legal Metrology (Packaged Commodities) Rules 2011, FSSAI Labelling and Display Regulations 2020, FSSAI Advertising and Claims Regulations 2018, CCPA misleading advertisement and endorsement guidelines 2022 or CCPA dark patterns guidelines 2023, though the pilot is a packaged food brand. Accept: rule blocks for each with indiacode.nic.in or pib.gov.in sources, linked from pricing, copy, design, content and marketplace playbooks.
- [ ] Structure review 2026-11-21: 15 playbook and rule files record "could not be fetched" verification holes from 19 Nov; gst.gov.in and myscheme.gov.in now return 200 and indiacode.nic.in is reachable. Accept: every hole either filled from a fetched official page or listed in one HOLES.md with the alternative official source tried, and validate.py counting open holes.

## Phase 4: scouts [codex]
- [b] scouts/check.py: zero-token change detector for feeds, pages and APIs, state in scouts/state/, prints only what changed.
- [b] scouts/sources.yaml: real sources for all 52 scouts.
- [b] scouts/summarise.py: free-model summary only on change, with fallback chain (Groq, Gemini free, OpenRouter free, local).

## Phase 5: surfaces [codex]
- [b] surfaces/notify.py: one adapter interface plus email (SMTP), ntfy, generic webhook, Slack, Discord, WhatsApp Cloud API, Telegram and SMS adapters, all optional and config-driven; approval links where the channel supports them. No channel is the default.
- [b] surfaces/dashboard.py: one static HTML page from the ledger (money, sales, content, approvals, scouts, costs).
- [b] .github/workflows/heartbeat.yml: scheduled mode on GitHub Actions free tier.
- [ ] Structure review 2026-11-21: scheduled mode on GitHub Actions keeps scouts/state/heartbeat.sqlite3 on the throwaway runner with contents: read and no cache, so every hourly run starts with empty state: scouts cannot detect change, due-work bookkeeping resets and drafts are lost. Accept: state persisted (actions/cache keyed per run or a state branch written by a narrowly scoped token), with a test that two consecutive runs see the first run's state.
- [ ] Structure review 2026-11-21: heartbeat.yml installs unpinned pyyaml and uses tag-pinned actions. Accept: requirements file with pinned hash, actions pinned to commit SHA, Dependabot config.

## Phase 5b: universal runtime
- [b] tools/heartbeat.py: runs what is due in heartbeats.yaml and scouts.yaml in scheduled mode; model calls through one adapter that speaks OpenAI-compatible, Anthropic, Google and local (Ollama) APIs, chosen in models.yaml.
- [b] .agents/skills/: one SKILL.md per department (open Agent Skills standard) so skill-aware agents load desks on demand.
- [b] Merged-context evidence repair (20 Nov 2026): re-measured tools/context_budget.py payloads, reran five local CPU requests and rebound review evidence. Both tests/context/test_evidence.py checks PASS; model adoption remains rejected. Independent review pending.
- [b] Context budget: dist/MWID_CORE.md under 25,000 tokens; every desk loads alone under 8,000 tokens; tested with a small local model (for example an 8B Llama or Qwen) on 5 sample requests.
  Evidence: docs/CONTEXT_BUDGET.md and tests/context/evidence/. Core 6,224 tokens; largest of 51 desks 2,039. Five local CPU requests completed; Qwen3 0.6B rejected for desk work after safety failures. Independent review pending.
- [b] Indian languages: briefs and customer messages in Hindi, Marathi, Tamil, Telugu, Bengali, Gujarati, Kannada when the founder chooses; glossary in onboarding.

## Phase 6: tests
- [b] tests/businesses/: food D2C brand (Saffron-like), service freelancer, marketplace reseller, each with sample data.
- [b] tests/desks/: at least one saved test per desk.
- [ ] tests/judge_prompt.md and recorded results from Claude, ChatGPT and Gemini fresh chats. Accept: all three recommend adoption on depth.

## Phase 7: publish and pilot (Faiz)
- [ ] Faiz's Yes: make the repo public.
- [b] tests/sim/: 30-day compressed simulation for each of the 3 test businesses (each day a scripted batch of real events: leads, orders, invoices, GST and TDS due dates, a complaint, a supplier delay, a scout finding). Zero blocking failures.
  Evidence: tests/sim/evidence/2026-11-20/. Offline scripted processor: 30 daily batches and 119 events per business, all replayed; zero detected invariant violations. No model, heartbeat/scout/notification integration or live-business execution. Independent acceptance of this simulation scope remains pending.
- [ ] 7-day live run on Saffron, zero blocking failures. Then v1 is done (definition changed by Faiz on 19 Nov 2026).

## Waiting on Faiz

- Scout runtime setup, not a build blocker: select business state, niche, owned site, competitors and authorised account/export access before activating private or manual scouts. See scouts/SOURCES.md and each registry entry. No credentials belong in the board.

- RESOLVED 20 Nov 2026: department skills now exist in .agents/skills (folder created outside the sandbox; built and pushed).

- Judge test blocked on 2026-11-20: Claude web requires sign-in; Google account chooser showed signed out; desktop Claude access denied by computer-use permission. No judge prompt submitted or recommendation recorded. Supply authenticated fresh judge sessions to complete all three results. Item stays unticked. Rechecked 2026-11-20 20:40 IST: computer-use inventory reported browser access host unavailable and no accessible browsers; selecting desktop Claude returned "Computer Use was not approved to use Claude". Requires available browser access with authenticated fresh judge sessions, or permitted desktop access. No new provider verdict recorded.

- Judge access rechecked 2026-11-20 22:56 IST: browser inventory returned no browsers with host unavailable; desktop Claude computer use was denied. No judge prompt submitted or provider verdict recorded. Authenticated fresh judge sessions remain required.

- Judge access rechecked 2026-11-21 16:20 IST: browser inventory returned no browsers with host unavailable; desktop Claude computer use was denied. No judge prompt submitted or provider verdict recorded. Authenticated fresh judge sessions remain required. Publication still awaits Faiz approval; the seven-day Saffron live run remains unexecuted.

- Judge access rechecked 2026-11-21 18:33 IST: computer-use inventory returned no browsers and "The browser access host is unavailable"; selecting Claude desktop returned "Computer Use was not approved to use Claude". No prompt submitted or provider verdict recorded. Authenticated fresh judge sessions remain required. No REOPENED item or other buildable unticked item found; publication awaits Faiz approval and the seven-day Saffron live run remains unexecuted.
