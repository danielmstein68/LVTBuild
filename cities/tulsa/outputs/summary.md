# Tulsa, OK: construction from a land value tax shift

**Cost channel: about 6 extra units per year** (range 0–12 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 964 units/year (does not bind).

**Including planned developments: about 8 extra units per year** (range 1–17). Planned developments (PUDs and similar) held 21% of recent building, but their rules are negotiated project by project, so the model can't size projects there. This second estimate assumes building in them responds to the reform like building in the zones the model covers, and is capped by the same evidence ceiling.

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 143 units a year. The headline is how much the reform raises those chances, times the units. **It covers only 64% of the city's recent building;** the rest happened in zones without rules, planned developments or zones where apartments aren't allowed by right, and would likely respond to the reform too, so the headline understates the citywide effect.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 92,876 | 9,501 | 7.8 | 7.8 |
| base costs | 34,762 | 9,374 | 6.2 | 6.2 |
| hard costs +15% | 541 | 0 | 5.5 | 5.5 |
| conversion slope -1 s.e. | 34,762 | 9,374 | 0.4 | 0.4 |
| conversion slope +1 s.e. | 34,762 | 9,374 | 12.4 | 12.4 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 224, of which 143 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 64% in zones the model covers; 21% planned developments; 15% zones where apartments aren't allowed by right. Most units outside covered zones: CO (356), RS-3 (341), MPD-FBC1 (118)
- Largest recent project: 356 units (measured); no model project is larger
- New buildings assessed at 0.51 x development cost (measured, 21 projects)
- Rent level: 1.27 x the Zillow-based new-build rent ($1,385 -> $1,756), so that 50% of 12 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate may be off, or recent projects had help the data doesn't show (abatements, subsidy)
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 0 not housing, 1 exempt, 6 subsidized (plus 91 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 5,964 |
| no_zone | 1 |
| zone_not_in_rules | 312 |
| no_by_right_multifamily | 133,395 |
| exempt | 3,429 |
| subsidized | 35 |
| not_housing | 113 |
| condo | 4,512 |
| recent_construction | 718 |
| no_lot_area | 0 |
| no_land_value | 4 |
| no_fit | 4,925 |
| not_underbuilt | 4,249 |

## Rents and parking (candidate parcels)

- Rent: 98% by ZIP-code rent (Zillow ZORI), 2% by the city rent; median $1,782 per unit per month.
- Parking: 93% of candidates' best projects need parking; 5,517 park on the surface ($10,000/space), 38 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

4,295 vacant or underused parcels sit in zones that allow housing (2,923 vacant). The reform raises the tax on 4,295 of them, by a median 2.47% of land value per year.

## Taxes (per $1,000 of value)

- Current: 14.74; reform: land 39.44, buildings 9.86
- Cap: none
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 14.74 | UNREVIEWED: 134.01 mills (2025 levies, fiscal year 2025-26, Tulsa County school district I-1 Tulsa, city code U14; OSU Extension County Government Training Program, 'Mill Levy Report Fiscal Year 2026', Table 72, extension.okstate.edu/.../mill-levy-report-fiscal-year-2026.pdf; same 134.01 as the T-1A rate in LVTShift cities/tulsa/model.ipynb) times the Tulsa County real-property assessment ratio of 11% of fair cash value (LVTShift tulsa model; Tulsa County Assessor property record printout, cityoftulsa.org/media/16448/property-search-tulsa-county-assessor.pdf) = 14.741 per $1,000 market value. 2026 levies were not yet published. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/tulsa/model.ipynb, LAND_IMPROVEMENT_RATIO = 4.0 (revenue-neutral 4:1 split rate on the full bill) |
| abatement_share | 0 | UNREVIEWED: Oklahoma has no routine property tax abatement for new market-rate apartments (the 5-year ad valorem exemption, 68 O.S. s.2902, covers manufacturing and similar facilities). Some downtown projects sit in tax increment districts, but TIF does not lower the project's own bill. |
| rent_per_unit_month | 1,385 | UNREVIEWED: Zillow ZORI all homes, Tulsa city (City_zori_uc_sfrcondomfr_sm_month.csv), Oct 2026 (latest month) $1,259 x 1.10 new-construction premium (Census SOMA Q4 2025 national median asking rent for new apartments / US ZORI all homes, same quarter; see data/defaults/fix_round_research.md section 4) = $1,385. Round 1 used ACS B25111 built 2020+ ($1,342). Cross-check: Northmarq Q2 2026 Tulsa Class A asking rent $1,364. |
| cost_index | 0.904 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits (report dated 11/5/2024), Tulsa locality p.65, walkup 2-BR HCC $144,241 / median of 388 localities $159,532 = 0.904 (data/defaults/hud_cost_index.csv). Replaces the BLS wage index. |
| cost_index_elevator | 0.909 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Tulsa p.65, elevator 2-BR HCC $171,424 / 388-locality median $188,497 = 0.909 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: Oklahoma repealed its prevailing wage law in 1995; none applies to private market-rate housing |
| cap_rate | 0.055 | UNREVIEWED: SKILL.md cap-rate rule 1 (Northmarq metro/state report, no Class A figure stated, so low end of the stated range). Northmarq Market Insights Q2 2026, Oklahoma (Oklahoma City and Tulsa) multifamily: 'Cap rates generally ranged between 5.5% and 6.5%, with well-located, stabilized Class A assets trading closer to the lower end of the range' (northmarq.com/sites/default/files/docs/NMMarketInsights-Q22026-Tulsa-OKC.pdf). Low end of the range used for Class A. Round 2 used the all-class midpoint, 6.0%. |
| housing_units | 1.928e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Tulsa city, OK (place 4075000): 192,797 (MOE +/-886), Census summary file acsdt5y2024-b25001.dat. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 6.5% return on cost.
