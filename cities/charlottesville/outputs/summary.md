# Charlottesville, VA: construction from a land value tax shift

**Cost channel: about 5 extra units per year** (range 0–15 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 108 units/year (does not bind).

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.13x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 109 units a year. The headline is how much the reform raises those chances, times the units.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 46,494 | 6,979 | 14.9 | 14.9 |
| base costs | 17,154 | 8,145 | 5.3 | 5.3 |
| hard costs +15% | 0 | 4,527 | 5.2 | 5.2 |
| conversion slope -1 s.e. | 17,154 | 8,145 | 0.3 | 0.3 |
| conversion slope +1 s.e. | 17,154 | 8,145 | 13.1 | 13.1 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 109, of which 109 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 100% in zones the model covers
- Largest recent project: 225 units (measured); no model project is larger
- New buildings assessed at 0.96 x development cost (measured, 15 projects)
- Rent level: 0.90 x the Zillow-based new-build rent ($2,252 -> $2,034), so that 50% of 15 recent market-rate projects, re-run as vacant lots, pencil today
- Conversion curve: slope 0.12 ± 0.17 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 0 not housing, 1 exempt, 3 subsidized (plus 8 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 3,401 |
| no_zone | 0 |
| zone_not_in_rules | 0 |
| no_by_right_multifamily | 9,153 |
| exempt | 298 |
| subsidized | 12 |
| not_housing | 37 |
| condo | 1,601 |
| recent_construction | 348 |
| no_lot_area | 210 |
| no_land_value | 24 |
| no_fit | 375 |
| not_underbuilt | 357 |

## Rents and parking (candidate parcels)

- Rent: 100% by ZIP-code rent (Zillow ZORI); median $1,906 per unit per month.
- Parking: 0% of candidates' best projects need parking; 0 park on the surface ($10,000/space), 0 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

1,029 vacant or underused parcels sit in zones that allow housing (390 vacant). The reform raises the tax on 1,029 of them, by a median 1.05% of land value per year.

## Taxes (per $1,000 of value)

- Current: 9.90; reform: land 21.12, buildings 5.28
- Cap: none
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 9.9 | UNREVIEWED: City of Charlottesville Ordinance #O-26-043 'To Establish the Annual Tax Levy for Tax Year 2026', adopted 2026-04-09 (certifications PDF, https://weblink.charlottesville.org/Public/0/edoc/810361/20260409Apr09_certs.pdf), Section 1: real estate 'tax rate shall be $0.99 on every $100 of the assessed value' = 9.9 per $1,000. Assessments are at 100% of fair market value (Va. Code 58.1-3201), so no ratio conversion. No other overlapping real estate levy: independent city (no county), and the ordinance sets no service-district levy. Not modeled: the ordinance's reduced $0.50/$100 rate on qualifying energy efficient buildings (improvements only, limited by City Code ch. 30 art. V div. 4), the stormwater utility fee (a fee, not a tax), and business personal property tax (rental-unit furnishings are excluded by the ordinance). LVTShift's notebook uses the 2025 rate (9.8 mills); the 2026 rate is one cent higher. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/charlottesville/model.ipynb, Step 5-6: the 4:1 split-rate scenario (land_improvement_ratio=4.0) is the 'primary exhibit', revenue-neutral on the full city levy. |
| abatement_share | 0 | UNREVIEWED: Charlottesville does not routinely abate taxes on new market-rate apartments. Virginia has no general new-construction abatement; the city's partial exemption for rehabilitated structures (Va. Code 58.1-3220, City Code ch. 30) covers rehabilitation of existing buildings, not new buildings, and the reduced energy-efficient rate is not modeled (see current_millage). Virginia has no property tax classes or bill caps for real estate. |
| rent_per_unit_month | 2,252 | UNREVIEWED: Zillow ZORI all homes (City_zori_uc_sfrcondomfr_sm_month.csv), Charlottesville, VA, October 2026 (latest month) $2,047 x 1.10 new-construction premium = $2,252, per SKILL.md section 4 and data/defaults/fix_round_research.md section 4 (premium = Census SOMA Q4 2025 new-apartment median asking rent $2,034 / US ZORI $1,856). Round 1 used ACS B25111 built 2010-2019 ($1,785). |
| cost_index | 1.008 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits (11/5/2024), Charlottesville locality p.19, walk-up 2-BR HCC $160,781 / median of 388 localities $159,532 = 1.008 (data/defaults/hud_cost_index.csv). |
| cost_index_elevator | 0.986 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Charlottesville p.19, elevator 2-BR HCC $185,835 / median $188,497 = 0.986 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: no prevailing wage on private market-rate housing assumed (Virginia's prevailing wage law covers public works contracts, not privately financed housing; not checked further). |
| cap_rate | 0.05 | UNREVIEWED: SKILL.md cap-rate rule 1 (Northmarq; no Charlottesville metro report, so the nearest Virginia metro report; Class A figure stated as a range, so its low end). Northmarq Market Insights Q1 2026, Richmond multifamily, p.1 and p.4: 'Stabilized Class A assets are trading at cap rates between 5.0% and 5.5%' (https://www.northmarq.com/sites/default/files/docs/NMMarket-Insights-Q12026-Richmond.pdf); the latest Richmond report found. Low end 5.0% used. Round 1 used the Q4 2025 midpoint, 5.25%. Charlottesville is a smaller market with higher vacancy, so its cap rate may be higher. |
| housing_units | 2.161e+04 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Charlottesville city, VA (place 5114968): 21,610 (MOE +/-86), from Census summary file acsdt5y2024-b25001.dat. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 6.0% return on cost.
