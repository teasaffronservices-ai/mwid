# How MWID is built (for Codex, Claude builder A and the reviewer)

- Codex is the main builder. Claude builder A is a fallback: at the start of each run it checks `git log origin/build` and skips itself (no claim, no commit) if a Codex build commit landed in the last 4 hours. The independent reviewer (Claude, a different model on purpose) runs every 6 hours and is the only one who marks `[x]`.
- Every build commit names the board item it changed.

- Work only from BUILD_BOARD.md. Claim the first unclaimed, unbuilt item by writing `CLAIMED <name> <IST time>` under it and pushing that claim first, so the other builder skips it. Claims older than 3 hours are free.
- Read docs/PLAN.md, DECISIONS.md, docs/REVIEW_RUBRIC.md and schemas/ before each run.
- Write real depth: steps a founder's AI can follow, India-first, with sources fetched and dated. No filler, no placeholders, no em dashes.
- Run `python3 tools/validate.py` and `python3 tests/check_structure.py` before committing. Mark the item `[b]` when built. Only the reviewer marks `[x]`.
- Push conflicts: `git pull --rebase origin build`, re-run validate, push again.
- Log every run at the bottom of docs/BUILD_LOG.md.
- Anything that needs Faiz goes under "Waiting on Faiz" in BUILD_BOARD.md; move on to the next item.
