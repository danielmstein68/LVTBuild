# Saint Paul, MN: construction from a land value tax shift

**Cost channel: about 15 extra units per year** (range 0–38 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 665 units/year (does not bind).

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.13x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 379 units a year. The headline is how much the reform raises those chances, times the units. **51% of today's feasible units are in zones where no apartments were built in the last 10 years.** If those zones were upzoned recently, the city's past pace doesn't reflect the new capacity yet, and the headline may be low.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 102,216 | 16,599 | 18.4 | 18.4 |
| base costs | 36,955 | 18,997 | 14.7 | 14.7 |
| hard costs +15% | 1,915 | 5,302 | 13.6 | 13.6 |
| conversion slope -1 s.e. | 36,955 | 18,997 | 0.2 | 0.2 |
| conversion slope +1 s.e. | 36,955 | 18,997 | 37.7 | 37.7 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 379, of which 379 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 100% in zones the model covers
- Largest recent project: 243 units (measured); no model project is larger
- New buildings assessed at 0.46 x development cost (measured, 44 projects)
- Rent level: 1.32 x the Zillow-based new-build rent ($1,669 -> $2,200), so that 50% of 46 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate may be off, or recent projects had help the data doesn't show (abatements, subsidy)
- Conversion curve: slope 0.12 ± 0.17 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 5 not housing, 0 exempt, 34 subsidized (plus 45 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 59,035 |
| no_zone | 1 |
| zone_not_in_rules | 560 |
| no_by_right_multifamily | 785 |
| exempt | 3,091 |
| subsidized | 3,029 |
| not_housing | 40 |
| condo | 4,915 |
| recent_construction | 887 |
| no_lot_area | 0 |
| no_land_value | 55 |
| no_fit | 588 |
| not_underbuilt | 10,434 |

## Rents and parking (candidate parcels)

- Rent: 97% by ZIP-code rent (Zillow ZORI), 3% by the city rent; median $2,212 per unit per month.
- Parking: 0% of candidates' best projects need parking; 0 park on the surface ($10,000/space), 0 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

3,126 vacant or underused parcels sit in zones that allow housing (2,373 vacant). The reform raises the tax on 3,126 of them, by a median 3.07% of land value per year.

## Taxes (per $1,000 of value)

- Current: 20.97; reform: land 51.69, buildings 12.92
- Cap: none
- Rates by class: residential_homestead 16.31, residential_single 17.34, commercial 34.55, mixed_use 24.52, low_income_rental 4.37, cooperative 17.33
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 20.97 | UNREVIEWED: Ramsey County 'Payable 2026 Final Tax Rates' (03/02/2026, https://assets.ramseycountymn.gov/files/2026-03/Pay%202026%20Final%20Tax%20Rates.pdf), St. Paul 625 (C) code 151: total local tax rate 145.464938% of tax capacity and ISD 625 market rate 0.279092%; times the Minnesota class 4a apartment class rate 1.25% (Minn. Stat. 273.13 subd. 25). 1.25% x 1.45465 + 0.279% = 2.097% of market value. Cross-check: the median TotalTax1 / EMVTotal1 for 5,891 taxable class 'apartment' parcels (2+ unit rental, non-homestead, no 4d units) in the Ramsey County parcel layer (pay 2026) is 20.97 per $1,000 (IQR 20.97-20.98). Watershed variants (codes 152-156) run 142.68-145.21%, i.e. 20.6-20.9 per $1,000. Excludes special assessments. Class 4d(1) affordable buildings are a separate class (low_income_rental); TIF is not modeled. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/st_paul/model.ipynb, tc_land_improvement_ratio = 4 (full-bill split of tax capacity under HF 1342). LVTBuild applies the ratio to market value within each tax class (class_millage), keeping today's differences between classes, with one revenue-neutral factor across all taxable parcels. |
| abatement_share | 0 | UNREVIEWED: St. Paul has no routine property tax abatement for market-rate apartments (no MFTE/CRA-type program); public help comes through TIF (which redirects the tax but does not reduce the owner's bill) and class 4d(1) affordable rates. Measured: non-TIF, non-4d apartment parcels pay a median 20.97 per $1,000 of pay-2026 market value, the full class 4a rate (Ramsey County parcel layer, TotalTax1 / EMVTotal1). Buildings with 4d units or in a TIF district are flagged is_subsidized and left out of the backtest. |
| rent_per_unit_month | 1,669 | UNREVIEWED: Zillow ZORI all homes (smoothed), Saint Paul MN city series, October 2026 = $1,517.52 (files.zillowstatic.com/research/public_csvs/zori/City_zori_uc_sfrcondomfr_sm_month.csv, downloaded 2026-11-24) x 1.10 new-construction premium (Census SOMA Q4 2025 median asking rent of new apartments / US ZORI all homes; data/defaults/fix_round_research.md) = $1,669. Round 1 used ACS B25111 built-2020+ median gross rent ($1,626), which includes subsidized units. |
| cost_index | 1.16 | UNREVIEWED: HUD 2024 Total Development Cost limits, Saint Paul locality, walk-up 2-BR housing cost cap $184,987 / median of 388 localities = 1.160 (data/defaults/hud_cost_index.csv, HUD TDC file page 53). |
| cost_index_elevator | 1.161 | UNREVIEWED: HUD 2024 Total Development Cost limits, Saint Paul locality, elevator 2-BR housing cost cap $218,893 / median of 388 localities = 1.161 (data/defaults/hud_cost_index.csv, page 53). |
| union_factor | 1 | UNREVIEWED: no prevailing wage on private market-rate housing assumed. St. Paul applies prevailing wage to projects with city financial assistance, which the model does not price. |
| cap_rate | 0.0475 | UNREVIEWED: rule 1 (Northmarq, Class A figure; stated as a range, so its low end). Northmarq Market Insights Q2 2026, Minneapolis-St. Paul multifamily (latest; no Q3 2026 report found on 2026-11-24), p.4: 'The average cap rate in 2026 is 5.3%, with Class A assets trading in the high-4% to mid-5% range' (p.1: 'Class A acquisitions in the high-4% to mid-5% range'). Low end 'high-4%' read as 4.75% (https://www.northmarq.com/sites/default/files/docs/NMMarketInsights-Q22026-Minneapolis.pdf). Round 1 used the 5.3% all-class average. |
| housing_units | 1.331e+05 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, St. Paul city, MN (place 2758000): 133,051 (MOE +/-991), from Census summary file acsdt5y2024-b25001.dat. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 5.8% return on cost.
