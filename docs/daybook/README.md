# Check rupee exports locally

Start with [food sales](food-d2c.csv), [marketplace payout](marketplace-reseller.csv) or [freelance billing](service-freelancer.csv). All examples are invented. From the project root run this example.

```sh
python3 tools/daybook.py --file docs/daybook/marketplace-reseller.csv --model marketplace-reseller
```

The sample payout is ₹3,000 gross less ₹300 returns and ₹150 fees. Compare ₹2,550 expected with ₹2,500 reported and ₹2,500 posted. This is one ₹50 discrepancy. Never sum the two comparisons. Verify the source before taking action.

## Use your own records

Copy the [blank template](blank.csv) outside Git and shared folders. Save a UTF-8 comma-separated file. Keep all column headings exactly once. Map the columns from your existing export first. This importer cannot infer arbitrary bank or payment app layouts. Keep references as text to preserve leading zeros. Do not include names, phone numbers or bank credentials. Use consistent anonymous IDs.

- Supply id, type, date and status. Use DD/MM/YYYY or YYYY-MM-DD. Use one unique record ID per row and simple letters, digits, dots, hyphens or underscores. Credit reference comparison ignores case.
- Money is in rupees with at most two decimals. A comma inside a value needs CSV quotes. Do not enter paise, negative amounts or formulas.
- An order uses amount and fulfilled status. An invoice uses amount, issued status, link_type order and the corresponding link_id. Enter taxable and tax together if available. Missing tax details remain an exception even when amounts match.
- A settlement uses gross, refund, fee, withholding and bank (the payout shown by the marketplace). Enter explicit zeros when supported by evidence. Use verified only after checking adjustments.
- Enter a posted upi or bank credit with its own amount, stable reference, link_type invoice and matching link_id. For marketplace deposits use bank and link_type settlement. A screenshot or pending transfer is insufficient. Never enter the same transfer twice. Split payments require manual review.
- Use return with an order link for physical returns or service rework. Use project with disputed status for unresolved scope.

Choose food-d2c, marketplace-reseller or service-freelancer for --model. Add --save followed by a new private .md path for a separate approval before writing. Declining the initial read stops the run. The tool cannot verify that a statement is genuine, send reminders, release goods or initiate payments.
