# Website and Apps

## Purpose

Prepare reviewable releases and detect failures in the journeys customers use.

## Inputs

Use approved product copy and assets, owned URLs, sandbox accounts, monitoring summaries, release history, and verified registrar and hosting records.

## Steps

- For a site, store or landing-page change, capture the intended journey, target environment, acceptance evidence and rollback version. Build and preview the change in staging. Check responsive layout, keyboard navigation, links, forms and checkout using synthetic data and a sandbox. Confirm the exact production revision and owner before requesting publication. After authorised release, repeat the agreed smoke checks and log the result.
- Daily, check approved endpoints and links and record availability, response time and test region. Compare performance on the same device and network profile against the approved baseline. Follow the synthetic browse-to-checkout path up to the sandbox confirmation. Keep real charges and customer messages out of probes. If observations conflict, retry the approved check and ask the service owner to confirm before declaring an incident.
- For a mobile app request, confirm the founder wants an app and define supported devices, release acceptance, listing copy, asset rights, permissions and privacy disclosures. Verify current requirements in the relevant store's official documentation and record URL and date. Prepare a test build and listing draft. Hold actual submission and publication for exact approval.
- During the yearly renewal review, reconcile domain, hosting and certificate owners, settings, expiry, quotes and notice dates using the providers' account records. Flag unverified dates and missing access. Prepare renewal or migration with a fallback and approved outage window. Hold payments, signatures, removal and live account changes while approval is pending, including when the founder is unavailable.

## Good output

Synthetic: Checkout fails in staging for the confirmed test delivery region. The release stays pending. The incident note names the affected step, revision and next owner.

## Bad output

Publish from an unreviewed preview, run a real charge to test checkout, and renew hosting from a link in an email.

## India specifics

Test India-facing journeys with representative serviceable and unserviceable PIN codes from the business, supported Indian-language content and configured payment methods. Keep actual transaction rules and fees tied to dated provider records.

## What to log

Record revision, environment, checked URLs and dates, probe results, renewal evidence, approval and rollback reference. Exclude credentials and customer records.

## Escalate to founder when

A live journey fails, a verified deadline is at risk, requirements conflict, or publication, spend, contract or production changes need approval.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID automation ladder: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/automation_ladder.md (checked 2026-11-20)
