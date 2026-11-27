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
   To receive a report, obtain approval for artifact storage and its audience
   before setting `MWID_HEARTBEAT_REPORT_APPROVED=true`. On the workflow run's
   page, download the `mwid-heartbeat-review-<run>-<attempt>` artifact under
   Artifacts. Its JSON contains new desk drafts, public scout diffs and failed
   job IDs. An empty results list means this run produced no new results.
   Leave approval unset if the repository audience may not see the drafts.
   Review every result before action. Draft text stays out of CI logs.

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

## Hosted scheduling limits

GitHub disables scheduled workflows in public repositories after 60 days
without repository activity. The workflow warns when the default-branch tip
is at least 50 days old as an early indicator. Other activity can affect
GitHub's count. Monitor missed runs independently because a disabled schedule
cannot warn. Re-enable a disabled workflow through GitHub Actions once the
maintainer has reviewed state recovery. GitHub can evict caches unused for
more than seven days. Check the restore result after any interruption.
Actions schedules run on the default branch, and GitHub may delay or drop
scheduled work under load.

The workflow allows 45 minutes as a local operational budget. The enabled
scout catalog can take 21 requests at the 15-second socket timeout. The
rule-source sweep and optional model requests add time. Review the enabled
scopes and observed run durations before increasing them. A socket timeout
is not an overall runtime guarantee. A hard timeout can prevent upload and
cache save. When artifact upload fails but state save succeeds, recover the
stored results from that approved cache instead of repeating delivered work.
Artifact access follows repository permissions and repository retention
policy. Store only drafts and public excerpts approved for that audience.

- [GitHub schedule behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule), checked 2026-11-23.
- [GitHub cache eviction policy](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching), checked 2026-11-23.
- [GitHub artifact download and access](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts), checked 2026-11-23.
- [Pinned upload action](https://github.com/actions/upload-artifact/tree/ea165f8d65b6e75b540449e92b4886f43607fa02), tag checked with Git on 2026-11-23.

**Open verification hole: hosted artifact delivery.** Repository activation
and the approved hosted bootstrap are pending. The offline workflow test
verifies local report generation with mixed results and failure.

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

## Desk model setup

Copy `models.example.yaml` to a private configuration and pass it with
`python3 tools/heartbeat.py --models /path/to/private-models.yaml`. Select a
model that has passed the desk's saved cases and enable only that desk ID.
Use the sample runtime entries for OpenAI-compatible, Anthropic, Ollama or
Google. Hosted credentials come from the environment name in `key_env`.
Anthropic uses a default limit of 512 output tokens when `max_tokens` is
omitted. This is a local draft budget. Ollama accepts a custom loopback
`base_url` and bypasses HTTP proxies; the adapter appends the chat path.

Map the desk ID in `heartbeat.facts_files` to the operator-approved text
file. Resolve relative paths from the invocation directory. An absent or empty
file produces a draft labelled generic. GitHub Actions refuses every configured
facts file. Outside Actions, Ollama may read the approved file locally. For
a cloud model, first obtain the founder's approval for the file contents and
destination. In the private configuration, map the same desk ID in
`heartbeat.facts_cloud_approved` to `anthropic`, `google` or the exact
OpenAI-compatible HTTPS endpoint. Remove the entry to revoke permission.
Reconfirm approval before replacing the file or changing the provider's data
handling. Keep the private state directory outside hosted caches. Model
outputs are drafts for review.

Set `runtime.timeout_seconds` to a positive integer when the model needs a
different socket timeout. Defaults are 300 seconds for Ollama and 30 seconds
for cloud providers. These are local runtime settings from the
[reopened acceptance criteria](../BUILD_BOARD.md), checked 2026-11-24.
A timeout reports the effective value and calls for reviewing runtime speed
or the connection. Anthropic's optional `runtime.anthropic_version` uses a
date in YYYY-MM-DD format and defaults to the existing version.

Use the named runtime field, missing environment variable name or HTTP status
in the error line to correct configuration before rerunning. Keep credential
values, upstream response bodies and draft contents out of logs. The provider
tests use mocked responses. Live provider access and model suitability have
not been verified by this change.

- [Runtime acceptance criteria](../BUILD_BOARD.md), checked 2026-11-23.
- [Anthropic Messages contract](https://platform.claude.com/docs/en/api/messages/create), checked 2026-11-23.
- [Gemini generateContent contract](https://ai.google.dev/api/generate-content), checked 2026-11-23.
- [Ollama OpenAI-compatible chat contract](https://docs.ollama.com/api/openai-compatibility), checked 2026-11-23.

When report upload is approved, the Actions summary shows the number of review
results and new failures. An unchanged public scout outage stays in scheduled
state and is reported once until the source recovers. A source outage alone
does not fail the workflow. Configuration, state and runtime errors still
fail it. Empty reports are not uploaded.

For an optional counts-only notification, approve the intended recipient and
set repository variable `MWID_HEARTBEAT_NOTIFY_APPROVED` to `true`. Set
`MWID_HEARTBEAT_NOTIFY_APPROVAL_ID` to an unexpired, scoped approval ID from the owner-managed
`MWID_HOSTED_ACTION_APPROVAL` variable, following [runtime security](../governance/security.md#approval-checks-in-the-runtime). Store a
single route object in the Actions secret `MWID_HEARTBEAT_NOTIFY_ROUTE`. Use
the route fields in [the notification guide](../surfaces/README.md). For
example, configure its `token_env` or `url_env` field to refer to the Actions
secret `MWID_HEARTBEAT_NOTIFY_TOKEN` or `MWID_HEARTBEAT_NOTIFY_URL` respectively.
The workflow sends the counts and Actions run link only. Leave the variable
unset when no route has been approved.

The [GitHub workflow commands reference](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands)
documents step summaries and outputs, checked 2026-11-24. The [reopened board item](../BUILD_BOARD.md)
defines the reporting and approval requirements, checked 2026-11-24.

The daily rule-source sweep reports queued rules and source fetch failures in
the approved artifact. The summary and notification show their counts only.
Use the named failed rules to locate the URLs in the review queue. A failed
fetch leaves legal verification pending. Invalid registry or state data still
fails the run, with the subprocess name and exit status in the job log.

Hosted bookkeeping for model calls and review approvals uses
`scouts/state/ledger/`, included in the same approved cache scope as scheduled
drafts. Keep this directory restricted to generic heartbeat ledger rows.
A recovered copy can be rendered locally using
`python3 surfaces/dashboard.py --ledger scouts/state/ledger --output dashboard.html`.
The local ledger path is unchanged. The [reopened board item](../BUILD_BOARD.md)
defines the rule-source and ledger requirements, checked 2026-11-24.
