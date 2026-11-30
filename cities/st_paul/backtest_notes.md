# Saint Paul, MN: baseline backtest notes (2026-11-23)

UNREVIEWED. All config values and the zoning rules are agent-built and unchecked.

## Headline
- **The baseline model finds no feasible project anywhere in St. Paul.** None of the 85 screened
  recent sites, and none of today's 59,634 candidates, reach the 6% return on cost. This holds even
  with hard costs 15% lower.
- On the 85 recent sites the model's ROC has a median of 1.29% and a maximum of 3.37%. Across all
  candidates the median is -0.31%, the 99.9th percentile 2.99% and the maximum 3.44%.
- Because the baseline feasible stock is 0, the implied build-out period cannot be computed: the
  conversion ratio is undefined.
- Reform run: 0 newly feasible units, so 0 units/year. The evidence ceiling is 665/yr and does not bind.
  Land release channel: 3,126 vacant or underused parcels in housing zones (2,373 vacant). Their tax
  rises by a median 3.2% of land value per year.

## 1. Parcels
- 83,420 parcels from the Ramsey County OpenData layer 12 with `SiteCityName = 'SAINT PAUL'`
  (municipal codes 01-17). All IDs are unique. This is in line with the ~83-87k parcels expected for
  the city, and it is the same filter LVTShift uses.
- Shares filled: year built 92.9%, existing units 89.0% (LivingUnit, residential land uses only),
  lot area 100% (98.5% assessor `ParcelSquareFeet`, 1,266 filled from the polygon), zone 99.999%,
  block group 100%. Block group with an ACS rent: 78.4% (334 of 471 Ramsey block groups have a
  B25064 estimate).
- Values are Minnesota EMV, which is full market value: assessment 2025, taxes payable 2026. No
  ratio conversion is needed.
- Flags: 7,145 condo parcels (each condo unit is its own parcel with a token $1,000 land value),
  3,451 exempt.

## 2. Recent projects vs permits
- Assessor: **88 parcels of 5+ units built 2016-2025, holding 8,152 units** (815/yr). Hotels are
  excluded, because LivingUnit is used only for residential land uses. The 88 include 5 assisted
  living, 1 fraternity and 1 mixed-use parcel.
- Census BPS, 5+ unit permits for St. Paul (place 58000): **10,001 units permitted 2016-2025**
  (10,811 permitted 2014-2023, which allows for a 1-2 year completion lag). The assessor count is
  about 75-82% of permits. Known gaps:
  - **Condo buildings are missing.** Their units are separate 1-unit parcels.
  - **19 "APT OR COMPLEX 100+" parcels have no LivingUnit.**
  - **Some projects are split across parcels.** 2215 Hillcrest / Ford Pkwy / 2200 Ford Pkwy each
    carry 97 units, which looks like one building counted three times (+194). 1845 University Ave W
    has 234 units on a 6,534 sq ft parcel.
  - **Permitted projects can lag or never be built.**

| Year | BPS 5+ units permitted | Assessor projects built | Assessor units built |
|---|---|---|---|
| 2016 | 836 | 10 | 942 |
| 2017 | 270 | 7 | 442 |
| 2018 | 679 | 7 | 520 |
| 2019 | 1,493 | 6 | 801 |
| 2020 | 2,034 | 9 | 481 |
| 2021 | 2,020 | 12 | 1,663 |
| 2022 | 1,062 | 8 | 851 |
| 2023 | 1,144 | 13 | 1,381 |
| 2024 | 253 | 8 | 517 |
| 2025 | 210 | 8 | 554 |

Permits collapsed after 2022 (253 in 2024, 210 in 2025), which overlaps with rent stabilization
(below) and with higher interest rates.

## 3. Recall (outputs/backtest.json)
- Projects 88, units 8,152.
- Share in a by-right zone: **100%**. Recent projects sit in T3 (27), T2 (22), RM2 (10), F5 (7),
  B5 (6), T4 (5), T3M (4), F6 (3), and one each in F2, H2, ITM and RM1.
- Share that fits a prototype: **100%**. Share feasible at baseline: **0%**. Share feasible with
  low costs: **0%**.
