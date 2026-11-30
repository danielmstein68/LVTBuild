# Phoenix, AZ: construction from a land value tax shift

**Cost channel: about 169 extra units per year** (range 156–1,115 across hard costs ±15%).

Evidence ceiling: 3,265 units/year (does not bind).

## Newly feasible units

| Case | Newly feasible units | Units per year |
| --- | --- | --- |
| hard costs -15% | 11,147 | 1,114.7 |
| base costs | 1,689 | 168.9 |
| hard costs +15% | 1,555 | 155.5 |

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

- Rent: 92% priced from block-group rents, the rest at the city rent; median $1,552 per unit per month.
- Parking: 100% of candidates' best projects need parking; 19,442 park on the surface ($10,000/space), 22 in structures ($33,300/space).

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
| assessed_to_cost | 0.8 | UNREVIEWED: Measured in model.ipynb: Maricopa Assessor Apartment Master, economic units in Phoenix with 5+ units built 2016-2023 (2024-2025 left out as possibly part-assessed), not in HUD's LIHTC database: median improvement FCV per unit / 0.810 (FCV / sale price) = about $226,000 market value per unit, divided by the model's wood-frame development cost per unit (800 / 0.82 sq ft x $225 x 0.951 HUD walk-up index x 1.35 soft costs = $281,800) = 0.80. The tax rate above is per $1,000 of market value, so the assessed side is in market terms too. |
| abatement_share | 0 | UNREVIEWED: Phoenix has no routine abatement for new market-rate apartments. The one tool used downtown (GPLET, A.R.S. 42-6201 ff.) moves title to the city, so those parcels show as government-owned and exempt (PUC 90-99) and are left out of the backtest as exempt. |
| rent_per_unit_month | 1,725 | UNREVIEWED: Zillow ZORI all homes, Phoenix city (City_zori_uc_sfrcondomfr_sm_month.csv, files.zillowstatic.com/research/public_csvs/zori/), October 2026 (latest month): $1,568, x 1.10 new-construction premium (Census SOMA Q4 2025 national median asking rent for newly completed apartments $2,034 / US ZORI all homes Q4 2025 $1,856; data/defaults/fix_round_research.md section 4) = $1,725. Round 1 used ACS 2020-2024 B25111 built 2020+ ($2,105, includes gross-rent utilities and subsidized units). |
| cost_index | 0.951 | UNREVIEWED: HUD 2024 Total Development Cost limits, Phoenix locality, walk-up 2-BR Housing Construction Cost $151,701 / median of 388 localities $159,532 = 0.951 (data/defaults/hud_cost_index.csv, HUD TDC file p.38). Used for wood frame. |
| cost_index_elevator | 0.94 | UNREVIEWED: HUD 2024 Total Development Cost limits, Phoenix locality, elevator 2-BR HCC $177,142 / 388-locality median $188,497 = 0.940 (data/defaults/hud_cost_index.csv, p.38). Used for podium and concrete. |
| union_factor | 1 | UNREVIEWED: Arizona has no state prevailing wage law; none assumed for private market-rate housing |
| cap_rate | 0.05 | UNREVIEWED: Northmarq Market Insights Q1 2026 Phoenix multifamily: 'Class A cap rates averaged about 5.0%' (Class C 6.5%-7.0%) (northmarq.com/sites/default/files/docs/NMMarketInsights-Q12026-Phoenix.pdf), the latest Northmarq Phoenix report with a Class A figure. Round 2 used the all-class 2026 average of about 6% (Northmarq Q3 2026, which notes cap rates trending higher and older vintages selling more). Feasibility threshold = cap rate + 1 point = 6.0% (shared default spread). |
| housing_units | 6.531e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Phoenix city, AZ (place 0455000), from Census summary file acsdt5y2024-b25001.dat (2024 1-year: 678,852). |

Sliders: θ = 0.5, feasibility threshold = 6.0% return on cost.
