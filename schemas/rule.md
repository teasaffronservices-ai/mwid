# Rule files in rules/india/

Every rule block: `rule:`, `applies_to:`, `value:`, `source:` (government URL), `checked:` (YYYY-MM-DD), `next_check:` (YYYY-MM-DD). CI warns when `next_check` has passed and fails when a rule has no source.

Rule names are unique across all YAML files under `rules/`. The validator compares Unicode-normalised names without case or whitespace differences. A duplicate fails even when its value is identical: keep one canonical block and point every consumer to it. Different names for the same legal regime still require human review. Policy: BUILD_BOARD.md [duplicate-consumer-rules], checked 2026-11-22.
