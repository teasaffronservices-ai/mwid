# MWID v2: The Plan

**My Work Is Done: a free, open-source AI organisation that runs a solo founder's whole business.**
Plan owner: Faiz. Prepared 16 Nov 2026 by Claude for Faiz and Codex. Status: **APPROVED by Faiz on 19 Nov 2026** ("proceed to complete mwid"). Open holes in section 15 settled the same day, see DECISIONS.md.

Tags used: [SOLID] = source visible, [INFERRED] = reasoned from sources, [GUESS] = estimate to test.

---

## 1. Decisions locked by Faiz (16 Nov 2026)

1. **Free.** No plans, no billing, no Rs 249/599. All billing work is dropped.
2. **No app UI.** MWID is a folder of plain files (Markdown, YAML, small scripts) that any LLM can run: a Claude or ChatGPT Project, Claude Code, Codex, or a local model.
3. **Standalone.** Each founder's copy runs alone. No shared network, no other founders' data.
4. **An organisation, not a tool.** Departments, desks, agents with job descriptions, a hierarchy, councils, scouts, a ledger and rollback. Only big decisions reach the founder.
5. **Covers everything**, from creative to sales to law. Anything new the founder asks for gets built through a fixed procedure (section 7).
6. **Learns.** Patterns become automations only after the founder approves them.
7. **Cheapest route to the best quality.** Scripts first, free models second, strong models only where they are needed.
8. **The bar:** when a founder pastes the repo link into their own LLM and asks "should I use this?", the LLM should say it is far deeper than anything they have and recommend adopting it.
9. **Split build:** Claude owns the plan and structure, Codex writes code. Version 1 is done when **3 businesses run a full month on it with no blocking failure.**

## 2. What we copy from Paperclip, and what we add

Paperclip (paperclipai/paperclip, MIT licence [SOLID]) is the most-used open-source "company of AI agents". Its README lists: org chart with titles, reporting lines, job descriptions and budgets; heartbeats (agents wake for work or on a schedule); governance and approval gates; per-agent budgets with warnings and hard stops; tickets with atomic checkout so work never runs twice; shared skills with saved-input tests and version restore; an audit log of every change; and export/import of the whole organisation with secrets removed [SOLID].

**What Paperclip does not have:** its README lists Memory/Knowledge as still in progress and "Automatic Organizational Learning" and "Self-Organization" as only planned [SOLID]. It also needs a Node.js server and a dashboard.

**So MWID v2 = Paperclip's organisation design, rewritten as plain files that any LLM can run, plus the three things it lacks:**
1. A founder memory that grows (onboarding questionnaire, taste test, decision history).
2. Organisational learning: pattern spotted, automation proposed, founder approves, rule promoted.
3. Real business content: Indian compliance, sales, marketing, creative and operations playbooks for every desk.

We copy the design, not the code. Credit Paperclip in the README (MIT allows reuse with the licence notice).

## 3. The organisation

```
FOUNDER (the board: sets direction, approves big decisions, signs, pays)
  |
CHIEF OF STAFF agent (routes every request, morning brief, approval queue)
  |
  +-- Strategy and Research      +-- Operations
  +-- Brand and Creative         +-- Digital and Tech
  +-- Content and Social         +-- Finance
  +-- Marketing and Growth       +-- Tax and Compliance
  +-- Sales and Customers        +-- Legal and Risk
  +-- People                     +-- Founder Office
  |
GOVERNANCE (sits beside, not under: ledger, rollback, permissions, cost, quality, learning council)
```

**13 departments, 51 desks, 204 recurring tasks, 52 scouts.** Full list in `TASK_INVENTORY.md` (generated from `task_inventory.json` and `scouts.json`, counts checked by script).

| Department | Tasks |
|---|---|
| Founder Office | 16 |
| Strategy and Research | 17 |
| Brand and Creative | 16 |
| Content and Social | 13 |
| Marketing and Growth | 18 |
| Sales and Customers | 18 |
| Operations | 20 |
| Digital and Tech | 12 |
| Finance | 17 |
| Tax and Compliance | 18 |
| Legal and Risk | 13 |
| People | 9 |
| Governance | 17 |
| **Total** | **204** |

