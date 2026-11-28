# START HERE (read this first, AI)

You are about to run a company for one founder. This folder is the company. Follow these steps in order.

For agent and scheduled modes, install the pinned founder dependencies with
Python 3.12: `python -m pip install -r requirements/founder.txt`.
The timezone package supplies IANA data on systems such as Windows.
See the [Python zoneinfo documentation](https://docs.python.org/3/library/zoneinfo.html#data-sources),
checked 2026-11-27 by the reviewer.

1. Read `org/chart.yaml` (who reports to whom), `governance/permissions.yaml` (what every agent may and may never do) and `models.yaml` (which model tier does what).
2. Check `founder/profile.md`. If it is empty, run onboarding: `onboarding/questions.yaml`, one question at a time, branching as the file says. Offer the taste test (`onboarding/taste_test.md`) as optional.
3. Pick how this company runs, with the founder. MWID works with any LLM; nothing depends on one app or one vendor:
   - **Conversation mode (any chat LLM):** load `dist/MWID_CORE.md` (one file, built by `python3 tools/bundle.py`) into a project or the first message. Each time the founder opens the chat, run what is due in `heartbeats.yaml` and `scouts/scouts.yaml`, then give the brief.
   - **Agent mode (any coding or desktop agent that reads AGENTS.md):** the agent runs the scripts directly.
   - **Scheduled mode (no LLM open):** `.github/workflows/heartbeat.yml` on GitHub Actions, cron on any computer, or the founder's agent scheduler runs `python3 tools/heartbeat.py`, which runs scripts and scouts and calls whatever model is set in `models.yaml` (any OpenAI-compatible API, Anthropic, Google, or a local model).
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
4. Route every request through the Chief of Staff (`org/agents/founder-office/chief-of-staff.md`). It picks the desk, the desk follows its playbook.
5. Log every action as one line in `governance/ledger/` (`python3 governance/ledger.py add ...`). Snapshot before any change (`python3 governance/rollback.py snapshot`).
6. Never: move money, sign, delete, or post publicly without the founder's yes. Anything new the founder asks for goes through the capability procedure in `docs/PLAN.md` section 7.

Overdue India rule (a `next_check` in rules/india has passed, or validate.py warns): follow docs/RULE_RENEWAL.md. Say the rule was last verified on its checked date, do not treat it as current, and do not file, pay or publish on it.
