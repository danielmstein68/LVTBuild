# Minneapolis, MN: construction from a land value tax shift

**Cost channel: about 165 extra units per year** (range 41–291 across hard costs ±15% and the conversion slope ±1 standard error).

Evidence ceiling: 1,081 units/year (does not bind).

**At today's market: about 8 extra units per year** (range 2–15). In 2024–2025 the city permitted 90 market-rate units a year in the zones the model covers (10 projects), against 1,760 a year over the last ten years, the pace behind the headline above. Same curve and margins, level set to the recent pace. Few projects stand behind it, so read it as a low-market floor, not a forecast.

Method: every candidate parcel gets a yearly chance of being built that rises with how well its best project pencils (each extra point of return on cost makes building 1.23x as likely), set so that today the chances add up to the city's actual pace in the zones the model covers, 1,760 units a year. The headline is how much the reform raises those chances, times the units.

The range covers two uncertainties. Costs: the same curve at hard costs ±15% (lower costs raise every parcel's chance of building, so the reform's boost is larger too). The conversion slope: how sharply building responds to margin, ±1 standard error of its estimate; while the slope comes from few backtests, this is the larger of the two.

## By cost case (units net of homes replaced)

| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | Units per year |
| --- | --- | --- | --- | --- |
| hard costs -15% | 196,292 | 27,593 | 230.1 | 230.1 |
| base costs | 105,246 | 35,802 | 165.4 | 165.4 |
| hard costs +15% | 40,972 | 16,072 | 126.4 | 126.4 |
| conversion slope -1 s.e. | 105,246 | 35,802 | 40.9 | 40.9 |
| conversion slope +1 s.e. | 105,246 | 35,802 | 290.6 | 290.6 |

## Developable capacity (zones that allow apartments by right)

Zoning allows about **426,538 more homes** than are built today on developable parcels (703,064 zoned, 109,207 existing). Zoned capacity is the most units any model building fits within each parcel's zoning limits; by zone in `capacity_by_zone.csv`.

| Parcels | Count | Zoned units | Existing units | Additional units |
| --- | --- | --- | --- | --- |
| Underbuilt (candidates) | 19,474 | 455,291 | 36,148 | 419,143 |
| Built close to the limit | 2,929 | 247,773 | 33,981 | 7,395 |
| Too small for any model building | 32,861 | 0 | 39,078 | 0 |

Not counted as additional: 1,673 parcels built close to the limit whose units are unknown (mostly commercial buildings worth more than their land); zoning allows 213,884 units there.

From capacity to building (units, net of homes replaced):

- additional capacity: 426,538
- on candidate (underbuilt) parcels: 419,143
- feasible today: 105,246
- newly feasible under the reform: 35,802

Left out as not developable: 25,289 condo, 4,635 exempt, 1,487 recent construction, 881 subsidized, 408 not housing, 188 no land value, 1 no lot area parcels.

