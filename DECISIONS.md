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
- 19 Nov 2026 22:03, Faiz: no chat app dependency. MWID must run on any LLM possible; Telegram is only one optional notification adapter among many. AGENTS.md (the Linux Foundation open standard read by Codex, Cursor, Copilot, Gemini CLI, Claude Code and 20+ tools) is the single entry, with thin pointer files for tools that need their own name.
- 19 Nov 2026 22:03, Faiz: do not wait a month. "Done" is redefined: (a) every build item accepted by the independent reviewer; (b) a 30-day compressed simulation for each of 3 test businesses (each simulated day is a scripted batch of real-world events) with zero blocking failures; (c) a 7-day live run on Saffron with zero blocking failures; (d) the judge test passed on Claude, ChatGPT and Gemini.
- 19 Nov 2026 22:03, Faiz: quality bar is the most-used open-source repos: CI on every push, schemas for every file type, tests, contribution and security docs, versioned releases, no item accepted without an independent review.
- By 29 Dec 2026, Faiz: the repository is public.
- 29 Dec 2026, Faiz: this repository stays general. Anything that exists only because of one trade, his own included, is not added here. MWID finds each founder's own rules and keeps them in that founder's private files.
- 29 Dec 2026 17:33 IST, Faiz: whenever someone uses the link, for an idea or a running business, MWID must bring itself up to date with the newest rules by code, and the core must be mostly code so that no important step is missed. Settled by the builder: a GitHub page cannot run code on a visit, so the triggers are a daily hosted run, the first command of every session (mwid.py) and the Claude Code session hook. Code never renews a public rule by itself.
- 29 Dec 2026 17:56 IST, Faiz: the rules must be triggered by the type of business, idea or running, and cover every legal step, paper and mandatory check in full. The code must work in the depth of every department, step by step, not only at the front door. Settled by the builder: legal/ holds duties for kinds of business in general; a duty is only relied on after its official page is read; desks/ holds the steps, data and result of all 204 tasks.
