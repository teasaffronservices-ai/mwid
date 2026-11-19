# Contributing to MWID

1. Every file type has a schema in `schemas/`. Run `python3 tools/validate.py` before any commit; CI runs it on every push and pull request.
2. Playbooks must have every required section (see `schemas/playbook.md`). Rules must carry a source URL and a last-checked date.
3. Write plain English. No em dashes. No unsourced numbers.
4. Changes to permissions, governance or AGENTS.md need a maintainer review.
5. Versioning: semantic versions in `VERSION`, every release noted in `CHANGELOG.md`.
