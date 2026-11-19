# Private founder decisions

Copy to a missing private founder/decisions.md. This public template has no decisions. Sources and checked dates: founder/templates/README.md. Decisions are append-only records; a correction creates a new record referring to the earlier id. A supersession takes effect only when the replacement is confirmed. Never delete history to resolve a conflict.

## Record contract

Append a Markdown heading containing a unique local id, then these labelled fields:

- recorded_at: actual timestamp with timezone
- status: proposed, confirmed, rejected or superseded
- scope: business, channels, affected field paths and action boundaries
- question: exact issue requiring a choice
- options_and_evidence: considered choices, private source references, checked dates and uncertainty
- decision: selected choice, or null while proposed
- rationale: reason supplied by the founder, or explicitly unknown
- confirmation: private reference to the founder's exact answer and its date, or null
- effective_at: confirmed effective time with timezone, or null
- supersedes: earlier decision id, or null
- snapshot: restore point reference before the related change, or null if not yet changed
- affected_files: private paths updated, or an empty list
- follow_up: unresolved dependencies, owner and founder-agreed due date if any

No automatic deadline or inferred approval. Proposed and rejected entries never grant authority. Existing permissions still apply to confirmed entries. An exact outward-action yes must identify the action, recipient or destination, content or amount, and scope; recording general preferences is not that yes. Never store raw secrets, identity documents or unnecessary personal details.

## Entries

No entries recorded. Start a new record only when an actual decision is proposed or made. Synthetic examples belong in tests, never in active history.