- Median model/actual units: **1.79**. The model usually overbuilds: on large lots it puts a 3-story
  walk-up over the whole lot, with no FAR in T4 and FAR 3.0 in T2/T3.
- Exclusions: 85 candidates, 3 `not_underbuilt`. The 3 are the Ford parcels with land value $0,
  which `as_vacant` can't judge.

## 4. Spot checks
Rent is the model's neighborhood rent: city $1,626 × the block-group index.

**Closest to feasible.** The model found no project; these three have the highest ROC.

| Address | Zone | Lot sq ft | Actual units | Model | ROC | Why not feasible |
|---|---|---|---|---|---|---|
| 380 Randolph Ave (2021) | T2 | 290,545 | 243 | walk-up, 863 units | 3.37% | Highest rent index (rent $2,429, 1.5× cap) still short. Model units 3.6× actual, because it covers the 6.7-acre lot. |
| 2700 University Ave W (2016) | T4 | 168,142 | 198 | mid-rise, 824 | 2.90% | Rent $2,216. TIF district 0319-0 (subsidy not modeled). |
| 777 Berry St (2019) | T3 | 156,816 | 241 | walk-up, 460 | 2.81% | Rent $2,216. The model can't use a mid-rise in T3: its 60 ft prototype exceeds the 55 ft limit. |

**Missed.**

| Address | Zone | Lot sq ft | Actual units | Model | ROC | Why |
|---|---|---|---|---|---|---|
| 411 Lexington Pkwy N (2023) | T4 | 88,862 | 304 | mid-rise, 428 | 1.47% | City rent $1,626 (its block group has no ACS rent). Cost about $323k/unit before land, against an assessor EMV of $181k/unit for recent buildings. |
| 337 W 7th St (2021) | T3 | 26,572 | 192 | walk-up, 72 | 0.18% | Block-group rent index at the 0.7 floor (rent $1,172). The 55 ft T3 limit allows only a walk-up, while the real building is roughly 6-7 stories (T3 allows 90 ft by CUP). |
| 800 Cretin Ave S (2022, Ford site) | F5 | 115,434 | 230 | mid-rise, 414 | 1.11% | Rent $1,449. TIF district 0322-0 (Ford site), not modeled. |

## 5. Why the model finds nothing (largest first)
1. **Taxes on cost.** The pro forma taxes the new building on its development cost (hard × 1.35).
   At 20.97 per $1,000 that is about $6,800 per unit per year. Recent St. Paul apartments are
   assessed at a median EMV of $181k/unit and pay a median $3,292/unit in total tax (the 80 recent
   parcels built 2016-2024, pay-2026). So the model roughly doubles the actual tax, and St. Paul's high effective
   rate (2.1%) makes this decisive.
2. **Rent.** The ACS "built 2020 or later" median gross rent ($1,626) includes subsidized and
   income-restricted units, of which St. Paul built many. Sensitivity on the recent sites (scratch
   run; config unchanged):

   | City rent multiplier | City rent | Median ROC | Share feasible | Share feasible, low costs |
   |---|---|---|---|---|
   | 1.25× | $2,032 | 2.1% | 0% | 0% |
   | 1.5× | $2,439 | 3.0% | 1% | 13% |
   | 2.0× | $3,252 | 4.7% | 21% | 42% |

   Rent alone can't close the gap.
3. **Costs and subsidy.** With wage index 1.204, the total development cost before land is about
   $323k per 800 sq ft unit. 17 of the 88 recent projects (19%) sit in TIF districts, and many
   used LIHTC or other public money. The model prices none of that.
4. **Prototype heights.** The 60 ft mid-rise doesn't fit St. Paul's common 55 ft (T3) and 50 ft
   (RM2) limits, and the 30 ft B-district base height excludes even the 35 ft walk-up. Most real
   T3/RM2 projects are 4-6 stories.

## 6. Data problems and assumptions
- **Assessed land on built sites is post-development.** Ramsey values apartment land at about
  $20,000 per unit (median land/unit $20,000 on recent projects), so "as vacant" land values are
  set by the finished project.
