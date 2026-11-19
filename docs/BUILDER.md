# How MWID is built (for the scheduled builder and Codex)

- Work only from BUILD_BOARD.md, top unticked item first. Read docs/PLAN.md and DECISIONS.md before each run.
- Write real depth: steps a founder's AI can follow, India-first, with sources and dates. No filler, no placeholders, no em dashes.
- Run `python3 tests/check_structure.py` before committing. Commit to branch `build` with message "build: <item>".
- Log what you did at the bottom of docs/BUILD_LOG.md (date, item, files, anything uncertain marked [GUESS]).
- If a step needs Faiz (a decision, money, a sign-in, making the repo public), add it under "Waiting on Faiz" in BUILD_BOARD.md and move to the next item.
