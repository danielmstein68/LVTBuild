# Phoenix, AZ: construction from a land value tax shift

**Cost channel: about 0 extra units per year** (range 0–0 across hard costs ±15%).

Evidence ceiling: 3,265 units/year (does not bind).

## Newly feasible units

| Case | Newly feasible units | Units per year |
| --- | --- | --- |
| hard costs -15% | 3 | 0.3 |
| base costs | 0 | 0.0 |
| hard costs +15% | 0 | 0.0 |

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 6,155 |
| no_zone | 59 |
| zone_not_in_rules | 55,321 |
| no_by_right_multifamily | 341,698 |
| exempt | 3,621 |
| condo | 41,851 |
| recent_construction | 8,578 |
| no_lot_area | 0 |
| no_fit | 64,728 |
| not_underbuilt | 4,063 |

## Rents and parking (candidate parcels)

- Rent: 94% priced from block-group rents, the rest at the city rent; median $1,598 per unit per month.
- Parking: 100% face a parking minimum, priced as structured at $33,300 per space.

## Land release channel (descriptive, no unit estimate)

16,220 vacant or underused parcels sit in zones that allow housing (10,317 vacant). The reform raises the tax on 16,220 of them, by a median 0.89% of land value per year.

## Taxes (per $1,000 of value)

- Current: 6.84; reform: land 15.75, buildings 3.94
- Cap: none
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 6.84 | UNREVIEWED: Maricopa County '2026 Tax Rates' by tax area code (maricopa.gov/DocumentCenter/View/123385, non-residential primary rate, which per its footnote includes county, community college, city, school, education equalization, special health care and EVIT/WESTMEC, plus the secondary rate for bonds, overrides and special districts) applied to AssessedLPV/FCV of 5+ unit apartments built 2016-2025 (Maricopa Assessor Secured Master, TY2027): median 8.446 per $1,000 FCV; times median FCV/sale price 0.81 (Phoenix single-family sales 2025-2026, same file) = 6.84 per $1,000 market value. All overlapping levies are in the tax-area rate; no cap applies to class 4 (the 1% primary cap is for owner-occupied class 3 only). LVTShift's phoenix model uses the city primary levy only (1.2658 per $100 assessed), about 10% of the bill. Computed in model.ipynb. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/phoenix/model.ipynb, LAND_IMPROVEMENT_RATIO = 4.0 (4:1 split rate, revenue neutral). LVTShift splits only the city primary levy; LVTBuild splits the full rate above. |
| rent_per_unit_month | 2,105 | UNREVIEWED: ACS 2020-2024 5-year B25111_002 (median gross rent, built 2020 or later), Phoenix city, AZ (place 0455000): $2,105 (MOE +/-98). From the Census table-based summary file acsdt5y2024-b25111.dat (the Census API key in LVTShift's .env is rejected). The 2024 1-year value is $2,156. |
| wage_index | 0.9362 | UNREVIEWED: BLS OEWS May 2025 annual mean wage, SOC 47-0000: Phoenix-Mesa-Chandler MSA (38060) $61,190 / U.S. $65,360 = 0.9362 (BLS API series OEUM003806000000047000004 and OEUN000000000000047000004). |
| union_factor | 1 | UNREVIEWED: Arizona has no state prevailing wage law; none assumed for private market-rate housing |
| cap_rate | 0.06 | UNREVIEWED: Northmarq Market Insights Q3 2026 Phoenix multifamily: 'Cap rates have averaged approximately 6% in transactions that have closed in 2026' (northmarq.com/sites/default/files/docs/NMMarketInsights-Q32026-Phoenix.pdf). Northmarq Q1 2026 put Class A near 5.0%. |
| housing_units | 6.531e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Phoenix city, AZ (place 0455000), from Census summary file acsdt5y2024-b25001.dat (2024 1-year: 678,852). |

Sliders: θ = 0.5, feasibility threshold = 6.0% return on cost.
