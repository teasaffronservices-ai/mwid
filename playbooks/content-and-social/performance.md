# Performance

## Purpose

Measure content outcomes and feed repeatable observations into the next planning cycle.

## Inputs

Use authorised exports keyed by post ID, publish time, platform, format, language, region, paid status and reporting window. Keep the platform definition URL, checked date and export timestamp.

## Steps

- Daily, record reach, retention, saves, shares and follows at a consistent time since publish for comparable posts. Preserve reach and views as distinct fields. For retention, record the denominator and measurement point or platform definition. Attribute follows only where the source links them to the post. Mark missing metrics unavailable and reserve zero for a measured zero.
- Reconcile duplicate records by platform and post ID. If exports disagree, preserve both and verify date range, post age, attribution window, paid inclusion and account. Record any unresolved discrepancy and exclude it from comparisons that depend on it.
- Weekly, compare like formats and objectives across similar post ages, separating paid and organic observations. Describe what differed, evidence coverage and plausible competing explanations. Draft a repeatable next test with one variable, outcome and stopping condition. Record the pattern in desk memory and route proposed shared playbook changes through the MWID automation ladder and governance workflow.
- Monthly, reconcile per-platform totals against official exports and list performance drivers, misses, evidence gaps and actions with owners. Avoid summing reach into a unique audience across posts or platforms without deduplicated audience evidence. If no data exists, deliver the measurement plan and missing access owner. Queue paid experiments or outward reporting for founder approval, and keep them pending if the founder is unavailable.

## Good output

Synthetic: A paid reel and organic reel have different measurement windows. Report each with its own denominator and propose a matched organic comparison before crediting the opening hook.

## Bad output

Total platform reach as unique people, treat unavailable saves as zero and raise ad spend because views increased.

## India specifics

Set monthly boundaries in the founder's reporting timezone, using Asia/Kolkata for India-time reports. Preserve source timestamps when translating report periods. Compare by language and state only when the export supports those segments and coverage permits a meaningful comparison.

## What to log

Record post IDs, metric definitions, denominators, export dates, revisions, test hypotheses and approval IDs. Keep raw account data private.

## Escalate to founder when

Conflicts would change a recommendation, a model or report would require unauthorised data, or action requires paid budget, publication or changes to a governed workflow.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-19)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-19)
- MWID automation ladder: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/automation_ladder.md (checked 2026-11-19)
- Time Zone Database Asia data: https://raw.githubusercontent.com/eggert/tz/main/asia (checked 2026-11-19)
