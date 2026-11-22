# Full-suite CI repair

## Scope

Internal acceptance source: BUILD_BOARD.md `[ci-full-suite]`, reviewer findings of
2026-11-22, checked locally on 2026-11-22. Hosted evidence for the repaired commit is recorded below. Local execution
alone cannot close the hosted gate. Independent reviewer acceptance is pending. This build does not
commit, push, dispatch Actions or change repository settings.

## Reproduce and hand off

1. Run `python3 tools/validate.py`, `TZ=UTC python3 tools/validate.py`,
   `python3 tests/check_structure.py` and `python3 tools/bundle.py --check`.
2. Run each unittest discovery command in `.github/workflows/ci.yml`. Do not
   omit a folder or mask a failing exit. `tests/structure/test_ci_coverage.py`
   checks that every folder containing tests has an unconditional discovery.
3. If a current payload differs from saved context evidence, preserve the old
   reports in a dated history directory. Follow docs/CONTEXT_BUDGET.md to measure
   with the pinned tokenizer and rerun all five CPU requests. Review actual raw
   answers before updating the review hash. Never rewrite historical payload
   hashes to pretend the old inference ran on new files. Keep a rejected model
   rejected even when its context fits.
4. Follow tests/sim/README.md to regenerate simulation evidence in a separate
   directory. Compare with the saved outputs. If they already reproduce, retain
   the saved evidence. Do not change synthetic tax reminders into legal claims.
5. The runner validates its proposed build message through docs/BUILDER.md, then
   performs its authorised commit and push. Inspect the resulting hosted run for
   the exact commit. Record its URL and conclusion in docs/BUILD_LOG.md. On a red
   run, retain the failure and repair it; on missing access, keep the board item
   open under Waiting on Faiz. Do not label a local run hosted or green.

## Date boundary regression

HOLES.md uses IST calendar dates. `tests/structure/test_hole_validation.py`
freezes an instant that is 21 November in UTC and 22 November in Asia/Kolkata.
It accepts a checked date of 22 November and still rejects 23 November. This is
repository date policy, not a statutory deadline. No live founder data or India
legal rules were changed by this repair.

## Evidence sources

Fetched 2026-11-22 for the CPU refresh:

- Pinned tokenizer: https://huggingface.co/mlx-community/Qwen3-0.6B-4bit/resolve/73e3e38d981303bc594367cd910ea6eb48349da8/tokenizer.json
- Runtime release and published archive digest: https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b12566
- Runtime archive: https://github.com/ggml-org/llama.cpp/releases/download/b12566/llama-b12566-bin-macos-arm64.tar.gz
- Model file listing and published LFS digest: https://huggingface.co/api/models/Qwen/Qwen3-0.6B-GGUF/tree/23749fefcc72300e3a2ad315e1317431b06b590a
- Pinned model: https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf

Log item ID, changed paths, local commands and exit results, evidence locations,
model rejection, hosted URL when available and pending runner action through
`governance/ledger.py`. Never log credentials or private model payloads.

## Recheck, 2026-11-22

All test folders pass locally after the actual CPU evidence refresh. Simulation
outputs regenerated in a separate temporary directory reproduce saved reports.
Both default and UTC validator runs, structure and bundle checks pass.
The current hosted run at
https://github.com/teasaffronservices-ai/mwid/actions/runs/44962640225
failed before tests: commit 08e10ea35de502f2905dd8037c41693aa902e6bb has
no specific change description after its board ID. Read the job via GitHub API
on 2026-11-22. Preserve historical commits. The next runner subject must include
the description, for example `build codex: [ci-full-suite] refresh current context evidence`.
This item remains reopened until a new exact-commit hosted run passes.

## Hosted result verified, 2026-11-22

GitHub API read through `gh run view 44965813325` confirms push CI succeeded
for exact commit `9137f25c892e76b0f9e5817c44a8ca4f40ae7535`, the checkout
HEAD at verification. Run: https://github.com/teasaffronservices-ai/mwid/actions/runs/44965813325.
Job completed at 2026-11-22 00:16:59 UTC (05:46:59 IST).
Raw response: `docs/evidence/ci-full-suite-2026-11-22.json`.
All ten test-folder discovery steps succeeded, along with the pushed-subject
gate, validator, structure check, bundle check, tokenizer fetch, context
measurement and simulation replay. This supersedes the pending hosted status
in the earlier dated recheck; its failed run remains historical evidence.
Only evidence and handoff documentation changed in this closure. No new code,
commit, push, workflow dispatch or repository setting change was performed.
The board is built, with independent reviewer acceptance still pending.
