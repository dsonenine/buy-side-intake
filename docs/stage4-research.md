# Stage 4 research

Read date: 2026-12-31. Dataset version: v2.

The public set is synthetic. Live pages were read for listing structure and screening fields. Marketplace copies illustrate fields. They are not inventory.

Search result counts below are Parallel hits returned on 2026-12-31. They are not a market census.

## Method

1. Sector searches across the Stage 7 ICP slices and the founder verticals: HVAC and facilities, clinics, industrial and aftermarket, franchise and QSR, metals and mining, oilfield services, B2B recurring, fleet.
2. One high-effort Parallel research pass on listing fields versus registry signals.
3. Page reads of a lower-middle-market teaser template, a commercial mechanical listing, a dental listing, and a CNC fabrication listing.

| Pass | Search id or response | Hits returned |
|---|---|---|
| HVAC and facilities | `search_894aa21d9e8296a40b2d015ae9417e7c` | 10 |
| Clinics | `search_38ea9d34700be00ded254938cc7b0833` | 10 |
| Industrial and aftermarket | `search_ffc5f70127777d67620d9c72842779a4` | 10 |
| Franchise and QSR | `search_076de9c83df01ffaca78429cc08e85ff` | 10 |
| Metals, mining, oilfield | `search_e27e4e0e2630aeef381d662a04467101` | 11 |
| B2B recurring and MSP | `search_1fd9aa191c62516036e6b5bbace0545c` | 10 |
| Teaser section structure | `search_1f28149185f27b17a6fc772a60ef6225` | 10 |
| Listing-field research | `resp_f2640376-6cb5-48f9-acb9-f8d9e08cc353` | cited synthesis |

## What a scrape actually prints

A buy-side reader screens four questions: thesis, size, growth, concentration. A teaser that answers those four converts to NDA. Sources: LockRoom teaser template, 2026-04-30; Alden Advisors, 2026-11-20; Deeluge boutique sell-side guide, 2026-11-30.

Blind-profile sections that recur:

| Section | Fields |
|---|---|
| Header | Project code, sector, region, ownership, confidentiality |
| Overview | What the firm does, for whom, since when |
| Highlights | Three to five quantified screening facts |
| Customers | Concentration, contract or recall pattern, anonymized |
| Financials | Claimed revenue and earnings, period labeled, prior year when printed |
| Transaction | Sale type, reason, transition |
| Process | NDA, then CIM |

A blank earnings line is not zero. SDE is not free cash flow. Claimed figures stay claimed until a completed-period record.

## Sector matrix

| ICP slice | Listing path | Screening fields observed | Pack result |
|---|---|---|---|
| Commercial HVAC and facilities | Boutique broker page, direct intake | Commercial versus residential mix, PM agreements, service share, customer concentration, license holder | `fits` / `services` when the buyer is a business and revenue renews under contract. Consumer home services is a hard exclusion. |
| Dental, veterinary, outpatient | Specialty broker page | Collections, hygiene recall, payer mix, operatories, associate coverage | `fits` / `health` when payer mix is private-pay or commercial. Missing payer mix is `needs_your_read`. Hospital systems and drug developers are exclusions. |
| Industrial, aftermarket, specialty manufacturing | Boutique broker page | End markets, repeat parts or rebuilds, concentration, plant, backlog | `fits` / `lmm` when customers return for parts, service, or replenishment. Job-shop project work without a repeating base is a miss. |
| Franchise and QSR | Specialty broker, franchisor resale | Unit count, brand when already public, AUV, franchisor approval | `no_fund_yet`. None of the three funds cover franchise QSR. |
| Aluminum processing, gold mining, oilfield services | Broker page, resource listing | Capacity, permits, fleet, MSA book, commodity exposure | `no_fund_yet` unless the firm is an industrial aftermarket operator sold to plants. |
| B2B compliance, MSP, facilities contracts | Boutique broker page | Recurring share, MSA term, retention, client count | `fits` / `services` when the buyer is another company and contracts renew. |
| Fleet and trucking | Specialty broker page | Lanes, tractor count, driver model, customer concentration | `no_fund_yet` unless the work is contracted facilities or industrial service. |
| Consumer retail, staffing marketplace, project construction | Broker page | Walk-in tickets, gig supply, project backlog | `not_a_fit` |

Registry rows stay off the grid. SBA, NPPES, contractor licenses, and FMCSA can enrich a listing. They never mint one.

## Authorship rule for v2

Each teaser is one blind arrival in the section order above. Company names, project codes, and brokers are invented. Figures are claimed decimals with no currency mark, so the money lint stays live. Labels follow [`label-rules.md`](label-rules.md). A name that encodes the label class is a defect.

## What this document does not claim

It does not claim a live listing count. It does not claim a real company is in the set. Search hits are not admitted deal flow.