- **The Census API key from LVTShift's .env was rejected (Invalid Key).** Block-group rents
  (B25064), city rent (B25111) and housing units (B25001) come from the ACS 2024 5-year
  table-based summary files on www2.census.gov.
- **Some tax-rate pieces are not modeled.** Tax rate 20.97 is the class 4a rate in the St. Paul
  (C) watershed area. Class 4d(1) affordable housing (0.25% class rate) and TIF are not modeled.
  The reform splits market value at a uniform rate, ignoring Minnesota class rates (homestead 1%,
  commercial 1.5-2% plus state general tax).
- **LVTShift filter not applied.** I did not apply LVTShift's filter (it drops TIF and exempt
  parcels from its tax base). All parcels are kept, and exempt ones are flagged.
- **H1/H2 unit caps aren't encoded.** The rules schema can't hold a per-lot unit cap (see
  zoning/notes.md), so most of the 59,634 candidates are H1/H2 lots sized for 3-6 unit walk-ups.

## Rent stabilization (recorded, not modeled)
- **Original ordinance.** Approved by voters in November 2021 (Chapter 193A). It capped annual rent
  increases at 3% with no new-construction exemption and took effect 2022-05-01.
- **2022 amendment.** Ord 22-37 (adopted September 2022, effective 2023-01-01) exempted new
  construction for 20 years, among other changes.
  Source: https://www.stpaul.gov/sites/default/files/2022-10/Ord%2022-37%20Amendments%20for%20Jan%201.pdf
- **Later rollbacks.** Press reports from 2024-2025 describe further council votes. One extends the
  exemption to all buildings built after 2004 (Fox 9, KSTP, Axios Twin Cities, May 2025); another
  extends the new-construction exemption to 30 years. The reports conflict on what passed and
  when, so check the final ordinance.
