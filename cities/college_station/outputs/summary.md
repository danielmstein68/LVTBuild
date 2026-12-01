# College Station, TX: construction from a land value tax shift

**Cost channel: about 11 extra units per year** (range 4–22 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 86 units/year (does not bind).

**Including planned developments: about 14 extra units per year** (range 5–26). Planned developments (PUDs and similar) held 15% of recent building, but their rules are negotiated project by project, so the model can't size projects there. This second estimate assumes building in them responds to the reform like building in the zones the model covers, and is capped by the same evidence ceiling.

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.13x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 478 units a year. The headline is how much the reform raises those chances, times the units. **It covers only 78% of the city's recent building;** the rest happened in zones without rules, planned developments or zones where apartments aren't allowed by right, and would likely respond to the reform too, so the headline understates the citywide effect.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 14,414 | 91 | 8.5 | 8.5 |
| base costs | 6,371 | 1,214 | 11.4 | 11.4 |
| hard costs +15% | 1,507 | 61 | 7.3 | 7.3 |
| conversion slope -1 s.e. | 6,371 | 1,214 | 4.3 | 4.3 |
| conversion slope +1 s.e. | 6,371 | 1,214 | 21.7 | 21.7 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 612, of which 478 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 78% in zones the model covers; 15% planned developments; 7% zones where apartments aren't allowed by right. Most units outside covered zones: PDD (948), C - U (305), WPC (93)
- **100% of recent units are estimates**, not the assessor's counts (e.g. from floor area), so the pace of building, the largest project and the rent calibration are approximate. Buildings with small units or rented by the bed are overcounted.
- Largest recent project: 476 units (measured); no model project is larger
- New buildings assessed at 0.41 x development cost (measured, 28 projects)
- Rent level: 1.11 x the Zillow-based new-build rent ($1,930 -> $2,146), so that 50% of 19 recent market-rate projects, re-run as vacant lots, pencil today
- Conversion curve: slope 0.12 ± 0.17 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 0 not housing, 2 exempt, 1 subsidized (plus 19 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 1,010 |
| no_zone | 4 |
| zone_not_in_rules | 0 |
| no_by_right_multifamily | 24,652 |
| exempt | 80 |
| subsidized | 5 |
| not_housing | 0 |
| condo | 7 |
| recent_construction | 958 |
| no_lot_area | 0 |
| no_land_value | 2 |
| no_fit | 668 |
| not_underbuilt | 718 |

## Rents and parking (candidate parcels)

- Rent: 100% by ZIP-code rent (Zillow ZORI); median $2,398 per unit per month.
- Parking: 100% of candidates' best projects need parking; 895 park on the surface ($10,000/space), 115 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

415 vacant or underused parcels sit in zones that allow housing (153 vacant). The reform raises the tax on 415 of them, by a median 1.12% of land value per year.

## Taxes (per $1,000 of value)

- Current: 19.07; reform: land 30.40, buildings 15.20
- Cap: none
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 19.07 | UNREVIEWED (rate confirmed by the user): 2025 adopted rates per $100 of taxable value, BCAD: City of College Station 0.511872 + Brazos County 0.4197 + College Station ISD 0.9753 = 1.9070 per $100 = 19.07 per $1,000. Same three rates as LVTShift's college_station notebook. Checked against apartments: 180 of 190 in-city apartment accounts (BCAD state code B1) carry exactly these three taxing units (entity codes C2, G1, S2) and nothing else; 6 sit in Bryan ISD instead, 3 are also in a TIRZ (no extra levy) and 1 in district MD2. In the 2025 certified export (APPRAISAL_ENTITY_INFO.TXT) every one of the 47 non-exempt, non-LIHTC apartment accounts built 2014 or later has taxable value = market value for all three units, so the effective rate on a new apartment building is the full 19.07 per $1,000 of market value. No cap: Texas's 20% circuit breaker on non-homestead property (Tax Code 23.231) covers only property appraised at or under about $5M, below a new apartment building's value. |
| reform_ratio | 2 | UNREVIEWED: LVTShift cities/college_station/model.ipynb, MODEL_TYPE 'split_rate_2to1', LAND_IMPROVEMENT_RATIO 2.0. |
| abatement_share | 0 | UNREVIEWED: no routine abatement of new market-rate apartments in College Station; measured: all 47 non-exempt apartment accounts built 2014+ are taxed on full market value (see current_millage). Fully exempt public-facility-corporation deals (e.g. Texas Essential Housing PFC, 1711 Harvey Mitchell) are left out as exempt, not modeled as abatements. |
| rent_per_unit_month | 1,930 | UNREVIEWED: Zillow ZORI all homes (City_zori_uc_sfrcondomfr_sm_month.csv, downloaded 2026-12-01), College Station, TX, October 2026 (latest month): $1,754.90, x 1.10 new-construction premium (Census SOMA Q4 2025 / US ZORI; data/defaults/fix_round_research.md section 4) = $1,930. |
| cost_index | 0.912 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Waco locality (nearest of the listed Texas localities; College Station/Bryan is not listed), p.68, walkup 2-BR HCC $145,424 / median of 388 localities $159,532 = 0.912. |
| cost_index_elevator | 0.903 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Waco locality p.68, elevator 2-BR HCC $170,174 / median $188,497 = 0.903. |
| union_factor | 1 | UNREVIEWED: no prevailing wage requirement on private market-rate housing in Texas. |
| cap_rate | 0.055 | UNREVIEWED: rule 1 (Northmarq), nearest Texas metro report: Northmarq publishes no College Station-Bryan or Texas-wide report; Houston (about 95 miles) is the nearest metro it covers. Northmarq Market Insights Q2 2026, Houston Multifamily (NMMarketInsights-Q22026-Houston.pdf, p.4; the latest, Q3 2026 not posted): "During 2026, cap rates have generally ranged between 5.5% and 6.5%". No Class A figure stated, so the low end of the range. |
| housing_units | 5.149e+04 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, College Station city, TX (place 4815976): 51,494 (MOE +/-696), Census summary file acsdt5y2024-b25001.dat. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 6.5% return on cost.
