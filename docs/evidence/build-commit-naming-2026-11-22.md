# Build commit runner repair

Checked 2026-11-22, local implementation only.

The installed Mac runner was read from
`~/Studio/open-creative-studio/jarvis-local/mwid_codex.py`.
Its SHA256 at inspection was
`abd0228a1496245b3fe9071e21f14ca04abd37fb751a24f01a8644dcc6b1c2b4`.
It selected a generic fallback, sliced the item to 80 characters, called
`git commit -m` directly and pushed without checking the commit result.
That explains why the existing repository gate did not prevent bad commits.

`tools/mwid_codex_runner.py` is a tracked replacement based on that inspected
file. Commit creation now passes a complete message file to the existing
shell gate and propagates rejection. Every push checks pending subjects.
The replacement also preserves failed work and stops on dirty checkouts,
conflicts, failed waiting pushes and a branch other than build. No installed
file was changed: it lies outside the writable workspace. Activation procedure
and rollback limitations are in `docs/BUILDER.md`.

Verification: both required gates PASS; all 38 structure tests PASS, including
five new runner tests. Cases cover 72 and 73 characters including Unicode,
missing output and bad subjects before staging, exact message-file handoff,
nonzero gate propagation and rejecting pending commits before a push.
Mocks prevent all commit and push calls. Existing hook tests run the real
validator without creating a commit. No remote history was changed.

Official documentation fetched through web tools on 2026-11-22:

- https://git-scm.com/docs/git-commit : message-file input.
- https://docs.python.org/3/library/subprocess.html : check=True raises on nonzero exit.

The numeric cap and three-commit requirement are repository policy from the
reopened board finding, not Git requirements. No [GUESS] values added.

Remaining acceptance: operator installation of the tracked replacement,
then the next three real build commits on origin/build passing the range gate,
and hosted CI green at the exact tip. This run neither committed nor pushed.
There is no claim of installed-runner enforcement or hosted CI success.
