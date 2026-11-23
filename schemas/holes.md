# Verification-hole register

Local build policy from BUILD_BOARD.md [verification-holes], checked 2026-11-22.
HOLES.md contains one fenced JSON list. Each record requires nonempty `id`,
`status`, `files`, `gap`, `owner`, `checked`, `source`, `alternative`, `result`,
`evidence`, `close_when` and `hold` fields. IDs are unique lowercase slugs.
Status is `open` or `resolved`; resolved records also require `resolution`.
Files and evidence are nonempty lists of existing paths inside the checkout.
Source and distinct alternative must use HTTPS and government .gov.in or .nic.in
hosts. Checked is an ISO date, never a future date. It records the queue audit,
not a new legal verification date. Results must distinguish HTTP transport,
indexed excerpts, readable content and remaining scope limits.

Desk Markdown uses `Verification hole: <id>` to link an affected file to its
record. The validator counts open records and rejects malformed records,
unregistered markers and selected unregistered source-failure wording. This is
not semantic proof that every source gap was found. An open tracked hole does
not fail CI; the affected conclusion stays held under its desk workflow.

For repository controls, set `scope: repository-control`. These records use
official GitHub HTTPS evidence from api.github.com and docs.github.com.
Statutory records retain the government domain requirement. Source for this
scope is the [no-force-push review](https://github.com/teasaffronservices-ai/mwid/blob/build/BUILD_BOARD.md),
checked 2026-11-23.
