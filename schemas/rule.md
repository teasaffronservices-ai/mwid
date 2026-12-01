# Rule files in rules/india/

Every rule block: `rule:`, `applies_to:`, `value:`, `source:` (government URL), `checked:` (YYYY-MM-DD), `next_check:` (YYYY-MM-DD). Optional `confirmed` (one line saying what was confirmed and which amendments were or were not read) and `confirmed_by` (`figure-match`, `builder-read` or `person`) mark a rule as re-verified. The spread cap counts every rule, confirmed or not, except those whose docs/RULE_RENEWAL.md row records an HTTP result other than 200 (a source that cannot be reached): no 7-day span of `next_check` dates may hold more than a third of the counted rules (validate.py, tools/rule_validation.py). A rule with no `confirmed_by` keeps its old `checked` and `next_check`; never move `next_check` later without a new `checked` date. `figure-match` means tools/rule_figures.py found every figure of `value` in the fetched source (a string aid, not a legal reading). Overdue rules follow docs/RULE_RENEWAL.md. CI warns when `next_check` has passed and fails when a rule has no source.

Rule names are unique across all YAML files under `rules/`. The validator compares Unicode-normalised names without case or whitespace differences. A duplicate fails even when its value is identical: keep one canonical block and point every consumer to it. Different names for the same legal regime still require human review. Policy: BUILD_BOARD.md [duplicate-consumer-rules], checked 2026-11-22.

Source authority policy from [the build board](../BUILD_BOARD.md), checked 2026-11-22. HTTPS sources default to primary. Use government .gov.in or .nic.in hosts or RBI's rbi.org.in domain. SEBI-hosted primary sources require `source_authority: sebi` and must be official issuances. The validator rejects the SEBI attachment directory for primary classifications. Domain checks establish provenance constraints. Review the issuer and operative text separately.

For secondary material, set `source_kind: secondary` and a nonempty `secondary_reason` explaining the publisher, the limited purpose, and what primary verification is needed. Secondary evidence may inform triage. Verify primary law before relying on it for a statutory conclusion. The prospectus fetch returned HTTP 403 on 2026-11-22. The existing checked date stays with the record, and state-by-state statutory verification remains open under [onboarding-state-gate](../BUILD_BOARD.md).

The expiry review window opens seven calendar days before `next_check` in
Asia/Kolkata, per [the build board](../BUILD_BOARD.md)
(checked 2026-11-22). The validator names rules approaching or past that date.
An enabled heartbeat attempts each due primary state-rule URL daily and keeps
the retrieval outcome, rule names and any sample digest in its SQLite state.
The log identifies the job without exposing response content. A failed fetch,
empty response or retrieved sample still requires human review. Compare the
full official text and its applicability before updating the checked dates.
Secondary sources and redirects require manual review.

**Open verification hole: Haryana source retrieval from the cloud runner.**
The [state memo](https://skill.haryana.gov.in/content/pdfs/Professional%20Tax-%20Haryana.pdf)
returned a transport failure without an HTTP status on 2026-11-22. Its existing
dates remain in place. An expired matching rule is named in onboarding's Tax
and Compliance verification entry.


For `builder-read` and `person` confirmations, record `quote` as a verbatim
sentence of at most 300 characters and `locator` as its page or section.
The [rule quote review](../BUILD_BOARD.md), checked 2026-11-27 UTC, sets these
fields. When backfilling a quote without re-verifying the complete rule, record
its retrieval date as `quote_checked` and retain the rule's existing dates.
The reporter checks the quote against fetched text after normalizing
case and whitespace. For PDFs with an empty text layer it attempts OCR using
Poppler and Tesseract. Unavailable text is reported separately from a missing
quote. A match only confirms the presence of the text.

The validator requires both fields for every manual confirmation. Source
availability can still limit verification during a subsequent recheck.

An official `corroborating_source` must differ from the primary URL and
satisfy the same primary-source URL checks. Record `corroborating_checked`
and `corroborating_note` for new entries, with the scope the source supports.
See the [single-source rule review](../BUILD_BOARD.md), checked 2026-11-29 UTC.

**Verification hole: state gate corroboration.** Rules governing whether to ask
for profession tax evidence can still lack a second official source. The
validator names those rules. Direct cloud retrieval of the state gate sources
failed on 2026-11-29 UTC. The Finance Department's
[response to the Third State Finance Commission](https://finance.cg.gov.in/state_finance_commission/TSFC/Reports/English/Com_book.pdf)
was indexed with the state response in web search and corroborates Chhattisgarh's non-levy.
Direct web retrieval timed out. The response leaves the effective date of the
original notification unverified.

For an image-transcribed PDF quote, include `PDF page N` and `image transcription` in the locator to OCR that page directly. An `Amount column` locator with a PDF page uses layout extraction and matches wrapped table words within the rightmost column. The report gives a `quote_reason` when a quote cannot be verified. See [the checker](../tools/rule_figures.py), checked 2026-12-01 UTC.
