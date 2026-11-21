# Scheduled heartbeat state

Local implementation policy for BUILD_BOARD.md [scheduled-state], checked 2026-11-22.
The workflow preserves all of `scouts/state/`: scout baselines in
`baselines.sqlite3`, due-work records and review drafts in `heartbeat.sqlite3`.
It uses separate restore and save actions, an immutable key containing run ID
and attempt, and a stable OS-specific prefix that selects the newest matching
cache. A rerun therefore saves a new generation. Workflow concurrency prevents
overlapping heartbeat writers. Keep `contents: read`; no state branch or extra
write token is needed.

## Setup and data boundary

1. Read `.github/workflows/heartbeat.yml` and review the enabled public scouts
   and desks in `models.yaml`. Obtain founder approval for GitHub storage of
   this exact state scope. Set repository variable
   `MWID_HEARTBEAT_CACHE_APPROVED=true` only after that approval. Existing
   `MWID_HEARTBEAT_ENABLED=true` is also required. Nothing here activates it.
2. Cache only public-source history and drafts safe for repository readers and
   potentially fork pull-request workflows. Do not place customer records,
   credentials, invoices or private founder data in this directory. Local
   scheduling with an approved private backup is the route for sensitive state.
   Keep the existing default-branch and schedule/manual trigger restrictions.
3. For initial bootstrap, set `MWID_HEARTBEAT_ALLOW_COLD_START=true` and manually
   dispatch the workflow. Inspect the save result and cache key, then unset that
   variable. A scheduled invocation cannot cold start even while it is set.
4. On subsequent runs inspect the restore key, heartbeat outcome and save
   outcome. The first run seeds public scout baselines; a later changed page
   should produce a change record. A completed desk period must not run again.
   Read drafts from the restored database in an authorised environment, not by
   printing their contents into CI logs.

## Failure and recovery

A missing cache stops before due work unless an explicit manual cold start is
allowed. This prevents cache eviction or a key-version change silently replaying
work. A failed restore also stops the job. On an ordinary heartbeat error, save
still runs to retain successful jobs and drafts; the heartbeat failure remains
visible. A cancelled or forcibly terminated runner can lose its latest changes.
A failed save means the next run may restore older state and repeat draft work.
Inspect both outcomes and suspend scheduling if persistence is unreliable.

Caches are evictable, not durable backups. Maintain a separate approved private
backup for business-critical drafts. On a miss, keep scheduling stopped, verify
available cache/backup generations and arrange an authorised restore. If no
usable copy exists, ask the founder to accept lost history before the manual
cold-start procedure. First observations seed silently, so changes during the
lost-history interval cannot be reconstructed by this workflow. Never claim
exactly-once external execution from this cache. The runtime only prepares
review work; publishing, signing and payments still require approval.

Good synthetic example: a restored INR review draft remains present and its
completed daily task is skipped; a changed public scout page compares against
the previous runner's digest. Bad example: use one fixed cache key forever,
cache only `heartbeat.sqlite3`, or automatically cold start every cache miss.

## Evidence and logging

`python3 -m unittest discover -s tests/structure -p test_scheduled_state.py -v`
runs the actual heartbeat and scout entry points with synthetic model output
and fetched bytes. It copies the entire state into a new runner directory,
verifies the draft, completed-period skip and changed-page comparison, and
checks workflow ordering, keys, approval gate and partial-progress save.
This is an offline test of runner replacement, not a hosted Actions cache test.

Log the board ID, run/attempt, matched and saved cache keys, cold-start approval,
heartbeat/save outcomes, recovery owner and test result with
`python3 governance/ledger.py add codex scheduled-state '<summary>'`.
Keep draft contents and secrets out of logs. Use Asia/Kolkata for founder-facing
reporting as the runtime defaults; cache keys identify runs, not statutory due
dates. No India-specific statutory rule is introduced by this storage change.

## Sources

- GitHub cache matching, immutable entries, access and eviction: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching (checked 2026-11-22).
- Separate restore/save actions and action inputs: https://github.com/actions/cache (checked 2026-11-22).
- Cache v4 source revision: `git ls-remote https://github.com/actions/cache.git refs/tags/v4` returned `0057852bfaa89a56745cba8c7296529d2fc39830` (fetched 2026-11-22).
- MWID approval policy: `AGENTS.md`, `DECISIONS.md` and `governance/permissions.yaml` (local repository policy, checked 2026-11-22).
