# Phoenix, AZ: construction from a land value tax shift

**Cost channel: about 63 extra units per year** (range 4–116 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 3,265 units/year (does not bind).

**Including planned developments: about 95 extra units per year** (range 6–176). Planned developments (PUDs and similar) held 28% of recent building, but their rules are negotiated project by project, so the model can't size projects there. This second estimate assumes building in them responds to the reform like building in the zones the model covers, and is capped by the same evidence ceiling.

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 2,296 units a year. The headline is how much the reform raises those chances, times the units. **It covers only 54% of the city's recent building;** the rest happened in zones without rules, planned developments or zones where apartments aren't allowed by right, and would likely respond to the reform too, so the headline understates the citywide effect.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 153,244 | 3,130 | 54.0 | 54.0 |
| base costs | 108,403 | 9,443 | 62.7 | 62.7 |
| hard costs +15% | 67,113 | 6,279 | 60.1 | 60.1 |
| conversion slope -1 s.e. | 108,403 | 9,443 | 4.2 | 4.2 |
| conversion slope +1 s.e. | 108,403 | 9,443 | 116.4 | 116.4 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 4,280, of which 2,296 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 54% in zones the model covers; 28% planned developments; 3% zones where apartments aren't allowed by right; 16% zones with no rules. Most units outside covered zones: PUD (11,451), DTC-GTWY (1,927), DTC-E-ROO (1,065), S-1 (939), DTC-W-EV (860)
- Largest recent project: 784 units (measured); no model project is larger
- New buildings assessed at 0.82 x development cost (measured, 222 projects)
- Rent level: 1.60 x the Zillow-based new-build rent ($1,725 -> $2,758), so that 50% of 153 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate may be off, or recent projects had help the data doesn't show (abatements, subsidy)
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 0 not housing, 0 exempt, 4 subsidized (plus 174 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 20,233 |
| no_zone | 59 |
| zone_not_in_rules | 18,757 |
| no_by_right_multifamily | 373,969 |
| exempt | 3,657 |
| subsidized | 19 |
| not_housing | 218 |
| condo | 44,846 |
| recent_construction | 8,698 |
| no_lot_area | 0 |
| no_land_value | 0 |
| no_fit | 14,790 |
| not_underbuilt | 40,828 |

## Rents and parking (candidate parcels)

- Rent: 100% by ZIP-code rent (Zillow ZORI), 0% by the city rent; median $2,447 per unit per month.
- Parking: 100% of candidates' best projects need parking; 20,192 park on the surface ($10,000/space), 41 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

17,135 vacant or underused parcels sit in zones that allow housing (10,522 vacant). The reform raises the tax on 17,135 of them, by a median 0.71% of land value per year.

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
| abatement_share | 0 | UNREVIEWED: Phoenix has no routine abatement for new market-rate apartments. The one tool used downtown (GPLET, A.R.S. 42-6201 ff.) moves title to the city, so those parcels show as government-owned and exempt (PUC 90-99) and are left out of the backtest as exempt. |
| rent_per_unit_month | 1,725 | UNREVIEWED: Zillow ZORI all homes, Phoenix city (City_zori_uc_sfrcondomfr_sm_month.csv, files.zillowstatic.com/research/public_csvs/zori/), October 2026 (latest month): $1,568, x 1.10 new-construction premium (Census SOMA Q4 2025 national median asking rent for newly completed apartments $2,034 / US ZORI all homes Q4 2025 $1,856; data/defaults/fix_round_research.md section 4) = $1,725. Round 1 used ACS 2020-2024 B25111 built 2020+ ($2,105, includes gross-rent utilities and subsidized units). |
| cost_index | 0.951 | UNREVIEWED: HUD 2024 Total Development Cost limits, Phoenix locality, walk-up 2-BR Housing Construction Cost $151,701 / median of 388 localities $159,532 = 0.951 (data/defaults/hud_cost_index.csv, HUD TDC file p.38). Used for wood frame. |
| cost_index_elevator | 0.94 | UNREVIEWED: HUD 2024 Total Development Cost limits, Phoenix locality, elevator 2-BR HCC $177,142 / 388-locality median $188,497 = 0.940 (data/defaults/hud_cost_index.csv, p.38). Used for podium and concrete. |
| union_factor | 1 | UNREVIEWED: Arizona has no state prevailing wage law; none assumed for private market-rate housing |
| cap_rate | 0.06 | UNREVIEWED: SKILL.md cap-rate rule 1 (Northmarq, latest metro report). The latest Northmarq Phoenix multifamily report is Market Insights Q3 2026 (published Nov 13 2026; saved as data/sources/northmarq_q3_2026_phoenix.pdf). It states no Class A figure and no cap-rate range, only that 'cap rates have averaged approximately 6%' in 2026 closings, so that single figure is used (it is both ends of the stated range). The Q1 2026 report's Class A ~5.0% (used in round 3) is not the latest report. Feasibility threshold = cap rate + 1 point = 7.0% (shared default spread). |
| housing_units | 6.531e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, Phoenix city, AZ (place 0455000), from Census summary file acsdt5y2024-b25001.dat (2024 1-year: 678,852). |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 7.0% return on cost.
