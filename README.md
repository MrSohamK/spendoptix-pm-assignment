# SpendOptix | Inventory trust audit
Soham Kamble

## Files
- [SpendOptix_Assignment_Soham_Kamble.pdf](SpendOptix_Assignment_Soham_Kamble.pdf): final two-page response covering the three tasks. Start here.
- `inventory_clean.csv`: all 16 source rows, original columns, cleaned labels, flags and unresolved planning fields.
- `inventory_audit.xlsx`: filterable Inventory, Issue Log, Audience QA and References sheets. Audience totals are formulas.
- `audience_source.csv`: separate tv9hindi.com audience sample for the script (not part of the 16 inventory records).
- `references.csv`: public evidence, access results, limitations and verification dates.
- `qa_inventory.py`: read-only Python 3 checks; no external packages.
- `qa_flags.csv`: output from running the script on the supplied sample.

## How to use
Open the workbook, filter `planning_status` and `issue_ids`, and inspect the original columns beside the cleaned columns. `Review` means potentially usable after validation; `Hold` means suppress from activation until the relevant supply issue is resolved. Neither means a deal has been activated. Blank operational fields mean missing, not zero. Public evidence status is separate from readiness. No row has verified deal eligibility.

```sh
python qa_inventory.py --out qa_flags.csv
```
Or specify alternate input files: `python qa_inventory.py inventory_clean.csv audience_source.csv --out qa_flags.csv`. Flags identify items for review; repeated floors or a shared property label do not prove an error. The script checks basic schema values, positive finite numbers, preserved reach/CPM, label consistency, likely same properties, repeated source values/floors, audience percentage totals and unmatched audience properties. It does not fetch public sources or validate a commercial deal.

## Cleaning assumptions
- All 16 records are retained; original site/app, platform, environment, media, reach, floor and language are preserved (row 13 retains the PDF's wrapped line break and plus sign). No reach or CPM is recalculated. Reach is reported in millions; floor is reported in INR per thousand impressions, not a clearing price. No geographic scope or period is inferred from the brief.
- Publisher group and content category are provisional labels, not legal ownership or deal identities. Web/mWeb is a mixed surface; App alone does not prove mobile. Mobile OTT is a source label: mobile device is inferred for rows 1 and 13. CTV app describes the likely surface; the actual app ID is not known. OTT belongs to streaming content/service classification, not device.
- Way2News rows 12/13 are potential shared app inventory, not confirmed duplicates; video vs display may be different placements. JioHotstar mobile/CTV, Bhaskar web/app and NDTV domains/app remain separate. Facebook and WhatsApp share a publisher group but are distinct properties. No reach sums across rows are recommended.
- Corrected ndtv.in primary content language to Hindi based on the live publisher site. Other reported languages remain provisional; remove the stray + and normalise separators only. Way2News supports more content languages, but these are not added to a deal's reported language subset. Multilingual is represented as unspecified until an explicit list is supplied. Content language does not prove audience language or targeting.
- For row 13, mobile app is supported by app listings, but the exact OS/bundle and video ad format remain unknown. Row 5 is held because current Netflix India ad-plan availability is not supported by official evidence. Row 4 receives a contextual public check only; it is not one of the three full verifications. Facebook and Roblox are precautionary holds, not claims of no advertising.
- Audience percentages are preserved. Gender and age total 100%; income totals 101% (possibly rounding). tv9hindi.com is absent from the inventory export. Its reach of 18M cannot be transferred to ndtv.in or any other row. No cross-segment reach is estimated.
- All rows lack a source-feed timestamp, seller/deal IDs, market, device split where relevant, and comparable measurement definitions. Confirm with ad operations and partner feeds before activation.

## Research and AI use
Public web sources were opened and inspected using ChatGPT on 12 Dec 2026. The references record evidence separately from limitations; the Way2News app-ads.txt attempts did not return usable content. No active deal, supplied CPM or supplied reach was independently validated. ChatGPT assisted with extraction, audit reasoning, research, coding, formatting and QA. This is an AI-assisted desk analysis, not publisher outreach or manual campaign testing.
