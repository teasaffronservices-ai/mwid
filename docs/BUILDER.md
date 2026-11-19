# How MWID is built (for builders A and B, the reviewer and Codex)

- Work only from BUILD_BOARD.md. Claim the first unclaimed, unbuilt item by writing `CLAIMED <name> <IST time>` under it and pushing that claim first, so the other builder skips it. Claims older than 3 hours are free.
- Read docs/PLAN.md, DECISIONS.md, docs/REVIEW_RUBRIC.md and schemas/ before each run.
- Write real depth: steps a founder's AI can follow, India-first, with sources fetched and dated. No filler, no placeholders, no em dashes.
- Run `python3 tools/validate.py` and `python3 tests/check_structure.py` before committing. Mark the item `[b]` when built. Only the reviewer marks `[x]`.
- Push conflicts: `git pull --rebase origin build`, re-run validate, push again.
- Log every run at the bottom of docs/BUILD_LOG.md.
- Anything that needs Faiz goes under "Waiting on Faiz" in BUILD_BOARD.md; move on to the next item.
