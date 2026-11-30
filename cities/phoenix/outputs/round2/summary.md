# Phoenix, AZ: construction from a land value tax shift

**Cost channel: about 117 extra units per year** (range 0–149 across hard costs ±15%).

Evidence ceiling: 3,265 units/year (does not bind).

## Newly feasible units

| Case | Newly feasible units | Units per year |
| --- | --- | --- |
| hard costs -15% | 1,489 | 148.9 |
| base costs | 1,171 | 117.1 |
| hard costs +15% | 0 | 0.0 |

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 19,464 |
| no_zone | 59 |
| zone_not_in_rules | 55,321 |
| no_by_right_multifamily | 341,698 |
| exempt | 3,621 |
| condo | 41,851 |
| recent_construction | 8,578 |
| no_lot_area | 0 |
| no_land_value | 0 |
| no_fit | 14,671 |
| not_underbuilt | 40,811 |

## Rents and parking (candidate parcels)

- Rent: 92% priced from block-group rents, the rest at the city rent; median $1,368 per unit per month.
- Parking: 100% of candidates' best projects need parking; 19,406 park on the surface ($10,000/space), 58 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

16,220 vacant or underused parcels sit in zones that allow housing (10,317 vacant). The reform raises the tax on 16,220 of them, by a median 0.71% of land value per year.

## Taxes (per $1,000 of value)

- Current: 6.84; reform: land 15.31, buildings 3.83
- Cap: none
- Rates by class: 1 8.06, 2 5.75, 3 4.37, 4 4.83, 5 6.05, 6 2.47
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 6.84 | UNREVIEWED: Maricopa County '2026 Tax Rates' by tax area code (maricopa.gov/DocumentCenter/View/123385, non-residential primary rate, which per its footnote includes county, community college, city, school, education equalization, special health care and EVIT/WESTMEC, plus the secondary rate for bonds, overrides and special districts) applied to AssessedLPV/FCV of 5+ unit apartments built 2016-2025 (Maricopa Assessor Secured Master, TY2027): median 8.446 per $1,000 FCV; times median FCV/sale price 0.81 (Phoenix single-family sales 2025-2026, same file) = 6.84 per $1,000 market value. All overlapping levies are in the tax-area rate; no cap applies to class 4 (the 1% primary cap is for owner-occupied class 3 only). LVTShift's phoenix model uses the city primary levy only (1.2658 per $100 assessed), about 10% of the bill. Computed in model.ipynb. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/phoenix/model.ipynb, LAND_IMPROVEMENT_RATIO = 4.0 (4:1 split rate, revenue neutral). LVTShift splits only the city primary levy; LVTBuild splits the full rate above. |
| rent_per_unit_month | 1,725 | UNREVIEWED: Zillow ZORI all homes, Phoenix city (City_zori_uc_sfrcondomfr_sm_month.csv, files.zillowstatic.com/research/public_csvs/zori/), October 2026 (latest month): $1,568, x 1.10 new-construction premium (Census SOMA Q4 2025 national median asking rent for newly completed apartments $2,034 / US ZORI all homes Q4 2025 $1,856; data/defaults/fix_round_research.md section 4) = $1,725. Round 1 used ACS 2020-2024 B25111 built 2020+ ($2,105, includes gross-rent utilities and subsidized units). |
| wage_index | 0.9362 | UNREVIEWED: Fallback only; cost_index below replaces wage scaling. BLS OEWS May 2025 annual mean wage, SOC 47-0000: Phoenix-Mesa-Chandler MSA (38060) $61,190 / U.S. $65,360 = 0.9362 (BLS API series OEUM003806000000047000004 and OEUN000000000000047000004). |
| union_factor | 1 | UNREVIEWED: Arizona has no state prevailing wage law; none assumed for private market-rate housing |
| cap_rate | 0.06 | UNREVIEWED: Northmarq Market Insights Q3 2026 Phoenix multifamily: 'Cap rates have averaged approximately 6% in transactions that have closed in 2026' (northmarq.com/sites/default/files/docs/NMMarketInsights-Q32026-Phoenix.pdf). Northmarq Q1 2026 put Class A near 5.0%. Feasibility threshold = cap rate + 1 point = 7.0% (shared default spread). |
| housing_units | 6.531e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Phoenix city, AZ (place 0455000), from Census summary file acsdt5y2024-b25001.dat (2024 1-year: 678,852). |

Sliders: θ = 0.5, feasibility threshold = 7.0% return on cost.
