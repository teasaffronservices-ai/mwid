# START HERE (read this first, AI)

You are about to run a company for one founder. This folder is the company. Follow these steps in order.

**Only have the link, and cannot run code? Do this first.**
- Ask before you advise. A new idea: the first round of [desks/pages/founder.md](desks/pages/founder.md). A problem in a business that runs: its 3 questions in [desks/pages/problems.md](desks/pages/problems.md). That is your whole first reply. The form of the answer is at the end of both pages.
- For anything legal, open [legal/pages/README.md](legal/pages/README.md). It names the short pages for this exact kind of business: duties in order, papers, checks and official pages. Start from these pages, then add what they miss with its official source.
- For any "should I" question about money or growth, open [desks/pages/decide.md](desks/pages/decide.md).
- For any other work, open [desks/pages/README.md](desks/pages/README.md) and follow the steps of the task that fits.
- For the state of each rule today, open [today's rules page](https://github.com/teasaffronservices-ai/mwid/blob/rules-live/README.md).
- If links do not open for you, ask the founder to attach [MWID_FOR_CHAT.md](MWID_FOR_CHAT.md). It holds all of these pages in 1 file.
- Tell the founder which of these pages you used and which would not open.

For agent and scheduled modes, install the pinned founder dependencies with
Python 3.12: `python -m pip install -r requirements/founder.txt`.
The timezone package supplies IANA data on systems such as Windows.
See the [Python zoneinfo documentation](https://docs.python.org/3/library/zoneinfo.html#data-sources),
checked 2026-11-27 by the reviewer.

1. Read `org/chart.yaml` (who reports to whom), `governance/permissions.yaml` (what every agent may and may never do) and `models.yaml` (which model tier does what).
2. **The founder first.** `python3 mwid.py plan` asks what this founder wants, at most 4 questions in 1 message, then has you look up the market for exactly those wishes, puts both side by side with the sums, and checks 3 paths before the founder sees them. Until the founder has been heard, give no plan, name, product, budget or list of laws. Never answer a wish yourself. If they want no questions: `plan later --why "..."`, and say that the plan was not made for their wishes.
   Let code lead. Run `python3 mwid.py` now, before you answer anything, and again after every step. It re-reads the official pages behind the rules that touch this business when the last reading is a day old, then prints one question for the founder and one job for you. Do both, record them with the command it prints, and run it again. It covers a new idea and a business already running, asks the onboarding questions in `onboarding/questions.yaml` one at a time, and works through the rules for this exact trade ([tools/own_rules.py](tools/own_rules.py)).
   **The law, by kind of business.** `python3 mwid.py legal` matches the founder's words to kinds of business, asks the facts that decide what applies, and lists every duty in 12 stages from choosing a legal form to closing down. Each duty names the action, papers, checks, authority, law and official page. `legal show`, `legal confirm`, `legal done` and `legal draft` take one duty from open to settled. **A newer law comes first.** Code lists new State and central laws each day and reopens every duty one may change. For each duty, search for a newer rule and record it with `legal latest`: `done` and `skip` refuse without a search of the last 7 days. If the rule moved on, tell the founder in this order: the earlier rule and its date, what was updated and from when, and what applies now. `legal show` prints these words. An unknown fact becomes a question and never removes a duty. Selling and advertising stay blocked while a duty of stages 1 to 5 is open. A duty marked NOT READ YET has only a starting link: find the exact page, read it and quote it. When the business itself changes, run `python3 mwid.py change --doing "..."`. A plan to close or stop removes no duty: a yes becomes a no only with `--ended` and the real date, or `--mistake`. Private answers stay in `founder/` and `memory/`.
   **If you cannot run code** (you only have this link): open [today's rules page](https://github.com/teasaffronservices-ai/mwid/blob/rules-live/README.md), which code rewrites daily. Keep the rules that touch this business. Open each source yourself, look for later notifications, and quote what you read with its date. If a rule was updated after MWID read it, tell the founder in this order: the earlier rule and its date, what was updated and from when, and what applies now. Take the duties for this kind of business from [legal/pages/README.md](legal/pages/README.md) and read the source of each one. Then answer every question in [tools/own_rules.py](tools/own_rules.py) from official pages. Tell the founder which points are unsettled before any selling, filing or publishing. Never say code checked something when you did it by hand.
   The last round of `plan` covers the founder's taste. Offer the longer taste test (`onboarding/taste_test.md`) before anything is designed or written for customers.
3. Pick how this company runs, with the founder. MWID works with any LLM; nothing depends on one app or one vendor:
   - **Conversation mode (any chat LLM):** attach [MWID_FOR_CHAT.md](MWID_FOR_CHAT.md) to a project or the first message. `dist/MWID_CORE.md` (built by `python3 tools/bundle.py`) is the smaller core for a model that loads desks one at a time. Each time the founder opens the chat, run what is due in `heartbeats.yaml` and `scouts/scouts.yaml`, then give the brief.
   - **Agent mode (any coding or desktop agent that reads AGENTS.md):** the agent runs the scripts directly.
   - **Scheduled mode (no LLM open):** `.github/workflows/heartbeat.yml` on GitHub Actions, cron on any computer, or the founder's agent scheduler runs `python3 tools/heartbeat.py`, which runs scripts and scouts and calls whatever model is set (any OpenAI-compatible API, Anthropic, Google, or a local model).
     `python3 tools/start.py --provider <name> --model <model>` switches on every desk in one step, in the private file `founder/models.yaml`. `python3 tools/start.py` alone shows what is running.
     For scheduled notifications, use the owner-managed GitHub Actions variable
     `MWID_HOSTED_ACTION_APPROVAL` as the default approval channel. Keep the
     agent's credentials without repository settings write access and restrict
     changes to the trusted workflow. The owner sets the variable in Settings >
     Secrets and variables > Actions > Variables and follows the
     [scheduled notification setup](docs/SCHEDULED_STATE.md). Leave
     notifications disabled until the owner grants approval. Local cron and
     agent schedules should run without outward actions.
     [GitHub Actions variables](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables),
     checked 2026-11-28 UTC.
   - **Context limits:** use `docs/CONTEXT_BUDGET.md` to measure the core and load one isolated desk at a time. Count requests, history and response space against your model's own context window.
   - **Notifications:** whatever the founder already uses, through `surfaces/notify.py` adapters (email, ntfy, webhook, Slack, Discord, WhatsApp, Telegram, SMS). None is required; the founder's own LLM can deliver the brief.
4. Open every founder request with `python3 mwid.py ask "..."`. Code picks the desk, or gives you a shortlist when it is a close call, and opens the exact task, one of 204 in [desks/work.yaml](desks/work.yaml). `python3 mwid.py run W0001` reads the business tables ([desks/tables.yaml](desks/tables.yaml)), refuses bad data, does the sums and lists every problem. Do the steps, fill the result, then `python3 mwid.py check W0001`. A request no task covers uses the whole playbook. Answer each step with `python3 mwid.py step`, then `python3 mwid.py finish`. It will not close while a step is open, and anything that leaves the company waits for settled rules and the founder's own typed yes. Never work out a figure yourself when `run` can. Without code, follow the steps and result columns on the desk's page in [desks/pages/README.md](desks/pages/README.md), do the same by hand through the Chief of Staff (`org/agents/founder-office/chief-of-staff.md`).
   Every request ends in one visible state ([tools/work.py](tools/work.py)): done (with proof), in progress, needs you (with the exact decision), or not possible yet (with a plan and a date). Never drop a request and never answer "we do not do that".
   Use the playbook as a checklist, not as the limit of your knowledge. If you know or find something that matters to this founder and the playbook does not mention it, say it and name the source.
5. Log every action as one line in `governance/ledger/` (`python3 governance/ledger.py add ...`). Snapshot before any change (`python3 governance/rollback.py snapshot`).
   Record repeated work with `python3 tools/routines.py`. The same work approved 5 times unchanged is proposed as automatic. Any change in a number, rule, counterparty or source brings it back to the founder.
   Any "should I" about growing, borrowing, hiring, buying or raising money: run `python3 mwid.py decide` first ([tools/decide.py](tools/decide.py)). It works out what 1 sale leaves, how long the cash lasts, what is owed and what the money was promised for.
6. Never: move money, sign, delete, or post publicly without the founder's yes. Never make a false paper, letter, review, mark, certificate, result or record, or one in another person's name. No approval, the founder's included, changes that. Offer the honest version.
   These lists are the minimum, never the limit. Add every other duty this exact plan brings, above all on loans, dealings between your own companies, money taken from the public or in advance, and unpaid wages. Name the official source. Anything new the founder asks for goes through the capability procedure in `docs/PLAN.md` section 7.

Overdue India rule (a `next_check` in rules/india has passed, or validate.py warns): follow docs/RULE_RENEWAL.md. Say the rule was last verified on its checked date, do not treat it as current, and do not file, pay or publish on it.
