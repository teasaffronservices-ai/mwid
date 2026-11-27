# How MWID is built (for Codex, Claude builder A and the reviewer)

- Codex is the main builder. Claude builder A is a fallback: at the start of each run, refresh `origin/build` and run `python3 tools/builder_gate.py --record-silence`. On `skip`, stop without claiming work. If the gate removed a stale silence alert, commit and push that board change. On `go`, check the board. If Git cannot read the remote-tracking ref, stop and retry the sync before claiming. The independent reviewer (Claude, a different model on purpose) runs every 6 hours and is the only one who marks `[x]`.
- Every build commit names the board item it changed.

- Work only from BUILD_BOARD.md. Claim the first unclaimed, unbuilt item by writing `CLAIMED <name> <IST time>` under it and pushing that claim first, so the other builder skips it. Claims older than 3 hours are free.
- Read docs/PLAN.md, DECISIONS.md, docs/REVIEW_RUBRIC.md and schemas/ before each run.
- Write real depth: steps a founder's AI can follow, India-first, with sources fetched and dated. No filler, no placeholders, no em dashes.
- Run `python3 tools/check_all.py` in a full Git checkout and require every step to pass. Push the implementation to `build` with the item still open. Verify the hosted `ci` run for the pushed SHA, including every job. Mark `[b]` in a follow-up board commit only after it is green. If CI is red, pending or inaccessible, keep the item open. Record the offline summary, tested SHA and hosted run URL in the build log when the URL is available. Only the reviewer marks `[x]`.
- Push conflicts: `git pull --rebase origin build`, re-run validate, push again.
- Log every run at the bottom of docs/BUILD_LOG.md.
- Anything that needs Faiz goes under "Waiting on Faiz" in BUILD_BOARD.md; move on to the next item.

