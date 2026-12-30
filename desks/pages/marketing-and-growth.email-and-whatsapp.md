<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# marketing-and-growth.email-and-whatsapp

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. The questions: [ask the founder first](founder.md).

## Welcome, abandoned-cart and win-back flows

Records needed:

- contacts: id, contact, channel, consent, consent_date, consent_proof, opted_out, last_sent

Steps:

1. Draw who enters, what they get and when it stops
2. Stop at once after a purchase, reply or opt-out
3. Limit how many messages 1 person gets
4. Test with your own number and a wrong path
5. Keep it off until the founder says yes

Result columns: flow, step, wait, message, stop_when, consent_ok

## Broadcasts and newsletters

Records needed:

- contacts: id, contact, channel, consent, consent_date, consent_proof, opted_out, last_sent

Steps:

1. Choose 1 group and 1 goal
2. Send only to contacts that code marks may send
3. Check names, links, price and end date
4. Check sender and template approval
5. Send a test, then ask for the founder's yes

Result columns: group, count, message, link_ok, opt_out_ok, send_at

## List hygiene and consent records

Records needed:

- contacts: id, contact, channel, consent, consent_date, consent_proof, opted_out, last_sent

Steps:

1. Let code find repeats, opt-outs and missing consent
2. Join repeats only after comparing
3. Stop messages where proof is missing
4. Keep the opt-out record

Result columns: contact, action, reason