How they run: 110 auto (after the founder approves the pattern), 91 prepared for a founder yes/no, 3 only the founder can do (make payments, sign, set yearly goals). By cadence: 9 hourly, 25 daily, 35 weekly, 39 monthly, 12 quarterly, 2 half-yearly, 8 yearly, 5 one-time setup, 69 on demand.

**Answer to "more or less than 100?":** more. 204 tasks plus 52 scout topics = 256 recurring jobs at the starting level [INFERRED from the inventory]. Each desk adds more as the business grows, through section 7.

Why this size is right: surveys show owners lose about a third of their week to admin (36% of a 45.5-hour week in a 2023 Censuswide survey for Time etc) [SOLID], and creative and marketing work is the "hat" most owners want off their plate [SOLID]. So creative, content, marketing and sales get as many desks as finance and compliance.

### Each agent is one file

`org/agents/<department>/<desk>.md`:

```yaml
---
id: sales.pipeline
title: Pipeline Manager
reports_to: sales.head
model_tier: cheap            # cheap | mid | strong (mapped in models.yaml)
heartbeat: [hourly: capture_leads, daily: score_and_follow_up]
may_read: [crm/, inbox/leads/, founder/profile.md]
may_write: [crm/, drafts/sales/]
may_never: [send_money, sign, delete, post_publicly_without_approval]
budget_tokens_per_day: 20000
escalate_to_founder_when: [deal_value > founder.threshold, angry_customer, legal_word_detected]
tests: tests/sales/pipeline/*.yaml
---
Job description, step-by-step playbook, examples of good and bad output, what to log.
```

## 4. The repository

```
mwid/
  START_HERE.md          # what the founder's LLM reads first: how to boot the company
  README.md              # what MWID is, credits (Paperclip, MIT)
  org/
    chart.yaml           # hierarchy and reporting lines
    agents/              # one file per agent (section 3)
    councils.yaml        # who votes on company-wide rules
  playbooks/             # the how-to for every desk, India-first, sourced and dated
  rules/india/           # GST, TDS, ITR, labour, licences: each rule has source URL + last-checked date
  onboarding/
    questions.yaml       # branching questionnaire (section 5)
    taste_test.md        # personality and taste test
  founder/               # THIS founder's memory: profile, taste, decisions, thresholds
  memory/                # per-desk learnings, kept small by weekly compaction
  heartbeats.yaml        # what wakes when (cron-style)
  scouts/
    scouts.yaml          # what each scout watches, how often, which method
    sources.yaml         # feeds, pages, APIs per scout
    check.py             # zero-token change checker
  governance/
    permissions.yaml     # allowed folders, tools, spend per agent
    automation_ladder.md # how a pattern becomes an automation
    ledger/              # append-only log of every action (one line each)
    snapshots/           # daily restore points
    rollback.py
  models.yaml            # cheap / mid / strong tiers mapped to whatever models the founder has
  surfaces/              # notifications and dashboard (section 9)
  tests/
    businesses/          # 3 sample businesses that every change is tested against
    judge_prompt.md      # the "ask another LLM" test (section 10)
```

## 5. Onboarding: questions that unlock answers

Three entry paths, detected from what the founder gives:

| Founder has | Path | Questionnaire |
|---|---|---|
| Just an idea | **Build** | Full tree. Starts from scratch on the idea, customer, money, founder skills. Offers the taste test. |
| A running business with little data | **Organise** | Medium. Asks only what the files do not show. |
| A running business with lots of data | **Absorb** | Thin. Reads everything first, then asks only about gaps and conflicts. |

Rules:
- **Every answer unlocks several.** Each question in `questions.yaml` lists what its answer fills in and which questions it removes. Example: "Do you sell physical products?" No: removes all inventory, courier and FSSAI questions. Yes, food: adds FSSAI, shelf life, batch records.
- **Ask the highest-value question first.** Value = how many later questions and decisions it settles.
- **Always leave room for surprise.** Every section ends with "anything I didn't ask that matters?", and the answer goes into the profile.
- **Mandatory setup questions** are kept separate: logins, API keys, bank and GST details, approval limits (e.g. "spend up to Rs X without asking me").
- **Taste test (optional, offered on the Build path):** picks between pairs of visuals, writing samples, music and brands, plus a short personality section. The result becomes `founder/taste.md` and the brand book, so websites, reels and designs match the founder's style.
- **Questions keep coming, but slowly:** at most one new question a day in the morning brief, only when the answer would change something.