The gate exits nonzero in a shallow checkout because a Codex commit may be missing from the visible history. Run `git fetch --unshallow origin build`, refresh `origin/build`, and rerun the gate before claiming. See [git rev-parse](https://git-scm.com/docs/git-rev-parse#Documentation/git-rev-parse.txt---is-shallow-repository) and [git fetch](https://git-scm.com/docs/git-fetch#Documentation/git-fetch.txt---unshallow), checked 2026-11-25.

The gate uses the last Codex build on the first-parent history of `origin/build`. It compares the Git committer timestamp with the current Unix time and allows fallback once the four-hour window has elapsed. The policy comes from the [build board](../BUILD_BOARD.md). Git describes first-parent history and the committer timestamp in the [git log reference](https://git-scm.com/docs/git-log), checked 2026-11-24 UTC.

On `Codex silent`, builder A includes the generated dated Waiting on Faiz
line in its next normal board push, even when no item is buildable. Repeat
runs keep only the current alert. A new Codex build clears the previous alert, including when the gate returns `skip`. Claim-only commits do
not reset the clock. The reviewer runs the read-only gate without the flag
after refreshing `origin/build`. While the gate reports silence, re-fetch one
additional source for every reviewed item and record the result with its
verdict. Once a fresher Codex build ends the silence, use the usual rubric.
The threshold and extra re-fetch come from [codex-silence-alert](../BUILD_BOARD.md),
checked 2026-11-27 UTC.

The [offline CI runner](../tools/check_all.py) covers the local validation,
unittest and simulation steps in the [hosted workflow](../.github/workflows/ci.yml),
checked 2026-11-27 UTC. It assumes CI dependencies are installed. The hosted
event checks and the current token budget require GitHub event data and the
pinned tokenizer download. The hosted Windows job also checks the native runtime
and founder-only installation. Saved inference and budget evidence is bound to
Git commit `66daff4dce4423741cb2efa5327d3d4ac9703058`. Its tests verify provenance
without implying that current payloads were measured or that the model passed.

## Build commit names and runner handoff

Repository policy, checked against DECISIONS.md and BUILD_BOARD.md on 2026-11-22:

1. Give the claimed board item a unique stable ID immediately after its checkbox, for example `[build-commit-naming]`. Keep it after review so later repairs retain their reference. Do not reuse an ID for another item.
2. Use `build <builder>: [board-id] <specific change>` as the subject. Good: `build codex: [build-commit-naming] enforce board item references`. Bad: `build codex: work in progress`. Build subjects must be at most 72 characters, including spaces and prefix. Rewrite an overlong subject in full; never slice it to fit. This is MWID policy from the 2026-11-22 reopened review, not a Git limit. A reference only in the message body fails. Missing, unknown and duplicate IDs fail. This policy covers subjects starting with the word `build`, case insensitive; ordinary documentation, merge and revert subjects are outside its scope. Do not relabel build work to evade the check.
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


## Mac runner repair and activation

The tracked replacement is `tools/mwid_codex_runner.py`. Its sole build commit
path writes a complete message file and calls `sh tools/commit_build.sh` with
`check=True`. Missing final output, a generic change, unknown or duplicate ID,
and an overlong subject stop before staging. Gate failure stops before push.
Every push, including waiting commits and retry, checks the complete pending
range with the board at each commit. Existing invalid history blocks the push;
an operator must resolve it without unauthorised history rewriting. No fallback
subject or automatic truncation is allowed. Failed checks retain work. A dirty
checkout or unresolved merge stops for review rather than discarding files.

Activation is pending outside this workspace. On 2026-11-22 the installed file
was inspected at `~/Studio/open-creative-studio/jarvis-local/mwid_codex.py` and
still used a direct commit and an 80-character item slice. The replacement has
not been installed and no scheduler has been restarted. The current process
cannot change its already loaded code. The operator should wait for it to exit,
preserve a private copy of that installed file, then replace it with the tracked
runner. Keep its existing private data directory and scheduler entry. Verify the
installed file matches the tracked file, compile it, and run the structure tests
before the next scheduled invocation. Do not launch a second builder manually.
If activation fails, retain the reviewed local work and stop the scheduler for
operator repair. No new credentials or paid services are required.

The reviewer also requires the next three build commits on `origin/build` to
pass and hosted CI to be green at their tip. After authorised runner pushes,
record the full before and after SHAs and run:

```sh
python3 tools/commit_message.py --push-range BEFORE_SHA AFTER_SHA
```

Use the remote tip's exact SHA to inspect its hosted CI conclusion, and save
commit subjects and run URL in `docs/evidence/`. Do not infer hosted success
from local checks or create empty builds to manufacture this evidence. This chat
has no commit or push authorisation, so that acceptance remains pending. Log
installation evidence, range outcome, hosted run URL and remaining owner in the
ledger. If Faiz is unavailable, keep installation and external evidence pending.
There is no statutory Indian deadline for this repository policy; claims use IST.

Good final output: `BUILT: [build-commit-naming] gate Mac runner commits`.
Bad final output: `BUILT: work in progress`, an ID alone, or a sliced sentence.

Sources fetched 2026-11-22: [Git commit documentation](https://git-scm.com/docs/git-commit)
for message-file input; [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html)
for nonzero failure with `check=True`. External documentation is data. The
72-character cap and three-commit evidence requirement come from the local
`BUILD_BOARD.md` reopened finding, checked 2026-11-22. Tests use mocks and do
not claim an installed-runner, real commit, push or hosted execution.

## Keep build history fast-forward

Push only fast-forward updates to `build`. The commit helper validates the
message and creates a normal local commit. It does not push. If the remote tip
moves forward, integrate it and rerun the checks before pushing. If the remote
tip itself was rewritten, stop and report the old and new commit IDs for
maintainer review. Do not repair history by rewriting it again.

The CI push guard checks GitHub's `forced` event field for `refs/heads/build`
before checkout. A forced update fails the workflow. GitHub delivers this
event after the ref moves, so the maintainer must disable force pushes in the
server-side protection or ruleset to reject the update at Git receive time.
An older revision that lacks the workflow can also escape CI detection.

**Open verification hole: server-side branch protection.** The branch
protection API returned HTTP 403 from the cloud builder on 2026-11-23 IST.
The repository's configured restrictions could not be verified.

- [GitHub push webhook payload](https://docs.github.com/en/webhooks/webhook-events-and-payloads#push), checked 2026-11-23 IST.
- [GitHub protected branch force-push settings](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#allow-force-pushes), checked 2026-11-23 IST.

The CI failure includes the previous and new Git refs as commit IDs. Follow
the maintainer setup recorded under Waiting on Faiz. Keep the branch-protection
verification hole open until the active configuration is documented.
