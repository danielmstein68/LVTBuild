# Fort Collins, CO: construction from a land value tax shift

**Cost channel: about 7 extra units per year** (range 0–14 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 130 units/year (does not bind).

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 435 units a year. The headline is how much the reform raises those chances, times the units.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 222,282 | 930 | 9.1 | 9.1 |
| base costs | 151,608 | 7,703 | 7.0 | 7.0 |
| hard costs +15% | 64,117 | 3,093 | 5.8 | 5.8 |
| conversion slope -1 s.e. | 151,608 | 7,703 | 0.2 | 0.2 |
| conversion slope +1 s.e. | 151,608 | 7,703 | 14.0 | 14.0 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 435, of which 435 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 100% in zones the model covers
- Largest recent project: 406 units (measured); no model project is larger
- New buildings assessed at 0.82 x development cost (measured, 28 projects)
- Rent level: 0.92 x the Zillow-based new-build rent ($2,107 -> $1,928), so that 50% of 32 recent market-rate projects, re-run as vacant lots, pencil today
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 3 not housing, 3 exempt, 1 subsidized

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 5,016 |
| no_zone | 0 |
| zone_not_in_rules | 0 |
| no_by_right_multifamily | 32,113 |
| exempt | 787 |
| subsidized | 213 |
| not_housing | 70 |
| condo | 7,531 |
| recent_construction | 5,718 |
| no_lot_area | 0 |
| no_land_value | 3 |
| no_fit | 2,912 |
| not_underbuilt | 6,330 |

## Rents and parking (candidate parcels)

- Rent: 99% by ZIP-code rent (Zillow ZORI), 1% by the city rent; median $1,934 per unit per month.
- Parking: 0% of candidates' best projects need parking; 0 park on the surface ($10,000/space), 0 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

2,779 vacant or underused parcels sit in zones that allow housing (2,390 vacant). The reform raises the tax on 2,779 of them, by a median 1.63% of land value per year.

## Taxes (per $1,000 of value)

- Current: 6.44; reform: land 10.79, buildings 5.39
- Cap: none
- Rates by class: nonresidential_25 23.18, nonresidential_26 24.11
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 6.44 | UNREVIEWED: Larimer County Assessor public exports (assessor-public-account.csv and assessor-public-value-detail.csv, tax year 2026, run 2026-08-24), tax area 1100 (City of Fort Collins / Poudre R-1, where 192 of 234 in-city 9+ unit apartment parcels sit). Local levies 38.638 mills on the local-government assessed value (6.80% of actual value for multifamily) plus school 54.090 mills on the school assessed value (7.05%): 0.068 x 38.638 + 0.0705 x 54.090 = 6.44 per $1,000 of actual (market) value. This is the median effective rate on all in-city 9+ unit apartment parcels and on those built 2016-2025 (value-weighted mean 6.72 all / 7.06 new, higher where metro districts levy). Includes every levy on the bill (TOTALMILLLEVY 92.728). No per-parcel cap in Colorado. Mill levies in the file are as published for tax year 2026 and may change at December certification. |
| reform_ratio | 2 | UNREVIEWED: LVTShift cities/fort_collins/model.ipynb exports model_type 'split_rate:2.0' (Split-rate 2:1 scenario). |
| abatement_share | 0 | UNREVIEWED: Colorado and Fort Collins have no routine property tax abatement for new market-rate apartments. Measured check: in-city 9+ unit apartment parcels built 2016-2025 pay a median effective rate of 6.44 per $1,000 of actual value (the full tax area 1100 rate; see current_millage), so no abatement shows in the bills. |
| rent_per_unit_month | 2,107 | UNREVIEWED: Zillow ZORI all homes (City_zori_uc_sfrcondomfr_sm_month.csv, downloaded 2026-11-24), Fort Collins, CO, October 2026 (latest month): $1,915.17, x 1.10 new-construction premium (Census SOMA Q4 2025 new-apartment median / US ZORI all homes Q4 2025; data/defaults/fix_round_research.md section 4) = $2,107. Round 1 used ACS B25111 built-2020+ median gross rent $1,713. |
| cost_index | 0.961 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Fort Collins locality p.77, walkup 2-BR HCC $153,267 / median of 388 localities = 0.961 (data/defaults/hud_cost_index.csv). |
| cost_index_elevator | 0.973 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Fort Collins locality p.77, elevator 2-BR HCC $183,440 / median = 0.973 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: no prevailing wage requirement on private market-rate housing in Colorado. |
| cap_rate | 0.05 | UNREVIEWED: rule 1 (Northmarq), state fallback. Northmarq publishes no Fort Collins or Northern Colorado report; its only Colorado report is Denver. The latest Denver reports (Q1, Q2, Q3 2026) state no cap rate. The most recent one that does, Northmarq Market Insights Q4 2025 Denver Multifamily (NMMarketInsights-Q42025-Denver.pdf, Investment Trends section): "The average cap rate tightened by 20 basis points year-over-year, finishing 2025 at approximately 5.0%". No Class A figure and no range are stated, so the single stated figure is used. Round 1 used Matthews Denver Q3 2026 all-class 5.38%. |
| housing_units | 7.786e+04 | UNREVIEWED: ACS 2024 1-year, B25001 total housing units, Fort Collins city (place 0827425): 77,858 (MOE +/-2,106). ACS 2024 5-year: 74,558. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 6.0% return on cost.