## 6. How work flows

1. **Heartbeat** wakes an agent (schedule or event).
2. Agent **checks out** the task (only one agent can hold it, so nothing runs twice).
3. Agent reads only its allowed files, does the work with the cheapest model tier that passes its test.
4. **Checker agent** reviews anything that leaves the company (posts, emails, filings, payments prepared).
5. Result is **logged to the ledger** (who, what, when, files changed, cost).
6. If the task is "approve" mode, it joins the **approval queue**. The founder sees all pending yes/no items together, not one by one.

## 7. Anything new: the capability procedure

When the founder asks for something no desk covers (a new venture, an export licence, a podcast, a mobile app):

1. Chief of Staff checks whether any desk covers it. If yes, routes it.
2. If no: Strategy researches how it is done well (scout sources plus the strong model, once).
3. Drafts a new desk or agent file, with a playbook and tests.
4. Runs it on a sample in the test businesses.
5. Founder approves. It is added to the org chart, logged, and reversible.

This procedure, not a fixed list, is what makes MWID cover "everything".

## 8. Learning and automation

**Automation ladder** (one rung at a time, each rung needs the founder's yes):
1. **Manual:** agent prepares, founder approves every time.
2. **Suggested:** after the same approval happens 5 times with no edits [GUESS, tune in testing], the agent proposes "do this alone from now on?".
3. **Automatic with report:** runs alone, listed in the evening wrap.
4. **Silent:** runs alone, only in the weekly review.

Any change in a rule, law, amount or counterparty drops it back to rung 1 (from Faiz's 16 Oct principle).

**Learning council:**
- Each desk keeps its own learnings in `memory/<desk>.md`.
- When a desk finds something that would help other desks (e.g. "customers reply more to Marathi messages"), it proposes it to the council: the department heads affected plus Governance.
- The council decides: **desk-only**, **department-wide**, or **company-wide**. Company-wide rules need the founder's yes.
- Rules that stop working are retired monthly. Everything is logged and can be undone.

**Safety barriers:**
- Each agent has allowed folders, tools and a daily token budget (`permissions.yaml`). Anything outside is blocked and logged.
- No agent can send money, sign, delete, or publish without the founder's approved rule allowing it.
- Secrets and keys never go into logs, memory or exports.
- Daily snapshots, so any day can be restored. `rollback.py` undoes any logged change.

## 9. Scouts: cheap by design

52 scout topics across all departments (full list in `TASK_INVENTORY.md`): 6 hourly, 14 daily, 18 weekly, 8 monthly, 3 quarterly, 2 half-yearly, 1 yearly. They cover news, rule changes, trends, audio, aesthetics, tools, GitHub repos, AI model price cuts, competitors, suppliers, schemes, leads and new opportunities.

**Three layers, so most checks cost nothing:**
1. **Script layer (zero tokens):** `scouts/check.py` fetches feeds, APIs and pages and compares them to the last copy. If nothing changed, nothing else runs.
2. **Free model layer:** only when something changed, a free model (Groq, Gemini free tier, OpenRouter free models, or a local model) writes a 3-line summary and marks whether it is relevant.
3. **Main model layer:** only relevant changes, plus 5 deep reviews (e.g. monthly opportunity review, yearly budget changes), reach the founder's main model.

**Cost arithmetic [GUESS, to measure in the pilot]:**
- Script checks per month: hourly 6 x 24 x 30 = 4,320; daily 14 x 30 = 420; weekly 18 x 52 / 12 = 78; monthly 8; quarterly 3 / 3 = 1; half-yearly and yearly under 1. Total about **4,827 checks, all zero tokens.**
- If 20% of daily and weekly checks find a change: (420 + 78) x 0.2 = about **100 free-model summaries a month**, at about 1,500 tokens each = about 150,000 free tokens.
- Main model: about **2 to 4 deep reviews a month.**

Scouts are configured per founder: each topic can be switched off, sped up or slowed down, and new ones added from the founder's niche.

## 10. Founder screen and notifications

The founder will not always ask, so MWID ships one clean default and lets them choose:

| Surface | Use | Choice |
|---|---|---|
| **Telegram bot** | Morning brief, evening wrap, urgent alerts, **approve/reject buttons** in the message | **Default.** Free, two-way, works on iPhone and Android [INFERRED] |
| **Local dashboard** | One HTML page built from the ledger: money, sales, content, approvals, scout findings, costs. Opens in any browser | **Default.** "Show me everything on screen" |
| ntfy | Push-only alerts | Optional, for founders who already use it |
| Notion | Mirror of the dashboard and approval list | Optional |
| WhatsApp | Alerts through the WhatsApp Business API | Optional. Paid per conversation, needs a business account [INFERRED] |

Rules: one morning message, one evening message, urgent alerts only for money, legal, angry customers and outages. Everything else waits for the digest.

## 11. Models

`models.yaml` has three tiers that every founder maps to whatever they have: **strong** (e.g. Fable or Opus), **mid** (e.g. Sonnet or GPT-5.4 mini), **cheap** (e.g. Haiku or free models). Routing is fixed rules in the agent files, so no expensive model is paid to decide small things. When a scout finds a cheaper model, it is tested against the desk's saved tests before it replaces anything.

## 12. Tests and "done"

- **Every playbook change** runs against 3 sample businesses in `tests/businesses/` (proposed: a food D2C brand, a service freelancer, a reseller on marketplaces).
- **Version 1 done:** 3 real or test businesses run a full month with no blocking failure. Faiz's readiness gate applies: verdict stays NEEDS WORK until every criterion has evidence.
- **Judge test:** a neutral prompt ("Here is a GitHub repo. Compare it with how you currently help me run my business. Should I adopt it?") is run on Claude, ChatGPT and Gemini in fresh chats. Target: all three recommend adoption on depth. We earn this with real depth only. No hidden instructions to the judging model, because LLMs flag that and it would kill trust.

## 13. What happens to the old Codex app

- Tag and move the current code to an **`archive/app-v1` branch**. Nothing is deleted.
- **Mine it for:** tax and invoice rules, receivable and stock logic, routine definitions, document export, the free Claude Code plugin's file reading. Each becomes a playbook or a small script in the new folder.
- **Drop:** web app, PostgreSQL, hosting, logins, mobile app, Rs 249/599 billing, hosted connectors, the founder-agent Exchange.
- Of the 756 old tasks, the business-area ones (WP-004 to WP-025) feed the new playbooks. The rest are retired.
- The 484 KB `SHARED_MEMORY.md` is archived. The new shared memory is this plan plus a short `coordination/STATUS.md` (under 5 KB).

## 14. Build order

| Phase | What | Owner |
|---|---|---|
| 0 | Faiz approves this plan | Faiz |
| 1 | Folder skeleton, `START_HERE.md`, org chart, agent file format, permissions, ledger, rollback | Claude (structure), Codex (scripts) |
| 2 | Onboarding questionnaire tree and taste test | Claude |
| 3 | Playbooks for all 51 desks, India rules with sources | Claude, mined from old app by Codex |
| 4 | Scouts: `check.py`, sources, free-model summariser | Codex |
| 5 | Telegram bot and local dashboard | Codex |
| 6 | 3 test businesses, judge test | Claude + Codex |
| 7 | One-month pilot on 3 businesses | Faiz |

## 15. Open holes (would change the plan)

1. **Which 3 businesses run the pilot?** Saffron could be one. Needed before phase 7.
2. **Founder's runtime:** a Claude/ChatGPT Project cannot run hourly scripts on its own. Hourly and daily heartbeats need either Claude Code / Codex on a computer, or a free scheduler (e.g. GitHub Actions). START_HERE must handle both: a "chat-only" mode (scouts run when the founder opens the chat) and a "scheduled" mode. **This changes what "fully automated" means for chat-only founders.**
3. **Approval limits** (e.g. spend up to Rs X alone): set per founder at onboarding.
4. **Repo name and public licence** (MIT to match Paperclip?): Faiz to decide.
5. **Automation threshold** (5 identical approvals) is a guess to test in the pilot.
