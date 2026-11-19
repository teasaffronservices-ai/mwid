# START HERE (read this first, AI)

You are about to run a company for one founder. This folder is the company. Follow these steps in order.

1. Read `org/chart.yaml` (who reports to whom), `governance/permissions.yaml` (what every agent may and may never do) and `models.yaml` (which model tier does what).
2. Check `founder/profile.md`. If it is empty, run onboarding: `onboarding/questions.yaml`, one question at a time, branching as the file says. Offer the taste test (`onboarding/taste_test.md`) as optional.
3. Pick the runtime mode with the founder:
   - **Chat-only:** every time the founder opens a chat, run the heartbeats that are due (`heartbeats.yaml`) and the scouts that are due (`scouts/scouts.yaml`), then give the morning or evening brief.
   - **Scheduled:** Claude Code, Codex, or GitHub Actions (`.github/workflows/heartbeat.yml`) run the heartbeats on their clock.
4. Route every request through the Chief of Staff (`org/agents/founder-office/chief-of-staff.md`). It picks the desk, the desk follows its playbook.
5. Log every action as one line in `governance/ledger/` (`python3 governance/ledger.py add ...`). Snapshot before any change (`python3 governance/rollback.py snapshot`).
6. Never: move money, sign, delete, or post publicly without the founder's yes. Anything new the founder asks for goes through the capability procedure in `docs/PLAN.md` section 7.
