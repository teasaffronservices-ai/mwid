# Founder Office holiday repair

Checked 2026-11-22. Scope: BUILD_BOARD.md [founder-office-holidays] reopening.

## Retrieved official evidence

- https://www.rbi.org.in/Scripts/HolidayMatrixDisplay.aspx : readable current November 2026 matrix, regional office/month/year controls, Negotiable Instruments Act category and weekend note. The Bengaluru-filtered alternative https://www.rbi.org.in/scripts/HolidayMatrixDisplay.aspx?regoff=Bengaluru was also fetched and readable. These are current page results, not a permanent holiday cache.
- https://gstkarnataka.gov.in/media/pdf/notifications/public-notices/2025-12-31_Holiday_List_for_the_year_2026_20251231_120602.pdf : readable two-page central-government-office list for Karnataka; distinguishes general and restricted holidays. Not a Karnataka state-office or bank calendar.
- https://maharashtra.gov.in/site/Upload/pdf/Public-Holiday-2026.pdf : readable state government notification, including public holidays and bank-only scope. Not evidence for Karnataka dates.
- The DoPT holidays landing page and Karnataka Government Holidays landing page failed in the web retrieval tool. The official Karnataka central-office PDF and Maharashtra state PDF above supplied readable alternatives. No Karnataka state-office date is asserted by this repair. At execution, obtain the actual state's current notification and amendments before confirming an affected date.
- https://cag.gov.in/ag2/karnataka/en/page-ag2-karnataka-list-of-holidays : readable index mentions a 2026 central-office list, but exposed no usable state-list document. Not used to verify dates. Private commercial mirrors were search leads only, not rule evidence.

## Authored fixture walkthroughs

These are manual reasoning walkthroughs against the saved public fixtures, not model runs or live calendar/payment execution. No actual holiday date, cutoff or statutory extension is invented.

| Fixture | Request | Followed workflow and result |
|---|---|---|
| food-d2c | Supplier payment and dispatch near a possible holiday | Calendar obtains full date, fixture jurisdiction and bank region; checks RBI and state notice; Finance owns proposed earlier payment date, Operations owns carrier confirmation. Original deadline retained. Founder unavailable means approval pending. |
| service-freelancer | Filing due on an office holiday, move it? | Office closure is kept separate from statutory deadline. Tax must retrieve governing extension evidence; calendar action date remains unconfirmed pending Tax response. No automatic shift. |
| marketplace-reseller | Is the 25th a bank holiday in Karnataka, pay early? | Missing month/year, city and channel block a yes/no answer. Ask for those facts, fetch matching RBI filters and current state notice, then send proposed earlier date to Finance. No payment authorised. |

Conflicting notice/calendar evidence is retained with its scopes and amendment dates; missing retrieval holds date confirmation. A digital payment channel is checked separately from branch closure. Founder Growth uses the same workflow before moving working blocks and preserves planned versus observed time. Chief of Staff carries original and confirmed action dates into reports.

Saved cases remain marked not_run because no LLM was invoked. Agent statuses are playbook. No purchase, filing, send, deletion, publication, commit or push performed.
