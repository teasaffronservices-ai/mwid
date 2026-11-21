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

## Build commit names and runner handoff

Repository policy, checked against DECISIONS.md and BUILD_BOARD.md on 2026-11-22:

1. Give the claimed board item a unique stable ID immediately after its checkbox, for example `[build-commit-naming]`. Keep it after review so later repairs retain their reference. Do not reuse an ID for another item.
2. Use `build <builder>: [board-id] <specific change>` as the subject. Good: `build codex: [build-commit-naming] enforce board item references`. Bad: `build codex: work in progress`. A reference only in the message body fails. Missing, unknown and duplicate IDs fail. This policy covers subjects starting with the word `build`, case insensitive; ordinary documentation, merge and revert subjects are outside its scope. Do not relabel build work to evade the check.
3. Append a dated BUILD_LOG line naming the item, every changed file path (a scoped brace or glob listing is acceptable), checks actually run, any [GUESS], and remaining limits. No model or hosted execution may be claimed from local checks. Historical entries are retained as evidence, not silently rewritten.
4. The runner writes its proposed message to a file and runs `python3 tools/validate.py --commit-message /path/to/message`. A missing file fails closed. Run `sh tools/commit_build.sh /path/to/message` to validate and commit staged changes. Resolve every failure before creating a commit. If this chat is instructed not to commit or push, stop after validation and leave the commit to the runner.
5. Optional local enforcement: inspect `git config --get core.hooksPath` first. If no existing hook setup needs preserving, use `git config core.hooksPath .githooks` in the checkout. If hooks already exist, have their maintainer chain `.githooks/commit-msg "$1"` from the existing commit-msg hook rather than replacing them. The tracked hook is executable and runs the full validator plus the message check. Hook installation is per checkout and has not been performed by this build. Hooks are bypassable with Git's no-verify option, so the runner must still run step 4 explicitly. A failure leaves the proposed change local for correction; never amend, delete or rewrite old commits to fix historical names without authorisation.
6. Log the item ID, changed paths, message-check result and pending runner action through `governance/ledger.py`. Log no secrets. There are no India-specific statutory deadlines for this repository policy; use IST for board claims. If the founder is unavailable or a separate publishing approval is missing, leave that action pending while completing local checks.

Implementation source fetched 2026-11-22: [Git hooks documentation](https://git-scm.com/docs/githooks) describes the commit-msg file argument, nonzero rejection, executable hooks, core.hooksPath and the no-verify bypass. The naming format and stable IDs are MWID policy, not a Git requirement.

On GitHub push events CI checks the complete before-to-after commit range,
using full Git history and the board at each build commit. The check runs
before dependency installation. Branch creation excludes commits reachable
from other remote branches. The workflow reports a failed check after push.
Whether a failed check blocks a merge depends on repository settings.
