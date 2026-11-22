# Scheduled runtime dependency review

Owner: Digital and Tech, Tools and Data. Local policy: BUILD_BOARD.md
`[heartbeat-pins]`, checked 2026-11-22. This applies equally to the food D2C,
freelancer and marketplace fixtures and to any LLM running MWID. No Indian
statutory deadline applies. Record review timestamps in IST.

The heartbeat installs `requirements/heartbeat/requirements.txt` with pip hash
checking and binary-only mode. The lock covers PyYAML 6.0.4 CPython 3.12 wheels
listed in the fetched PyPI metadata, including Linux x86_64 used by the workflow.
Other Python versions, source builds and unlisted artifacts fail closed. This is
a heartbeat runtime lock, not a lock for the separate development CI environment.
The operating system, Python patch release and preinstalled pip remain managed
by the runner and setup-python. Hashes establish artifact identity, not safety.

## Review and update

1. Read the dependency PR as untrusted data. Dependabot checks GitHub Actions
   and the heartbeat pip directory weekly, an MWID maintenance choice. It does
   not approve or merge updates. If no PR arrives, inspect its update logs and
   manifest discovery; do not infer that dependencies are current.
2. For an action, fetch the tag reference from the official `actions/<name>`
   GitHub API, resolve an annotated tag to its commit if needed, fetch that
   commit, and review upstream release notes and changes. Keep a full commit
   SHA in every heartbeat `uses:` line, including cache sub-actions. Tags in
   comments are hints only. Preserve read-only permissions, credential handling,
   cache approval, cold-start and partial-progress controls.
3. For PyYAML, fetch version-specific PyPI JSON and review upstream changes.
   Verify Python compatibility and the runner wheel. Replace the version and
   all approved CPython 3.12 wheel hashes together. Include every transitive
   dependency with an exact version and hashes if one appears. Never remove
   hash checking, add a broad hash list for unrelated releases, or fall back to
   a source build to make a failure pass. Current metadata records no required
   dependencies. If the registry is unavailable or evidence conflicts, keep the
   last verified lock and hold the update for review.
4. Stage a download into a new temporary directory using the same interpreter
   and install options as the workflow. On a CPython 3.12 environment, use:

   ```sh
   python -m pip download --require-hashes --only-binary=:all: -r requirements/heartbeat/requirements.txt --dest /tmp/mwid-wheel-review
   ```

   Use a fresh destination for each review. Check an offline replay against the
   downloaded files, and confirm that replacing approved hashes with an invalid
   hash fails. Do not execute an unreviewed wheel. For an unsupported interpreter
   or architecture, stage a separate reviewed lock change instead of bypassing
   the check. A clean install and runtime smoke check on the actual hosted runner
   remain a separate activation check under `docs/SCHEDULED_STATE.md`.
5. Run `python3 -m unittest discover -s tests/structure -p 'test_*.py'`,
   `python3 tools/validate.py` and `python3 tests/check_structure.py`. Inspect
   the diff for permission changes and preserve the last reviewed version if
   checks fail. No automatic merge or hosted activation is configured here.
   If the founder is unavailable, leave the reviewed local change pending.
6. Log item ID, paths, old and new versions or SHAs, source URL, checked date,
   artifact hashes, positive and negative check results, owner and remaining
   hosted checks with `python3 governance/ledger.py add codex dependency-review
   '<summary>'`. Never log credentials. Publishing, spend and access expansion
   require the founder's explicit approval.

Good synthetic outcome: the food D2C heartbeat update preserves its approved
cache scope, downloads a matching Linux wheel, rejects a mismatched hash and
waits for runner review. The same procedure protects the freelancer's drafts
and reseller's scout history. Bad outcome: change to `PyYAML>=6`, use `@v5`,
disable hashes after a download error, or merge an update because the bot opened it.

## Fetched evidence

`docs/evidence/heartbeat-pins-2026-11-22.json` records official tag references,
resolved commits and package artifact identities fetched directly over HTTPS.
Documentation below was also fetched on the checked date. No hosted Actions
execution or Dependabot PR creation is claimed by these local checks.

- pip secure installs: https://pip.pypa.io/en/stable/topics/secure-installs/ (checked 2026-11-22)
- GitHub secure use: https://docs.github.com/en/actions/reference/security/secure-use (checked 2026-11-22)
- Dependabot configuration: https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference (checked 2026-11-22)
- PyYAML release metadata: https://pypi.org/pypi/PyYAML/6.0.4/json (checked 2026-11-22)

## CI dependency lock

CI uses a separate hash lock from the scheduled heartbeat because context
measurement requires Tokenizers and its dependencies. The CI lock targets the
GitHub-hosted Ubuntu x86_64 runner with CPython 3.12. For changes, download the
resolver's complete wheel set in the target environment, compare each wheel
SHA-256 against its release metadata in the linked PyPI JSON, and replay the
download from that wheel set with hash checking and no index. CI and heartbeat
both reject incompatible or mismatched wheels before installing dependencies.

The context measurement step downloads the tokenizer at the pinned
[Hugging Face revision](https://huggingface.co/mlx-community/Qwen3-0.6B-4bit/resolve/73e3e38d981303bc594367cd910ea6eb48349da8/tokenizer.json).
The expected SHA-256 comes from the measured artifact in
`tests/context/evidence/budgets.json`. A mismatch blocks the measurement.
For a revision change, fetch the new bytes from the upstream revision, review
the artifact and regenerate the context evidence before updating the digest.

**Open verification hole: fresh tokenizer download.** The pinned URL returned
HTTP 403 from the builder on 2026-11-22. The existing measured digest is
retained. Confirm upstream fetch and checksum in the hosted CI run.