- **Timing.** The 5+ unit permit drop from about 2,000/yr (2020-21) to 1,062 in 2022 and about
  230/yr in 2024-25 overlaps the ordinance and its amendments. The ordinance could depress
  expected rents relative to an uncapped market, which the model (today's market rents) doesn't capture.

---

# Final run (b28b418), 2026-11-24

UNREVIEWED. Model frozen at commit b28b418; no shared code changed. Inputs were set by the
SKILL.md rules before the run, not tuned to backtest results.

## Inputs (and what changed since round 1)
| Input | Final run | Round 1 |
|---|---|---|
| Cap rate | 4.75%, rule 1: Northmarq Q2 2026 Minneapolis-St. Paul (latest), Class A "high-4% to mid-5%", low end | 5.3% all-class average |
| Threshold | 5.75% (cap rate + 1 pt) | 6% |
| Rent | $1,669 = Zillow ZORI Saint Paul, Oct 2026 ($1,517.52) x 1.10 | $1,626 ACS B25111 built 2020+ |
| Costs | HUD 2024 TDC, Saint Paul: walk-up 1.160, elevator 1.161 | BLS wage index 1.204 |
| Assessed-to-cost | measured by shared code: 0.468 from 45 recent market-rate buildings | not used (taxed at full cost) |
| Tax rate | 20.97 / $1,000 (class 4a, unchanged); now with Minnesota classes: homestead 16.31, non-homestead single 17.34, commercial 34.55, mixed use 24.52, 4d affordable 4.37, co-op 17.33 (measured medians of pay-2026 bill / EMV) | one uniform rate |
| New building class | apartment (4a) | n/a |
| Abatement | 0 (no routine abatement; observed apartment bills are the full 4a rate) | n/a |
| Zoning | H1/H2 per-lot caps of 4 / 5 units added (`max_units_per_lot`, base code values) | not encoded |

Parcels: added `tax_class`, `is_subsidized` (4d units, i.e. class rate below 1.2%, or any TIF
district) and `project_id` (same owner, year built and repeated unit count of 20+, within 300 m;
joins the four Highland Bridge parcels). Hotels, assisted living and nursing homes now have their own
`property_category`. No master/aggregate parcels exist in the Ramsey layer. Notebook rebuilt from the
template with shared code only (`fetch_block_group_rents(..., cache_dir=data)`, `run_city`,
`write_outputs`, `backtest`); the summary-file rent workaround and the `as_vacant` spot-check cell are
gone. Generator: `make_notebook.py`; class logic: `stp_classes.py`.

## Results
- Recall (outputs/backtest.json): 47 market-rate projects, 3,793 units, tested. Left out: 37
  subsidized (4d or TIF), 5 not housing (assisted living), 0 exempt. 100% in a by-right zone, 97.9%
  fit (Highland Bridge has no assessed value yet), **12.8% feasible at base costs, 17.0% at low
  costs**. Median model/actual units 1.42. ROC on recent sites: p10 3.40%, p50 3.84%, p90 5.92%,
  max 6.61%.
- Calibration: 59,372 candidates (candidate ROC p50 3.23%). 265 parcels / 4,452 units feasible
  today; actual 379 units/yr, so 8.5% a year, implied build-out 11.7 years.
- Reform: **534 units/yr** (range 144-648 for hard costs +15% / -15%), evidence ceiling 665/yr,
  does not bind. 433 newly feasible parcels, 5,345 units. Most parcels are H1/H2 lots (344 parcels,
  1,396 units: 4-5 unit buildings replacing single-family homes); the largest unit counts are B4 (1,138),
  T4 (513), RM2 (490), IT (406). 68% of newly feasible parcels sit in block groups at the 1.5x rent cap.
  Units are gross: the newly feasible parcels hold 691 existing units (one B4 parcel alone holds a
  230-unit 1889 building), so net about 465/yr.
- Land release: 3,126 vacant or underused parcels in housing zones (2,373 vacant); the reform raises
  their tax by a median 3.07% of land value a year.

## Three found (feasible at baseline)
| Address | Zone | Actual | Model | ROC |
|---|---|---|---|---|
| 380 Randolph Ave (2021) | T2 | 243 | walk-up 863 | 6.61% |
| 735 Cleveland Ave S (2016) | T2 | 53 | walk-up 100 | 6.41% |
| 1509 Marshall Ave (2022) | T3 | 60 | walk-up 62 | 6.03% |

All three get the top block-group rent index ($2,450-2,500). 1515 / 1525 Marshall (12 units each) and
304 Snelling (89) also pass.

## Three missed
| Address | Zone | Actual | Model | ROC | Why |
|---|---|---|---|---|---|
| 337 W 7th St (2021) | T3 | 192 | walk-up 72 | 2.76% | Block-group rent at the 0.9 floor ($1,502); 55 ft T3 base height, real building about 6-7 stories (CUP height). |
| 460 Wacouta St (2021) | B5 | 142 | walk-up 124 | 3.25% | Lowertown block group at the rent floor ($1,502); downtown block-group medians reflect older and subsidized stock, not new Class A rents. |
| 470 Lexington Pkwy S (2023) | RM2 | 113 | low-rise 41 | 3.16% | RM2 50 ft and FAR 1.5 (surface-parking FAR) cut the building to a third of its real size; real project likely used structured-parking FAR or a variance. |

## Why projects are missed (largest first)
1. **Rent.** ZORI all-homes x 1.10 ($1,669) is low for new Class A St. Paul product, and the
   block-group index sends downtown, West 7th and Lowertown sites to the 0.9 floor. The 6 found sites all
   sit in high-index block groups.
2. **Tax rate.** St. Paul's 2.1% effective rate on class 4a market value takes about 15-20% of NOI
   even at 0.47 x cost.
3. **Envelope.** RM2/T3 heights and surface-parking FAR caps shrink real 5-7 story projects.
4. **Rent stabilization** (not modeled) and the 2023-25 permit collapse.

---

# Post-freeze re-run, 2026-11-24

UNREVIEWED. Shared code changed after b28b418 (uncommitted on `feat/build-pipeline`): proportional
headline, net units, project size cap, subsidized / non-housing screen, assessed-to-cost on merged
projects, rent ceiling 1.25x (was 1.5x). **No inputs changed** in `config.yaml`; no
`max_project_units` added (the measured 243 units is 380 Randolph Ave, a real 2021 building).
Notebook: the `measure_assessed_to_cost(parcels, ...)` call was removed (API now takes projects);
the run cell prints `result.calibration` and `result.baseline_stock` instead
(`make_notebook.py` updated, notebook rebuilt and re-executed headless).

## Before -> after
| Result | Final run (b28b418) | Post-freeze |
|---|---|---|
| Share feasible, base / low cost | 12.8% / 17.0% | **0.0% / 14.9%** |
| Median model / actual units | 1.42 | 1.27 |
| Recent-site ROC p50 / p90 / max | 3.84 / 5.92 / 6.61% | 3.85 / 5.00 / 5.18% |
| Candidates | 59,372 | 59,035 (3,029 subsidized, 40 not housing now screened out) |
| Feasible today, base (net units) | 4,452 (265 parcels, gross) | **0** |
| Feasible today, low cost (net) | n/a | 11,789 |
| Newly feasible, base (net) | 5,345 gross (about 4,650 net) | 1,788 |
| Newly feasible, low / high cost (net) | 6,483 / 1,435 gross | 3,312 / 0 |
| Increase (newly / today) | n/a | base n/a (nothing today); low +28% |
| Market-rate units built per year | 379 | 379 |
| Largest recent project (size cap) | none | 243 units, measured |
| Assessed-to-cost | 0.468 (45 buildings) | 0.462 (44 projects) |
| Headline | 534/yr (144-648) | **179/yr (0-179)** |
| Method | 10-year spread | base: 10-year spread fallback (nothing pencils today); low: proportional; high: zero |
| Evidence ceiling | 665/yr, does not bind | 665/yr, does not bind |

## Why it moved
1. **Rent ceiling 1.25x.** The found sites all drew block-group rents of $2,450-2,500 under the
   1.5x ceiling; 1.25x caps them at about $2,086. 735 Cleveland Ave S (model 100 units, no size
   change) fell from 6.41% to 5.18%; the best recent site is now below the 5.75% threshold, so
   no recent project and no parcel today pencils at base costs.
2. **Size cap.** 380 Randolph's model project dropped from 863 walk-up units to 243 (low-rise),
   ROC 6.61% -> 5.04%.
3. **Net units and screen.** Subsidized (TIF / 4d) and non-housing parcels are no longer candidates;
   units are net of existing homes.

## Issues to flag
- **Headline is not monotone in cost.** Base costs fall back to the 10-year spread (1,788 / 10 =
  179/yr) because nothing pencils today, while low costs use the proportional method
  (379 x 28% = 107/yr). The lower-cost case gives fewer units per year than the base case, and the
  fallback is triggered by a knife edge (base-cost feasible stock exactly 0, low-cost 11,789).
  The base headline should be read with low confidence; the proportional low-cost figure (107/yr)
  is arguably the better-grounded number.
- **Model now finds 0% of recent projects at base costs** while 379 market-rate units a year were
  actually built. The base case is too pessimistic for St. Paul; the main suspects are the 1.25x
  rent ceiling (new Class A rents near Grand / Randolph / Marshall run above $2,086) and the 2.1%
  tax rate.
- **`left_out` in the calibration block** (10 not housing, 23 exempt, 51 subsidized = 84) does not
  match the backtest's own 47 tested projects (round 1 left out 42). `city_history` counts window
  parcels with unknown unit counts as well as 5+ unit ones, so exempt and non-housing parcels with
  no `LivingUnit` (churches, schools, hotels) are counted. The backtest recall reports this
  city-history figure rather than its own exclusions.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| st_paul | 0%/15% → 0%/2% | 0 → 0 | 1,788 → 0 | – → – | $1,669 → $1,678 | 179 → 0 (0–665)  | fallback → fallback |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| st_paul | 0%/2% → 49%/91% | 0 → 36,955 | 0 → 18,997 | – → +51% | $1,678 → $2,212 | 0 → 195 (62–665)  | fallback → prop |

Rent level: 1.32 x the Zillow-based new-build rent ($1,669 -> $2,200), so that 50% of 46 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate ma
