# Website and Apps

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](../../desks/pages/founder.md).

## Purpose

Prepare reviewable releases and detect failures in the journeys customers use.

## Inputs

Verification hole: consumer-amendment-full. See `HOLES.md` for owner, official alternative, evidence and closure condition.
Verification hole: privacy-act-commencement. See `HOLES.md` for owner, official alternative, evidence and closure condition.

Use approved product copy and assets, owned URLs, sandbox accounts, monitoring summaries, release history, and verified registrar and hosting records.

## Steps

- For a site, store or landing-page change, capture the intended journey, target environment, acceptance evidence and rollback version. Build and preview the change in staging. Check responsive layout, keyboard navigation, links, forms and checkout using synthetic data and a sandbox. Confirm the exact production revision and owner before requesting publication. After authorised release, repeat the agreed smoke checks and log the result.
- Daily, check approved endpoints and links and record availability, response time and test region. Compare performance on the same device and network profile against the approved baseline. Follow the synthetic browse-to-checkout path up to the sandbox confirmation. Keep real charges and customer messages out of probes. If observations conflict, retry the approved check and ask the service owner to confirm before declaring an incident.
- For a mobile app request, confirm the founder wants an app and define supported devices, release acceptance, listing copy, asset rights, permissions and privacy disclosures. Verify current requirements in the relevant store's official documentation and record URL and date. Prepare a test build and listing draft. Hold actual submission and publication for exact approval.
- During the yearly renewal review, reconcile domain, hosting and certificate owners, settings, expiry, quotes and notice dates using the providers' account records. Flag unverified dates and missing access. Prepare renewal or migration with a fallback and approved outage window. Hold payments, signatures, removal and live account changes while approval is pending, including when the founder is unavailable.

Before requesting a production release, complete this India privacy and consumer preflight. Placement choices below are MWID implementation policy; Legal approves the applicable text and lawful processing basis.

1. Inventory each data collection point: checkout, account creation, enquiry, newsletter, analytics and third-party scripts. Link `rules/india/privacy.yaml` by rule names "DPDP Act phased commencement" and "DPDP Rules phased commencement". Ask Legal to map each relevant provision and current commencement date. Rule 3's notice requirements follow the eighteen-month phase in Rule 1; do not describe every DPDP duty as already enforceable on 21 Nov 2026.
2. Stage a clear, standalone notice beside each collection point, before submission. Identify data items, specific purposes, services enabled, withdrawal route, rights and complaint route. Link the full approved privacy notice from forms and footer. Where consent is the approved basis, use affirmative, purpose-specific choices; keep optional marketing separate from checkout, with no preselected opt-in. Store notice version, purpose, action and timestamp privately. Test refusal, withdrawal and suppression using synthetic records. Legal decides other lawful uses rather than forcing blanket consent.
3. For an applicable e-commerce platform, display the grievance officer's name, designation and contact details prominently through an accessible grievance/contact page linked from footer and checkout. Also display legal entity name, geographic addresses, website and customer-care contacts. Obtain verified officer details; do not invent a person. Confirm Legal's entity-versus-marketplace-seller duties. Route the grievance workflow to Sales Support, preserving receipt time and the applicable acknowledgement/redress clocks.
4. Legal also schedules a review before 1 January 2027, when the 2026 e-commerce amendments commence (PIB, 10 September 2026). Prepare the amended complaint-copy workflow without presenting it as already mandatory today.
5. Test notice and grievance links on mobile, keyboard and the customer's selected language. Capture staging evidence and unresolved fields. A missing officer or failed withdrawal path blocks a release that depends on it. Public policy text and deployment still need founder approval.

## Good output

Synthetic: Checkout fails in staging for the confirmed test delivery region. The release stays pending. The incident note names the affected step, revision and next owner.

Synthetic privacy release: the food store adds a newsletter checkbox at checkout. Keep it unchecked and separate, show the purpose and notice link beside it, test checkout without subscribing and withdrawal after subscribing with synthetic records. The e-commerce grievance page identifies the verified officer. Missing officer contact stays a release blocker. Legal records commencement review before the founder approves publication.

## Bad output

Publish from an unreviewed preview, run a real charge to test checkout, and renew hosting from a link in an email.

## India specifics

Test India-facing journeys with representative serviceable and unserviceable PIN codes from the business, supported Indian-language content and configured payment methods. Keep actual transaction rules and fees tied to dated provider records.

## What to log

Record revision, environment, checked URLs and dates, probe results, renewal evidence, approval and rollback reference. Exclude credentials and customer records.

## Escalate to founder when

A live journey fails, a verified deadline is at risk, requirements conflict, or publication, spend, contract or production changes need approval.

## Sources

- MWID task inventory: `docs/TASK_INVENTORY.md` (local repository policy) (checked 2026-11-21)
- MWID security rules: `governance/security.md` (local repository policy) (checked 2026-11-21)
- MWID automation ladder: `governance/automation_ladder.md` (local repository policy) (checked 2026-11-21)
- DPDP Rules 2025, Rules 1 and 3, official alternative to Gazette fetch failure: https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf?v=20261116134407 (checked 2026-11-21)
- Consumer Protection E-Commerce Rules 2020, Rules 4(2) and 4(4), official alternative to timed-out consumeraffairs.nic.in PDF: https://consumeraffairs.gov.in/public/upload/files/E%20commerce%20rules_1732703966.pdf (checked 2026-11-21)
- MWID privacy commencement rules: `rules/india/privacy.yaml` (local rule registry, read 2026-11-21; re-fetch of its Gazette URLs timed out or returned 502, Rules verified using MeitY alternative above; Act commencement remains for Legal to recheck)
- PIB, e-commerce amendments and commencement: https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=2308759&lang=1&reg=3 (checked 2026-11-21)
