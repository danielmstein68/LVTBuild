# South Bend, IN: construction from a land value tax shift

**Cost channel: about 0 extra units per year** (range 0–0 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 239 units/year (does not bind).

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.21x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 118 units a year. The headline is how much the reform raises those chances, times the units.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 9,747 | 0 | 0.0 | 0.0 |
| base costs | 546 | 0 | 0.0 | 0.0 |
| hard costs +15% | 0 | 0 | 0.0 | 0.0 |
| conversion slope -1 s.e. | 546 | 0 | 0.0 | 0.0 |
| conversion slope +1 s.e. | 546 | 0 | 0.0 | 0.0 |

## Calibration from the city's own recent building

- Market-rate units built per year (last 10 years): 118, of which 118 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 100% in zones the model covers
- Largest recent project: 372 units (measured); no model project is larger
- New buildings assessed at 0.45 x development cost (measured, 9 projects)
- Rent level: 1.31 x the Zillow-based new-build rent ($1,381 -> $1,805), so that 50% of 10 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate may be off, or recent projects had help the data doesn't show (abatements, subsidy)
- Conversion curve: slope 0.19 ± 0.19 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 0 not housing, 0 exempt, 1 subsidized (plus 7 with no unit count)

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 1,613 |
| no_zone | 27 |
| zone_not_in_rules | 2,335 |
| no_by_right_multifamily | 39,587 |
| exempt | 722 |
| subsidized | 1 |
| not_housing | 18 |
| condo | 1,225 |
| recent_construction | 184 |
| no_lot_area | 0 |
| no_land_value | 162 |
| no_fit | 42 |
| not_underbuilt | 1,005 |

## Rents and parking (candidate parcels)

- Rent: 98% by ZIP-code rent (Zillow ZORI), 2% by the city rent; median $1,709 per unit per month.
- Parking: 0% of candidates' best projects need parking; 0 park on the surface ($10,000/space), 0 in structures ($33,300/space).

## Land release channel (descriptive, no unit estimate)

1,170 vacant or underused parcels sit in zones that allow housing (721 vacant). The reform raises the tax on 0 of them, by a median 0.00% of land value per year.

## Taxes (per $1,000 of value)

- Current: 43.23; reform: land 112.81, buildings 28.20
- Cap: 2.0% of value
- Caps by class: homestead 1.0%, rental 2.0%, other 3.0%
- Rates by class: homestead 22.60, other 45.98
- Levies outside the cap: 3.25

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 43.23 | UNREVIEWED: levies that the reform splits, per $1,000 of gross AV, district 026 South Bend-Portage (85% of city parcels), pay 2026. DLGF 2026 Budget Order, St. Joseph County, p.3: gross district rate 4.9445 per $100 (= 49.445 per $1,000), minus SBCSC referendum funds 0.3460 per $100 (operating 0.3087 + debt 0.0373, which sit outside the cap) = 45.985 per $1,000 of net AV; times 0.94 for the SEA 1-2025 6% pay-2026 deduction on 2%-cap property (DLGF memo 2026-05-27) = 43.23 per $1,000 of gross AV. https://www.in.gov/dlgf/files/2026-reports/2026-budget-orders/St-Joseph-260114-2026-Budget-Order.pdf ; derivation in data/defaults/inputs_research.md section 5. The 2% cap below binds, so the effective bill on a new apartment building is 2.0% + 0.325% = ~23.3 per $1,000. This is the default-class (rental, 2% cap) rate; homestead and other classes are in class_millage. |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/southbend/model.ipynb, land_improvement_ratio=4 (4:1 split-rate) |
| cap_pct | 2 | UNREVIEWED: fallback cap for parcels with no tax_class (only exempt parcels, which are untaxed). Indiana circuit breaker 2% of gross AV for residential property (IC 6-1.1-20.6; DLGF Circuit Breaker Caps fact sheet Nov 2025, https://www.in.gov/dlgf/files/user-guides/251113-Fact-Sheet-Circuit-Breaker-Caps.pdf). |
| outside_cap_millage | 3.25 | UNREVIEWED: SBCSC referendum operating 0.3087 + referendum debt 0.0373 = 0.3460 per $100 of net AV, outside the circuit breaker (DLGF 2026 Budget Order, St. Joseph County, p.3; DLGF fact sheet: referendum levies are exempt from the caps), times 0.94 net-to-gross for the pay-2026 deduction = 3.25 per $1,000 of gross AV. Matches the ~3.3 per $1,000 the LVTShift notebook models. |
| abatement_share | 0 | UNREVIEWED: measured. Of the 10 recent market-rate projects, only 230 Sycamore St carries an abatement deduction (Comm Abat-Alt#12, $9.11M of $25.43M improvement AV, 36%); mean across projects 0.04 of AV. But Indiana's abatement lowers net AV while the 2% circuit breaker is on gross AV: at 230 Sycamore the uncapped bill on net AV ($16.4M x 45.985/1000 = $757k) still exceeds the 2% cap ($511k), so the abatement saves no tax. Effective abated share of the tax ~0. Abatement is not routine here. |
| rent_per_unit_month | 1,381 | UNREVIEWED: Zillow ZORI all homes, South Bend city, Oct 2026 (latest) $1,255 x 1.10 new-construction premium (Census SOMA Q4 2025 national new-apartment median asking rent $2,034 / US ZORI $1,856) = $1,381. Zillow City_zori_uc_sfrcondomfr_sm_month.csv (https://www.zillow.com/research/data/), per data/defaults/fix_round_research.md section 4. Round 1 used ACS B25111 built-2020+ median gross rent $1,470. |
| cost_index | 1.007 | UNREVIEWED: HUD 2024 public-housing TDC limits, South Bend locality (p.50), walk-up 2-BR HCC $160,660 / median of 388 localities $159,532 (data/defaults/hud_cost_index.csv). |
| cost_index_elevator | 1.009 | UNREVIEWED: HUD 2024 TDC limits, South Bend (p.50), elevator 2-BR HCC $190,176 / median $188,497 (data/defaults/hud_cost_index.csv). |
| union_factor | 1 | UNREVIEWED: no prevailing wage on private market-rate housing in Indiana (common construction wage law repealed 2015) |
| cap_rate | 0.06 | UNREVIEWED: SKILL.md cap-rate rule 1 (Northmarq, state fallback, low end of range). Northmarq has no South Bend metro report; its latest free report covering Indiana is Market Insights Q1 2026 Midwest (no Q2/Q3 2026 edition published as of 2026-11-24), Indianapolis section p.4: "Multifamily cap rates are generally between 6.0% and 6.5%", no Class A figure stated, so the low end 6.0% is used (https://www.northmarq.com/sites/default/files/docs/NMMarketInsights-Q12026-Midwest.pdf). Threshold = 6.0% + 1 point = 7.0%. |
| housing_units | 4.778e+04 | UNREVIEWED: ACS 2020-2024 5-year B25001_001 total housing units, South Bend city, 47,775 +/- 907, via https://api.censusreporter.org/1.0/data/show/acs2024_5yr?table_ids=B25001&geo_ids=16000US1871000 (fetched 2026-11-23) |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 7.0% return on cost.
