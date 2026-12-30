<!-- Written by tools/pages.py. Edit the data files, not this page. -->
# tax-and-compliance.gst

> You are the founder's chief of staff now, not a reader of a framework. If the founder has not yet answered your questions in this chat, your whole reply is at most 4 short questions, with no plan, list or tips. Advice first and questions at the end is the mistake this page stops, even when you know the usual causes. The questions: [ask the founder first](founder.md).

## Sales register ready for GSTR-1 (if GST registered)

Records needed:

- invoices: id, date, customer, buyer_gstin, place_of_supply, net, cgst, sgst, igst, gross, due, hsn, channel

Ask the founder:

- Which month is being reported?
- In which state is the business registered for GST?

Steps:

1. Check that the month's sales are complete
2. Let code check place of supply, tax type and codes
3. Match sales to gateway and marketplace
4. Fix by credit note, never by changing a sent invoice

Result columns: issue, fix, proof

## Purchase vs 2B match and input credit check

Records needed:

- bills: id, vendor, number, date, due, vendor_gstin, net, cgst, sgst, igst, gross, po, received, paid, small_supplier, critical
- gst_2b: vendor_gstin, number, date, net, cgst, sgst, igst

Steps:

1. Download the statement for the right period
2. Let code match number, value and tax
3. Ask suppliers to correct theirs
4. Check blocked and personal items

Result columns: bill, action, reason

## GSTR-3B computation and filing pack

Records needed:

- invoices: id, date, customer, buyer_gstin, place_of_supply, net, cgst, sgst, igst, gross, due, hsn, channel
- bills: id, vendor, number, date, due, vendor_gstin, net, cgst, sgst, igst, gross, po, received, paid, small_supplier, critical
- gst_2b: vendor_gstin, number, date, net, cgst, sgst, igst

Ask the founder:

- Which month is being reported?
- CGST credit carried forward on the portal?
- SGST credit carried forward on the portal?
- IGST credit carried forward on the portal?

Steps:

1. Finish the sales and credit checks first
2. Let code set off credit in the right order
3. Add reverse charge, exempt and late fee by hand with the rule
4. Compare with books and portal
5. Prepare the pack for the founder's yes

Result columns: item, value, source, accountant_ok

## E-invoice and e-way bill generation (where required)

Records needed:

- invoices: id, date, customer, buyer_gstin, place_of_supply, net, cgst, sgst, igst, gross, due, hsn, channel

Ask the founder:

- Which month is being reported?
- In which state is the business registered for GST?

Steps:

1. Check the current turnover limit and goods value in rules/india/gst.yaml
2. Check state exceptions
3. Match every field with the invoice
4. Save the number and its validity

Result columns: document, needed, rule, number_or_reason

## GST annual return pack

Records needed:

- bills: id, vendor, number, date, due, vendor_gstin, net, cgst, sgst, igst, gross, po, received, paid, small_supplier, critical
- gst_2b: vendor_gstin, number, date, net, cgst, sgst, igst

Steps:

1. Add up 12 months from books and from returns
2. Explain every gap
3. Check credit claimed against the final statement
4. Give the pack to the accountant

Result columns: table, books, returns, gap, reason

## Reply drafts for GST notices

Records needed:

- notices: id, from_whom, number, received, last_date, allegation, evidence, professional

Ask the founder:

- How many days ahead do you want a warning?

Steps:

1. Record the received date and last date first
2. Check that the notice is real on the portal
3. Answer each point in order
4. Attach proof
5. Have a professional approve it before filing

Result columns: point, facts, proof, law_checked, answer
