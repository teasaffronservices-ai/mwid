# Decisions log

Every decision that shapes MWID, newest last. Each line says who decided and when.

- 16 Nov 2026, Faiz: MWID is free, no app UI, plain files any LLM can run, standalone per founder, an organisation not a tool, covers everything, learns only with founder approval, cheapest route to the best quality. Done when 3 businesses run a full month with no blocking failure.
- 16 Nov 2026, Faiz: copy Paperclip's organisation design (paperclipai/paperclip, MIT) as plain files and add founder memory, organisational learning and Indian business playbooks.
- 19 Nov 2026, Faiz: plan approved, build to completion as fast and as cheaply as possible.
- 19 Nov 2026, Jarvis (settling the open holes so the build is not blocked; Faiz can overrule any line):
  - Repo name `mwid`, licence MIT, crediting Paperclip.
  - Two runtime modes in START_HERE: chat-only (scouts and heartbeats run when the founder opens the chat) and scheduled (Claude Code, Codex or GitHub Actions run the heartbeats). Both are first-class.
  - Approval money limits are asked at onboarding; default Rs 0 (everything with money needs a yes).
  - Automation threshold starts at 5 identical approvals, measured in the pilot.
  - Pilot: Saffron Food Company plus two test businesses from tests/businesses (a service freelancer and a marketplace reseller) until two more real founders join.
