# Rule files in rules/india/

Every rule block: `rule:`, `applies_to:`, `value:`, `source:` (government URL), `checked:` (YYYY-MM-DD), `next_check:` (YYYY-MM-DD). CI warns when `next_check` has passed and fails when a rule has no source.

Rule names are unique across all YAML files under `rules/`. The validator compares Unicode-normalised names without case or whitespace differences. A duplicate fails even when its value is identical: keep one canonical block and point every consumer to it. Different names for the same legal regime still require human review. Policy: BUILD_BOARD.md [duplicate-consumer-rules], checked 2026-11-22.

Source authority policy from [the build board](https://github.com/teasaffronservices-ai/mwid/blob/build/BUILD_BOARD.md), checked 2026-11-22. HTTPS sources default to primary. Use government .gov.in or .nic.in hosts or RBI's rbi.org.in domain. SEBI-hosted primary sources require `source_authority: sebi` and must be official issuances. The validator rejects the SEBI attachment directory for primary classifications. Domain checks establish provenance constraints. Review the issuer and operative text separately.

For secondary material, set `source_kind: secondary` and a nonempty `secondary_reason` explaining the publisher, the limited purpose, and what primary verification is needed. Secondary evidence may inform triage. Verify primary law before relying on it for a statutory conclusion. The prospectus fetch returned HTTP 403 on 2026-11-22. The existing checked date stays with the record, and state-by-state statutory verification remains open under [onboarding-state-gate](https://github.com/teasaffronservices-ai/mwid/blob/build/BUILD_BOARD.md).
