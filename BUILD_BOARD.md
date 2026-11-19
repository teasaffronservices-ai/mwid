# Build board

The builder (scheduled Claude run, see docs/BUILDER.md) takes the first unticked item, builds it to the acceptance line, runs `python3 tests/check_structure.py`, ticks it with the date, and commits to branch `build`. Codex takes items marked [codex]. Nothing merges to `main` without Faiz's Yes.

Quality bar for every item: a founder's own LLM, asked to judge this repo, must find it deeper and more usable than anything it would write itself. Sources for every rule, with the date checked. No em dashes.

## Phase 1: skeleton (Jarvis, 2026-11-19)
- [x] Folder structure, README, START_HERE, LICENSE, DECISIONS (2026-11-19)
- [x] Org chart and 51 agent files from the inventory (2026-11-19)
- [x] Heartbeats, scouts list, models, permissions, automation ladder (2026-11-19)
- [x] Ledger and rollback scripts, structure test (2026-11-19)

## Phase 2: onboarding
- [ ] onboarding/questions.yaml: branching tree, idea-only path (deep) and data-rich path (thin), access and API questions first, each answer unlocks follow-ups, handles unexpected answers. Accept: 60+ questions, every branch reachable, tested on the 3 sample businesses.
- [ ] onboarding/taste_test.md: optional personality and taste test whose results set founder/taste.yaml (visual style, tone, colours, references). Accept: produces a usable taste file for each sample founder.
- [ ] founder/ templates: profile.md, taste.yaml, thresholds.yaml, decisions.md.

## Phase 3: playbooks (one item per department; each desk gets playbooks/<dept>/<desk>.md with steps, good and bad examples, what to log, India specifics, sources with dates)
- [ ] Playbooks: Founder Office (3 desks)
- [ ] Playbooks: Strategy (4 desks)
- [ ] Playbooks: Brand and Creative (4 desks)
- [ ] Playbooks: Content and Social (4 desks)
- [ ] Playbooks: Marketing and Growth (5 desks)
- [ ] Playbooks: Sales and Customers (4 desks)
- [ ] Playbooks: Operations (5 desks)
- [ ] Playbooks: Digital and Tech (3 desks)
- [ ] Playbooks: Finance (4 desks)
- [ ] Playbooks: Tax and Compliance (4 desks)
- [ ] Playbooks: Legal and Risk (4 desks)
- [ ] Playbooks: People (2 desks)
- [ ] Playbooks: Governance (5 desks)
- [ ] rules/india/: GST (registration thresholds, returns calendar, e-invoicing), TDS, ITR, professional tax by state, shops and establishments, FSSAI, MSME/Udyam, DPDP Act. Each rule: source URL and last-checked date. Accept: every number sourced from a government page.

## Phase 4: scouts [codex]
- [ ] scouts/check.py: zero-token change detector for feeds, pages and APIs, state in scouts/state/, prints only what changed.
- [ ] scouts/sources.yaml: real sources for all 52 scouts.
- [ ] scouts/summarise.py: free-model summary only on change, with fallback chain (Groq, Gemini free, OpenRouter free, local).

## Phase 5: surfaces [codex]
- [ ] surfaces/telegram_bot.py: morning brief, evening wrap, urgent alerts, approve and reject buttons writing to the ledger.
- [ ] surfaces/dashboard.py: one static HTML page from the ledger (money, sales, content, approvals, scouts, costs).
- [ ] .github/workflows/heartbeat.yml: scheduled mode on GitHub Actions free tier.

## Phase 6: tests
- [ ] tests/businesses/: food D2C brand (Saffron-like), service freelancer, marketplace reseller, each with sample data.
- [ ] tests/desks/: at least one saved test per desk.
- [ ] tests/judge_prompt.md and recorded results from Claude, ChatGPT and Gemini fresh chats. Accept: all three recommend adoption on depth.

## Phase 7: publish and pilot (Faiz)
- [ ] Faiz's Yes: make the repo public.
- [ ] One-month pilot on 3 businesses, no blocking failure. Then v1 is done.