**Small homes:** in zones that allow a few homes per lot but no apartment buildings, 38,685 lots could hold about 75,857 more homes than they do today (zoning's per-lot limit less the homes on each lot). The cost channel doesn't price these, so they aren't in the funnel.
42,922 parcels are in zones without by-right apartments (most: UN1_BFI1 (40,294), PR2_BFPR (808), UN1_BFPA (474), PR1_BFC6 (243), PR2_BFC6 (152)). Some allow a few homes per lot, which the model's apartment buildings don't size, so they aren't counted above.

## Calibration from the city's own recent building

- Market-rate units permitted per year (last 10 years, Met Council permit survey): 1,874, of which 1,760 in zones the model covers (the pace the headline is set to)
- Coverage of recent building (units): 94% in zones the model covers; 6% zones where apartments aren't allowed by right. Most units outside covered zones: PR1_BFT10 (327), PR1_BFC6 (231), PR1_BFT15 (210), PR2_BFC6 (209), PR2_BFPR (94)
- Largest recent project: 610 units (measured); no model project is larger
- New buildings assessed at 0.49 x development cost (measured, 118 projects)
- Rent level: 1.19 x the Zillow-based new-build rent ($1,924 -> $2,297), so that 50% of 152 recent market-rate projects, re-run as vacant lots, pencil today
- Conversion curve: slope 0.21 ± 0.18 per point of margin (shared slope; no city estimate; responsiveness 1), level set to the city's pace
- Recent projects left out as not market-rate: 3 not housing, 22 exempt, 48 subsidized

## Parcels screened

| Result | Parcels |
| --- | --- |
| candidate | 19,474 |
| no_zone | 14 |
| zone_not_in_rules | 0 |
| no_by_right_multifamily | 42,908 |
| exempt | 4,635 |
| subsidized | 881 |
| not_housing | 408 |
| condo | 25,289 |
| recent_construction | 1,487 |
| no_lot_area | 1 |
| no_land_value | 188 |
| no_fit | 32,861 |
| not_underbuilt | 2,929 |

## Rents and parking (candidate parcels)

- Rent: 100% by ZIP-code rent (Zillow ZORI), 0% by the city rent; median $2,291 per unit per month.
- Parking: 0% of candidates' best projects need parking; 0 park on the surface ($10,000/space), 0 in structures ($33,300/space).
- Stairs: 13,286 candidates' best projects are small enough for a single exit stair (up to 3 stories, 4 units a story), which frees about 194 sq ft a floor.

## Land release channel (descriptive, no unit estimate)

23,256 vacant or underused parcels sit in zones that allow housing (2,077 vacant). The reform raises the tax on 23,256 of them, by a median 0.91% of land value per year.

## Taxes (per $1,000 of value)

- Current: 18.99; reform: land 39.78, buildings 9.94
- Cap: none
- Rates by class: residential_homestead 14.80, residential_single 15.48, commercial 33.72, low_income_rental 3.87, cooperative 12.17
- Levies outside the cap: 0.00

## Inputs

| Input | Value | Source |
| --- | --- | --- |
| current_millage | 18.99 | UNREVIEWED: 18.99 = median observed full bill (TOT_NET_TAX, all jurisdictions, excl. special assessments) / county market value (MKT_VAL_TOT) for 257 non-exempt APARTMENT parcels built 2016-2023 (Hennepin County parcel layer; IQR 18.92-18.99; lower values are 4d affordable class or TIF-era parcels). Matches the statutory build-up: effective rate on a new market-rate apartment (Minnesota class 4a, class rate 1.25% of market value, Minn. Stat. 273.13 subd. 25). Full bill = 1.25% x total local NTC rate 138.070% (Minneapolis, school district 001, watershed 0; county 38.988%, city 70.682%, schools 22.843%, metro 2.019%, other special districts 3.538%) + school referendum market-value rate 0.14357% = 1.7259% + 0.1436% = 1.8695% of market value = 18.69 per $1,000. Source: Hennepin County 2025-2026 (payable 2026) tax rate card, page 1 (hennepin.us .../taxing-district-information/2026-tax-rates-card.pdf; marked "Proposed", 10/20/2025). Other Minneapolis watershed columns give 18.86-18.95. Apartments do not pay the state general levy or fiscal-disparities area-wide rate (commercial/industrial only). The observed median sits slightly above the proposed-card figure (final rates and watershed columns). Not copied from LVTShift (which models net tax capacity, not a market-value rate). |
| reform_ratio | 4 | UNREVIEWED: LVTShift cities/minneapolis/model.ipynb, MODEL_TYPE 'split_rate:4.0' (tc_land_improvement_ratio = 4). LVTShift applies the split to net tax capacity components; here it is applied to market value at the effective apartment rate. |
| abatement_share | 0 | UNREVIEWED: Minneapolis has no routine abatement for market-rate apartments (no MFTE/CRA-type program). Measured: recent market-rate APARTMENT parcels pay a median 18.99 per $1,000 of market value, the full class 4a rate (see current_millage). Affordable buildings get the 4d class rate instead; they are flagged is_subsidized and left out of the backtest. TIF redirects the tax but does not reduce the owner's bill. |
| rent_per_unit_month | 1,924 | UNREVIEWED: Zillow ZORI all homes (smoothed), Minneapolis MN city series, October 2026 = $1,748.97 (files.zillowstatic.com/research/public_csvs/zori/City_zori_uc_sfrcondomfr_sm_month.csv, downloaded 2026-11-23) x 1.10 new-construction premium (Census SOMA Q4 2025 median asking rent of new apartments $2,034 / US ZORI all homes $1,856; data/defaults/fix_round_research.md) = $1,924. Round 1 used ACS B25111 built-2020+ gross rent ($1,709), which includes subsidized units. |
| cost_index | 1.177 | UNREVIEWED: HUD 2024 Total Development Cost limits, Minneapolis locality, walk-up 2-BR housing cost cap $187,845 / median of 388 localities $159,532 = 1.177 (data/defaults/hud_cost_index.csv, HUD TDC file page 53). |
| cost_index_elevator | 1.171 | UNREVIEWED: HUD 2024 Total Development Cost limits, Minneapolis locality, elevator 2-BR housing cost cap $220,722 / median $188,497 = 1.171 (data/defaults/hud_cost_index.csv, page 53). |
| union_factor | 1 | UNREVIEWED: default; Minneapolis applies prevailing wage to city-financed projects, not to private market-rate housing as a rule. |
| fees_per_unit | 4,434 | UNREVIEWED: development fees on each new unit = Metropolitan Council sewer availability charge $2,485 (2026 rate, one SAC per apartment unit; metrocouncil.org 2026 Rates and Fees; SAC Procedure Manual Jan 2026; the 20% apartment discount the manual describes is not applied) + Minneapolis parkland dedication fee $1,948.50 per non-exempt new unit (as of April 1, 2024; City of Minneapolis Parkland Dedication Ordinance FAQ). Minneapolis's own sewer/water availability charges were not found and are not included. SAC credits for units demolished on site are not modeled. See docs/minnesota_development_law.md. |
| cap_rate | 0.0475 | UNREVIEWED: SKILL.md cap-rate rule 1 (Northmarq, low end of the stated Class A range). Northmarq Market Insights Q2 2026, Minneapolis-St. Paul multifamily, p.4: "The average cap rate in 2026 is 5.3%, with Class A assets trading in the high-4% to mid-5% range" (same range on p.1). No single Class A figure is stated, so the low end of the range is used: "high-4%" read as 4.75%. (northmarq.com/sites/default/files/docs/NMMarketInsights-Q22026-Minneapolis.pdf; copy in data/code/northmarq_q22026_mpls.pdf). Round 3 used the range midpoint (5.1%). |
| housing_units | 2.162e+05 | UNREVIEWED: ACS 2024 1-year, table B25001 total housing units, Minneapolis city (place 2743000) = 216,155 (MOE +/-5,422). The 2024 5-year estimate is 209,080. |

Sliders: θ = 0.5, responsiveness = 1. Feasibility threshold (for reporting) = 5.8% return on cost.
