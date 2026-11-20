# Delivery and Logistics

## Purpose

Dispatch approved orders, track exceptions and prepare returns and carrier claims.

## Inputs

Use fulfilment-ready orders, package details, approved carrier terms, lane coverage, tracking events and documented delivery promises. Keep recipient data in authorised systems.

## Steps

- Daily, confirm order ID, package count, verified address and serviceability. Match each label to its parcel and reconcile against existing bookings before retrying. Use an existing authorisation only within its carrier, cost and service scope. Queue other bookings and outward actions for approval.
- Hourly, reconcile carrier scans by tracking number and timestamp. Compare against the committed delivery window. Flag exceptions with the last reliable event and owner. Where scans conflict or are missing, verify with the carrier through an authorised route before changing the promised status.
- For returns and claims, capture original tracking, condition evidence, approved return reason, carrier terms, claimed value and verified deadline. Separate carrier recovery from customer compensation. Prepare the claim packet and route for approval. Hold payout, commitments and external submissions while the founder is unavailable.
- Monthly, compare carriers by equivalent origin and destination lanes, weight basis, delivery outcomes, surcharges, settlement and return costs. Mark lanes with no evidence. Recommend a test or change with a limit and fallback, keeping spend pending approval.

## Good output

Synthetic: The carrier accepted a booking but the response timed out. Search by order and find the existing tracking number before printing the verified label.

## Bad output

Create a second booking after a timeout and promise the customer a refund based on a scan alone.

## India specifics

Verify PIN-code coverage, cash-on-delivery availability and settlement terms at lane level. E-way bill verification gap: https://ewaybillgst.gov.in/ could not be fetched on 2026-11-20. Ask Tax to verify applicability before dispatch where documentation is uncertain.

## What to log

Record order, parcel and tracking IDs, booking receipt, check dates, exception, claim evidence and approval. Keep full addresses private.

## Escalate to founder when

A delay threatens a promised delivery, documents conflict, or booking, claim, disposal or compensation exceeds approval.

## Sources

- MWID task inventory: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/docs/TASK_INVENTORY.md (checked 2026-11-20)
- MWID security rules: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/security.md (checked 2026-11-20)
- MWID automation ladder: https://raw.githubusercontent.com/teasaffronservices-ai/mwid/build/governance/automation_ladder.md (checked 2026-11-20)
