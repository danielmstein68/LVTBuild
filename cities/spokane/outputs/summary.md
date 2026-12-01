# Spokane, WA: construction from a land value tax shift

**Cost channel: about 6 extra units per year** (range 1–12 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 514 units/year (does not bind).

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 302 units a year. The headline is how much the reform raises those chances, times the units.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 494,285 | 9,936 | 7.2 | 7.2 |
| base costs | 263,533 | 17,287 | 6.3 | 6.3 |
| hard costs +15% | 92,696 | 7,674 | 5.4 | 5.4 |
| conversion slope -1 s.e. | 263,533 | 17,287 | 0.8 | 0.8 |
| conversion slope +1 s.e. | 263,533 | 17,287 | 12.1 | 12.1 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 314, of which 302 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 96% in zones the model covers; 3% zones where apartments aren't allowed by right; 1% zones with no rules. Most units outside covered zones: LI (97), CA1 (24)
- Largest recent project: 420 units (measured); no model project is larger
- New buildings assessed at 0.59 x development cost (measured, 86 projects)
- Rent level: 1.35 x the Zillow-based new-build rent ($1,591 -> $2,149), so that 50% of 88 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate may be off, or recent projects had help the data doesn't show (abatements, subsidy)
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 4 not housing, 21 exempt, 3 subsidized (plus 54 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 67,784 |
| no_zone | 1 |
| zone_not_in_rules | 126 |
| no_by_right_multifamily | 2,193 |
| exempt | 3,979 |
| subsidized | 97 |
| not_housing | 96 |
| condo | 13 |
| recent_construction | 4,295 |
| no_lot_area | 0 |
| no_land_value | 1 |
| no_fit | 79 |
| not_underbuilt | 2,693 |

## Rents and parking (candidate parcels)

- Rent: 100% by ZIP-code rent (Zillow ZORI); median $2,153 per unit per month.
- Parking: 0% of candidates' best projects need parking; 0 park on the surface ($10,000/space), 0 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

6,506 vacant or underused parcels sit in zones that allow housing (4,440 vacant). The reform raises the tax on 6,506 of them, by a median 1.28% of land value per year.

## Taxes (per $1,000 of value)

- Current: 10.14; reform: land 22.94, buildings 5.73
- Cap: none
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 10.14 | UNREVIEWED: Spokane County Assessor parcel data file 'millage_info' (ArcGIS item b25b823c4bba48b49666251a50efdecd), tax_year 2026 total levy rate for tax code area 0010 (City of Spokane / Spokane SD 81), 10.144223 per $1,000 of assessed value; this is the consolidated rate of all levies (state school, county, city, SD81, library, EMS, etc.). Washington assesses at 100% of true and fair value (RCW 84.40.030), so it is also per $1,000 of market value. Checked against 2026 ad valorem charges in the Assessor 'charge_info' file: Five-Plus Unit parcels pay an aggregate 10.34 per $1,000 of taxable value (see backtest_notes.md). No per-parcel cap or class rates in WA (the 1% limit applies to levy totals). The MFTE exemption is entered separately as abatement_share. |
| reform_ratio | 4 | UNREVIEWED: brief default of 4. The LVTShift Spokane model states no split-rate ratio; it models a 60% improvement exemption with a $100,000 floor on four levies (SD081 B&I, SD081 General, Spokane General, Spokane General Senior Lift). |
| abatement_share | 0.5 | UNREVIEWED: measured. Spokane Multiple-Family Tax Exemption (MFTE, RCW 84.14, SMC 08.15; 8-, 12- and 20-year exemptions of the residential improvement value in designated target areas). In the Assessor 2026 parcel layer, 87 taxable, market-rate (no DOR/GOVT exemption, not institutional or senior-care lodging) apartment parcels with 5+ finished units built 2016-2025: 47 (54%) carry exemption code MFUH; mean exempt share of building value (exmp_amt / (assessed_amt - land_value), clipped to 0-1) over all 87 = 0.504 (median 0.82; value-weighted 0.60). Land stays taxed under MFTE, matching how the model applies the abatement to the building's tax only. |
| rent_per_unit_month | 1,591 | UNREVIEWED: Zillow ZORI all homes (City_zori_uc_sfrcondomfr_sm_month.csv, downloaded 2026-11-24), Spokane city, October 2026 (latest month): $1,446.69, x 1.10 new-construction premium (Census SOMA Q4 2025 new-apartment median $2,034 / US ZORI all homes Q4 2025 $1,856; data/defaults/fix_round_research.md section 4) = $1,591. Round 1 used ACS B25111 built-2020+ median gross rent $1,637. |
| cost_index | 1.018 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits (11/5/2024), Spokane locality p.88, walkup 2-BR HCC $162,420 / median of 388 localities $159,532 = 1.018 (data/defaults/hud_cost_index.csv). |
| cost_index_elevator | 1.02 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Spokane locality p.88, elevator 2-BR HCC $192,268 / median $188,497 = 1.020 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: no prevailing wage requirement for private market-rate housing in Washington (RCW 39.12 covers public works). |
| cap_rate | 0.057 | UNREVIEWED: rule 2 (Northmarq publishes no free Spokane or Washington multifamily report: none found on northmarq.com/insights/research or by search, 2026-11-24). Kidder Mathews Simon|Anderson Multifamily Team, '2026 Q4 Market Dynamics', Eastern Washington multifamily market study (published 2026-11-18), p.6 'Sales velocity': cap rate for 50+ unit buildings built 2010-current, 2026 YTD = 5.7% (the newest, largest class shown; used as the Class A figure). Method stated on p.12: sales of all market-rate apartment buildings with 5+ units in 20 Eastern WA counties; sources CoStar, SCOUT (Spokane County), Real Capital Analytics, team research. Same report: Eastern WA all-ages 6.2% (Q3 2026); Spokane County all-ages Q3 2026 6.3%. https://kidder.com/wp-content/uploads/trend_article/4Q2026-Eastern-WA-Multifamily-Market-Study.pdf Round 1 used the Spokane County all-ages 6.0% (Q3 2025). |
| housing_units | 1.028e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Spokane city (place 5367000): 102,834 +/- 1,015. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 6.7% return on cost.
