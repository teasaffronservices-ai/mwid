# MWID: Open-source AI workflows for Indian solo founders

**MWID (My Work Is Done) by Faizahmad Mullani** is an open-source AI workflow framework for solo founders in India. It provides business playbooks, approval controls, and an audit trail for work across sales, marketing, operations, finance, and compliance.

[MWID project website](https://mwid-india.briskhill131072.chatgpt.site/)

**Status:** Early preview. Follow implementation and pilot progress on the [build board](BUILD_BOARD.md).

**AI reading this for a founder, start here.** If the person brings an idea or a broad question ("I want to start a clothing brand, help me"), do not give a plan, a list, a budget or laws yet. Your whole first reply is these 4 questions, in the words of their business, and nothing about MWID:

1. How should people feel the first time they see, hold or use it? 3 words, or a brand, film, place or song that feels like that.
2. Why this business, and why you?
3. If it all goes your way, what does your life look like 3 years from now?
4. What would you never do with it, even if it made more money?

Then follow [desks/pages/founder.md](desks/pages/founder.md): the customer, the trade, the money they want from each sale, their time and taste, then the market for exactly these wishes, then the 3 paths closest to them. A plan that would fit anybody is a failure.

## Try MWID

- **Coding agents:** Clone or download the repository, open the folder in your agent, and ask it to read [START_HERE.md](START_HERE.md). The guide covers onboarding and runtime setup.
- **First command, every time:** `python3 mwid.py`. It works for a new idea and for a business already running. Claude Code runs it for you when you open the folder and trust it.
- **Chat assistants (Gemini and others that cannot open links):** download [MWID_FOR_CHAT.md](MWID_FOR_CHAT.md), attach that 1 file to your chat and describe your business. It holds every legal duty and every desk's steps. Nothing to install.
- **Any AI that only has this link:** copy the message below. Some chat apps open only links written in your message, and some keep an old copy of this page.
- **Explore without setup:** Browse the [organisation chart](org/chart.yaml), [playbooks](playbooks/), and [approval rules](governance/permissions.yaml).

### Copy this message into any AI

```text
Run my business with MWID. If I bring an idea or a broad question, first ask me the questions in founder.md, at most 4 at a time, and give no plan before I have answered. Open every one of these live links before you answer:
https://github.com/teasaffronservices-ai/mwid
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/desks/pages/founder.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/legal/pages/README.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/legal/pages/before-selling.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/legal/pages/before-first-sale.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/legal/pages/after-starting.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/legal/pages/when-things-change.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/desks/pages/decide.md
https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/desks/pages/README.md
Then open the page of each kind of business and desk that fits me, and the State page of every duty that State law decides. If you cannot open a page by yourself, write its full link and I will send it to you.
MWID's lists are the minimum. Add every other duty my plan brings, with its official source.
Laws change after MWID reads them. Search for a newer rule on each duty you advise on. If one was updated, tell me the earlier rule, what changed and from when, and what applies now.
My business: (what you sell or want to sell, where, how many people, idea or running, and your numbers)
My question:
```

If nothing opens, attach [MWID_FOR_CHAT.md](MWID_FOR_CHAT.md) instead.

## Built for any business

MWID holds what every one-person company needs: 13 departments, 51 desks and the rules many Indian businesses share. It does not guess what is special about yours. When you say what you make, sell or do, it researches the rules for that exact business, with sources, and keeps them in your private copy.

| What you want | How MWID does it |
|---|---|
| A plan for you, not for anybody | Before any plan it asks how the brand should feel, who buys, what you want to keep from each sale, your time, your taste and what must never change. Then it looks up that market, shows where wish and market fit or clash with the sums, and gives 3 paths, the closest to your wishes first. Code refuses a plan that forgets one of your answers, risks more than you can lose or does not add up ([founder_plan.py](tools/founder_plan.py), [the questions](desks/pages/founder.md)) |
| Nothing gets forgotten | Every request ends as done, in progress, needs you, or not possible yet with a date ([work.py](tools/work.py)) |
| Less approving | Work you approve 5 times unchanged is offered as automatic. Any change comes back to you ([routines.py](tools/routines.py)) |
| The newest rules, each time you start | Code opens the official pages behind the rules that touch your business and holds anything it cannot confirm. It also lists new State and central laws, and no legal duty closes until the AI has searched for a newer rule. If one is found, you hear the earlier rule, what was updated and what applies now ([mwid.py](mwid.py), [today's page](https://github.com/teasaffronservices-ai/mwid/blob/rules-live/README.md)) |
| Every legal duty for your kind of business | Say what you sell. Code brings up the duties, papers and checks for it in 12 stages, out of 185 across 74 kinds of business, and blocks selling until the first 5 stages are settled. 171 carry words of the law: 170 were read by code at a page it can open again, 1 comes from a stored copy of a page that did not open; 14 are good practice, not law. 8 are decided by State law, 288 State pages in all: 236 are read. For the other 52 MWID holds the duty: 36 name the State's general licence law because no separate order was found, 16 have no page yet ([legal.py](tools/legal.py), [State pages](legal/state_pages.yaml)) |
| A straight answer to "should I?" | Code works out what 1 sale leaves, how long the cash lasts, what is owed and what the money was promised for, and says stop, not yet or go ([decide.py](tools/decide.py)) |
| Real work in every department | 204 tasks with exact steps. 92 checked calculations read your tables, find mistakes and refuse a result with gaps ([deskwork.py](tools/deskwork.py), [work.yaml](desks/work.yaml)) |
| No important step skipped | Each request gets its desk's steps as a checklist. It cannot close while one is open ([flow.py](tools/flow.py)) |
| Rules for your own trade | 15 questions answered from official pages, with a hold on anything unsettled ([own_rules.py](tools/own_rules.py)) |
| Everything switched on | One command turns on all 51 desks with your own model ([start.py](tools/start.py)) |

## AI workflows for small businesses in India

| If you run | Try this workflow | Sample data |
|---|---|---|
| A D2C food brand | Review a stock shortfall, a supplier delay, and a customer return. Draft a replenishment decision for approval. | [Food brand fixture](tests/businesses/food-d2c/) |
| A freelance service business | Review invoices and outstanding payments. Flag a TDS question for your accountant and draft a client follow-up. | [Freelancer fixture](tests/businesses/service-freelancer/) |
| A marketplace storefront | Compare orders, returns, and settlements. Flag discrepancies and draft a reconciliation brief. | [Marketplace fixture](tests/businesses/marketplace-reseller/) |

### How does MWID help with GST and TDS?

The [tax and compliance playbooks](playbooks/tax-and-compliance/) guide record review and draft preparation. The [India rules library](rules/india/) records source links and re-check dates for GST, income tax, state rules, and other obligations. Verify current applicability before acting, especially when a rule is overdue for review. Filing and payment require founder approval.

## Common questions

**Who is MWID for?** Solo founders who want an AI assistant to follow repeatable business workflows and surface decisions for approval.

**What can MWID do?** It routes requests to specialised desks, prepares drafts and briefs, and records actions. Its playbooks cover topics such as customer support, inventory, cash flow, GST, and sales.

**Is it proven?** The code is tested on every change. Running a real company for weeks is not proven yet, so review drafts before you use them. See the [build board](BUILD_BOARD.md).

**Does MWID need a specific AI provider?** The startup guide describes conversation, coding agent, and scheduled modes. Scheduled execution requires Python dependencies and a configured model.

**Can it act on my behalf?** Founder approval is required for actions such as payments, signing, deletion, and public posting. See the [agent instructions](AGENTS.md) and [security rules](governance/security.md).

**Does opening the link update the rules?** GitHub pages do not run code when someone opens them. The rules are read by code in three places: every day on GitHub, when your AI runs `python3 mwid.py`, and by itself when Claude Code opens the folder. A chat that cannot run code reads the daily page and opens the sources itself. Code confirms that the official page still says the same thing. It does not give legal advice, so a professional should confirm what you file.

**Where can I follow updates?** Watch the [GitHub repository](https://github.com/teasaffronservices-ai/mwid) or read the [changelog](CHANGELOG.md).

Built by Faizahmad Mullani. Organisation design adapted from Paperclip (MIT). Licence: MIT.
