# Cincinnati, OH: construction from a land value tax shift

**Cost channel: about 7 extra units per year** (range 2–13 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 802 units/year (does not bind).

**Including planned developments: about 17 extra units per year** (range 4–32). Planned developments (PUDs and similar) held 56% of recent building, but their rules are negotiated project by project, so the model can't size projects there. This second estimate assumes building in them responds to the reform like building in the zones the model covers, and is capped by the same evidence ceiling.

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 225 units a year. The headline is how much the reform raises those chances, times the units. **58% of today's feasible units are in zones where no apartments were built in the last 10 years.** If those zones were upzoned recently, the city's past pace doesn't reflect the new capacity yet, and the headline may be low. **It covers only 41% of the city's recent building;** the rest happened in zones without rules, planned developments or zones where apartments aren't allowed by right, and would likely respond to the reform too, so the headline understates the citywide effect.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 93,622 | 695 | 10.8 | 10.8 |
| base costs | 50,585 | 7,257 | 7.3 | 7.3 |
| hard costs +15% | 18,266 | 1,455 | 5.9 | 5.9 |
| conversion slope -1 s.e. | 50,585 | 7,257 | 1.5 | 1.5 |
| conversion slope +1 s.e. | 50,585 | 7,257 | 13.4 | 13.4 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 554, of which 225 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 41% in zones the model covers; 56% planned developments; 3% zones where apartments aren't allowed by right. Most units outside covered zones: PD (3,106), OG-T (119), MG-B (45), MG-MH (12), RMX-T (11)
- Largest recent project: 350 units (measured); no model project is larger
- New buildings assessed at 0.50 x development cost (measured, 41 projects)
- Rent level: 1.54 x the Zillow-based new-build rent ($1,614 -> $2,492), so that 50% of 23 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate may be off, or recent projects had help the data doesn't show (abatements, subsidy)
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 6 not housing, 7 exempt, 15 subsidized (plus 2 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 6,851 |
| no_zone | 10 |
| zone_not_in_rules | 1,900 |
| no_by_right_multifamily | 93,224 |
| exempt | 5,456 |
| subsidized | 98 |
| not_housing | 51 |
| condo | 5,999 |
| recent_construction | 329 |
| no_lot_area | 0 |
| no_land_value | 1,094 |
| no_fit | 1,520 |
| not_underbuilt | 6,319 |

## Rents and parking (candidate parcels)

- Rent: 94% by ZIP-code rent (Zillow ZORI), 6% by the city rent; median $2,399 per unit per month.
- Parking: 58% of candidates' best projects need parking; 3,367 park on the surface ($10,000/space), 590 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

5,828 vacant or underused parcels sit in zones that allow housing (3,989 vacant). The reform raises the tax on 5,828 of them, by a median 3.52% of land value per year.

## Taxes (per $1,000 of value)

- Current: 28.90; reform: land 69.99, buildings 17.50
- Cap: none
- Rates by class: class1 21.05
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 28.9 | UNREVIEWED: Ohio Class II effective rate (apartments of 4+ units are taxed with commercial/industrial property; no rollbacks), all overlapping levies in tax district 001 (City of Cincinnati / Cincinnati CSD). Measured from bills: median of ANNUAL_TAXES / MKT_TOTAL_VAL over 4,592 apartment parcels (land-use classes 401-403, market value > $50k, no exemption or abatement in the Auditor's ExemptAbatedTif2025.xlsx) in the CAGIS HAM_PARCELS layer (file dated 2026-01-02) = 28.90 per $1,000 of market value (IQR 28.86-29.10), i.e. 82.57 effective mills on 35% assessed value. Round 1: same value (82.57 mills x 0.35). Not LVTShift's 6.1 mills, which is the city levy alone. No cap on Class II bills. This is the default class; the new apartment building is in it. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/cincinnati/model.ipynb, LAND_IMPROVEMENT_RATIO = 4.0 |
| abatement_share | 0.68 | UNREVIEWED: measured from bills. City of Cincinnati CRA abatements (Ohio R.C. 3735.65-.70; Auditor abatement code 710) are routine on new apartments. For the 37 recent market-rate apartment parcels (new-building permit for 5+ units, certificate of occupancy 2016-2023 so the bill covers the finished building; assessed building value > 0; LIHTC/CMHA/HOME, exempt, condominium, hotel and care parcels left out), share of the full-rate building tax not charged = 1 - (ANNUAL_TAXES - MKTLND x 28.90/1000) / (MKTIMP x 28.90/1000), clipped to 0-1: mean 0.675 (median 1.0; 22 of the 37 pay no building tax, 11 pay the full rate; 25 carry an abatement in the relief file; recomputed in model.ipynb section 5). Cross-check with the Auditor's ExemptAbatedTif2025.xlsx: abated value / building value, mean 0.62. Measured in-term: CRA terms here run 10-15 years, so treating it as permanent in a stabilized return overstates its lifetime value (a 15-year 100% abatement is worth about 60% of a permanent one at a 6.5% discount rate). Round 1 had no abatement (0). |
| rent_per_unit_month | 1,614 | UNREVIEWED: Zillow ZORI all homes, Cincinnati city OH, Oct 2026 (latest month) $1,467.27 x 1.10 new-construction premium (Census SOMA Q4 2025 national new-apartment median asking rent / US ZORI, per data/defaults/fix_round_research.md section 4) = $1,614. Zillow City_zori_uc_sfrcondomfr_sm_month.csv (https://files.zillowstatic.com/research/public_csvs/zori/City_zori_uc_sfrcondomfr_sm_month.csv, downloaded 2026-11-24). Round 1 used ACS B25111 median gross rent, units built 2020+, $1,627. |
| cost_index | 0.989 | UNREVIEWED: HUD 2024 public-housing TDC limits, Cincinnati locality (p.54), walk-up 2-BR HCC $157,823 / median of 388 localities $159,532 (data/defaults/hud_cost_index.csv). New this round (round 1 used the wage index). |
| cost_index_elevator | 0.993 | UNREVIEWED: HUD 2024 TDC limits, Cincinnati (p.54), elevator 2-BR HCC $187,247 / median $188,497 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: Ohio has no prevailing-wage requirement for privately financed market-rate housing. |
| cap_rate | 0.065 | UNREVIEWED: rule 1 (Northmarq, low end of stated range; no Class A figure given). Northmarq Market Insights Q1 2026 Midwest Multifamily, Cincinnati page (p.3): "In the past 12 months, cap rates on multifamily sales have generally ranged between 6.5% and 7.0%" -> 6.5% (https://www.northmarq.com/sites/default/files/docs/NMMarketInsights-Q12026-Midwest.pdf; latest Northmarq report with a Cincinnati page found; no Q2/Q3 2026 Midwest or Cincinnati report located). Threshold = 6.5% + 1 point = 7.5%. Round 1 used the 6.75% midpoint of Northmarq Q4 2025's range. |
| housing_units | 1.604e+05 | UNREVIEWED: ACS 2020-2024 5-year, B25001 total housing units, Cincinnati city, Ohio (place 39-15000): 160,409 (MOE +/-1,350). |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 7.5% return on cost.
