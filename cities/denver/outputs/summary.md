# Denver, CO: construction from a land value tax shift

**Cost channel: about 134 extra units per year** (range 15–261 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 599 units/year (does not bind).

**Including planned developments: about 141 extra units per year** (range 16–274). Planned developments (PUDs and similar) held 5% of recent building, but their rules are negotiated project by project, so the model can't size projects there. This second estimate assumes building in them responds to the reform like building in the zones the model covers, and is capped by the same evidence ceiling.

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 4,493 units a year. The headline is how much the reform raises those chances, times the units.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 276,810 | 9,812 | 172.7 | 172.7 |
| base costs | 184,457 | 15,098 | 134.1 | 134.1 |
| hard costs +15% | 53,502 | 18,073 | 114.3 | 114.3 |
| conversion slope -1 s.e. | 184,457 | 15,098 | 14.9 | 14.9 |
| conversion slope +1 s.e. | 184,457 | 15,098 | 260.7 | 260.7 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 4,930, of which 4,493 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 91% in zones the model covers; 5% planned developments; 4% zones with no rules. Most units outside covered zones: PUD (1,967), D-LD (507), PUD-G (330), B-8 (253), B-4 (200)
- Largest recent project: 626 units (measured); no model project is larger
- New buildings assessed at 0.99 x development cost (measured, 315 projects)
- Rent level: 1.03 x the Zillow-based new-build rent ($2,020 -> $2,079), so that 50% of 294 recent market-rate projects, re-run as vacant lots, pencil today
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 17 not housing, 57 exempt, 8 subsidized (plus 91 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 7,849 |
| no_zone | 3 |
| zone_not_in_rules | 158,262 |
| no_by_right_multifamily | 7,655 |
| exempt | 4,066 |
| subsidized | 52 |
| not_housing | 157 |
| condo | 25,335 |
| recent_construction | 15,173 |
| no_lot_area | 0 |
| no_land_value | 154 |
| no_fit | 17,678 |
| not_underbuilt | 2,226 |

## Rents and parking (candidate parcels)

- Rent: 100% by ZIP-code rent (Zillow ZORI), 0% by the city rent; median $2,141 per unit per month.
- Parking: 4% of candidates' best projects need parking; 290 park on the surface ($10,000/space), 51 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

9,930 vacant or underused parcels sit in zones that allow housing (1,514 vacant). The reform raises the tax on 9,930 of them, by a median 0.26% of land value per year.

## Taxes (per $1,000 of value)

- Current: 5.54; reform: land 8.16, buildings 4.08
- Cap: none
- Rates by class: nonresidential_25 19.90, nonresidential_26 20.70
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 5.544 | UNREVIEWED: Denver Assessor FAQ (denvergov.org .../Assessors-Office/Assessment-FAQ): 2025 mill levies (payable 2026) 27.328 local incl. Urban Drainage + 52.274 DPS = 79.602 combined general levy; times Colorado 2026 residential assessment rates 6.8% local / 7.05% school (Colorado DPT pub 15-DPT-AR, '2026 Assessment Rates', via Larimer County 'Understanding Property Taxes in Colorado 2026'). 2026 levies not yet certified, so 2025 levies used. Excludes metro district / BID / GID levies, which many new projects carry, and any 2026 residential actual-value reduction (small for an apartment building). Round 2 check: the 181 recent (2016-2025) market-rate apartment parcels in the parcel layer pay a median general-levy rate of 5.54 per $1,000 of actual value (assessed local and school values x these levies), matching this figure; 59 of the 184 taxable recent apartment parcels sit in special tax districts (TAX_DIST other than DENV) whose extra levies are left out. |
| reform_ratio | 2 | UNREVIEWED: LVTShift cities/denver/model.ipynb sets land_to_impr_ratio = 2. Note LVTShift applies it only to a downtown district (lvt_district); LVTBuild applies it citywide. |
| abatement_share | 0 | UNREVIEWED: Colorado and Denver have no routine property tax abatement for new market-rate apartments. Measured check: the same 181 recent market-rate apartment parcels pay a median general-levy rate of 5.54 per $1,000 of actual value (27.328 x TAXABLE_AMT_LOCAL + 52.274 x TAXABLE_AMT_SCH) / APPRAISED_TOTAL_VALUE, i.e. the full rate with no abatement. |
| rent_per_unit_month | 2,020 | UNREVIEWED: Zillow ZORI all homes (City_zori_uc_sfrcondomfr_sm_month.csv), Denver city, October 2026 (latest month): $1,836, x 1.10 new-construction premium (Census SOMA Q4 2025 new-apartment median $2,034 / US ZORI all homes Q4 2025 $1,856) = $2,020. Values from data/defaults/fix_round_research.md section 4; re-downloaded 2026-11-24, October 2026 ($1,835.91) is still the latest month. Round 1 used ACS B25111 built-2020+ $2,220. |
| cost_index | 0.996 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits (11/5/2024), Denver locality p.77, walkup 2-BR HCC $158,940 / median of 388 localities $159,532 = 0.996 (data/defaults/hud_cost_index.csv). |
| cost_index_elevator | 1.004 | UNREVIEWED: HUD PIH 2024 Unit TDC Limits, Denver locality p.77, elevator 2-BR HCC $189,299 / median $188,497 = 1.004 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: no prevailing wage requirement on private market-rate housing in Denver assumed |
| cap_rate | 0.05 | UNREVIEWED: SKILL.md rule 1 (Northmarq metro report). Northmarq 'Denver Multifamily Market Insights' Q4 2025 (NMMarketInsights-Q42025-Denver.pdf): the average cap rate 'finish[ed] 2025 at approximately 5.0%'. This is the latest Northmarq Denver report that states a cap rate: the Q1, Q2 and Q3 2026 Denver reports give none (checked 2026-11-24). It states no Class A figure and no range, so the single stated figure (its own low end) is used. Round 3 used 4.70% from Apartment Loan Store, a lender table with no stated method, which the rule now excludes. |
| housing_units | 3.596e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Denver city, CO (place 0820000), from Census summary file acsdt5y2024-b25001.dat. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 6.0% return on cost.
