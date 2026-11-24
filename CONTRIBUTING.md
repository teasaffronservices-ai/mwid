# Contributing to MWID

1. Every file type has a schema in `schemas/`. Run `python3 tools/validate.py` before any commit; CI runs it on every push and pull request.
2. Playbooks must have every required section (see `schemas/playbook.md`). Rules must carry a source URL and a last-checked date.
3. Write plain English. No em dashes. No unsourced numbers.
4. Changes to permissions, governance or AGENTS.md need a maintainer review.
5. Versioning: semantic versions in `VERSION`, every release noted in `CHANGELOG.md`.
6. Build commits use `build <builder>: [board-id] <specific change>` with a unique ID on the board item. Run `python3 tools/validate.py --commit-message /path/to/message` before the runner commits. Optional hook installation and existing-hook precautions are in `docs/BUILDER.md`. BUILD_LOG entries name the item and changed file paths.
7. Cite MWID files using checkout-relative paths. In Markdown, use links relative to the document. In structured registries, use the existing repository-relative `path` field. Hosted Actions runs and GitHub repository settings are service evidence. Historical BUILD_LOG entries are retained. Source [build board](BUILD_BOARD.md), checked 2026-11-23.
8. Run `python3 tests/check_structure.py` after staging and before committing. The check reads Git's index and rejects private paths outside the exact public README and template allowlist. Keep actual company records outside those templates. CI also runs the check. [Git index listing](https://git-scm.com/docs/git-ls-files), checked 2026-11-24 UTC.
