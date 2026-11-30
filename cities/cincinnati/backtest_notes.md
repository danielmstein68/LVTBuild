# Cincinnati, OH: baseline backtest notes (2026-11-23)

**UNREVIEWED.** Config values, the zoning rules table and the data choices below were made by an agent and
have not been checked. Run: `model.ipynb` (executed headless), outputs in `outputs/`.

## Headline
- **Recall:** 98 apartment projects of 5+ units got a certificate of occupancy in 2016-2025 (8,593 units).
  48% sit in a by-right multifamily zone in the rules table, 47% fit a prototype, **0% are feasible at baseline,
  base or low cost.** Median model/actual units for those that fit: 4.9x.
- **Calibration:** 6,180 candidate parcels today, **0 baseline-feasible units**, against 859 units/year actually
  built. Conversion rate and implied build-out years are undefined (division by zero).
- **Reform (summary.md):** 0 extra units/year (range 0-0); evidence ceiling 802/year does not bind. Taxes per
  $1,000: current 28.90; reform land 69.40, buildings 17.35. Land release: 5,492 vacant/underused parcels in
  housing zones (4,027 vacant), median tax increase 4.05% of land value per year.

The model finds nothing feasible in Cincinnati, before or after the reform. Candidate return on cost: median
-0.5% baseline (max 3.1%), -0.1% at low cost (max 4.1%), 1.0% under the reform at low cost (max 5.2%), all
below the 6% threshold. The recent projects re-run as vacant lots: median 0.1%, max 3.1%.

## Why nothing pencils (the main finding)
1. **The full Class II tax is very high relative to rent.** 28.90 per $1,000 of market value is 2.9% a year.
   The model taxes the new building at its full development cost (hard + soft, ~$330k per 800 sq ft unit for a
   walk-up), so property tax is about $9.5k per unit per year against about $11.6k of pre-tax NOI
   ($1,559 rent x 12 x 0.95 x 0.65). Hand check for a walk-up: (11.6k - 9.5k) / ~340k = ~0.6% ROC.
2. **In practice almost no new Cincinnati apartment building pays that tax**:
   - **Abatements are near-universal.** Of 87 recent projects with a building value on the tax roll, **64
     (74%; 4,696 units) pay less than 60% of the full-rate tax** on their appraised value (median ratio of
     actual tax bill to full-rate tax: 0.15 across all 98). 46 of 98 are within 100 m of a City CRA / LEED CRA
     commercial tax-abatement agreement (Cincinnati open data `m76i-p5p9`); 76 of 98 (78%) are flagged by one
     test or the other. Method: `ANNUAL_TAXES / ((MKTLND+MKTIMP) x 0.35 x 82.57 mills)`; a ratio below 0.6
     means most of the building is abated or exempt. Some low ratios may be LIHTC/exempt or a tax bill that
     lags a new building. The 15-year-ish CRA abatement on the building removes most of the bill that makes
     the model's projects infeasible.
   - **The auditor appraises new apartments far below cost.** Median improvement value per unit for projects
     completed 2016-2023 is about **$100k**, against ~$330k of development cost per unit in the model. So even
     unabated buildings are taxed on roughly a third of what the model taxes.
   Either point alone moves many projects toward feasibility; together they explain why the backtest finds
   none. The cost channel's reform result (0 units) inherits the same problem.
3. **Rent input.** $1,627 is the ACS median gross rent for all units built 2020 or later (any size,
   including tenant utilities), scaled by block group (median parcel rent $1,559). New Class A rents in the
   neighborhoods where projects cluster (OTR, downtown, Uptown, Oakley) are likely higher. Not changed: the
   brief says to use ACS.
4. **Cap rate** 6.75% is an all-class average; it is not used in baseline ROC (only for capitalization).

## Parcels and coverage
- 122,851 parcels in tax district `CINTI CORP-CINTI CSD` (CAGIS HAM_PARCELS, 122,908 records before removing
  57 duplicate AUDPTYIDs). I found no independent published parcel count to compare; the count matches the
  district filter LVTShift uses.
- Field coverage: lot area 100% (from geometry), zone 99.99%, block group 100% (rent estimate for 89.8%),
  year built 65.1%, existing units 54.5%, exempt and condo flags 100%.
- Values are MKTLND/MKTIMP, which CAGIS documents as **100% appraised (market) value**, so no 35% conversion
  was needed for values. The 35% Ohio assessment ratio was applied to the tax rate (82.57 mills on assessed
  value x 0.35 = 28.90 per $1,000 market).

## Data sources for year built and units (and their limits)
- CAGIS `NUM_UNITS` is empty and there is no year built. The Hamilton County Auditor's site
  (hcauditor.org / hamiltoncountyauditor.org, incl. the Building Information export and the
  ExemptAbatedTif2025.xlsx relief file LVTShift uses) **refused all connections** from this machine.
- Year built (older stock): geomarker-io/parcel `auditor_online_parcels` v0.2.1, a January 2024 scrape of
  the Auditor's online summary (residential classes; 97% of class-401 apartments, 39% of class-403).
- Recent projects: City building permits (`uhjb-xac9`), new-building permits with a CO date and a unit count:
  2,029 permits; 1,088 joined by PIN, 921 by coordinates, 20 unmatched. Year built = CO year; units = sum
  over permits on the parcel. Permits are deduplicated only by permit number; two permits for the same
  building (e.g. 999 Wareham Dr, 64 + 64 units with COs a month apart) may double count.
- 15 apartment parcels (classes 401-403) have a scraped year built of 2016 or later but no permit; they are
  not in the backtest.

## Recent projects vs Census Building Permits Survey (5+ unit buildings, Cincinnati city)
| Year | BPS bldgs | BPS units | Projects found (CO year) | Units found |
|---|---|---|---|---|
| 2016 | 9 | 564 | 8 | 762 |
| 2017 | 13 | 531 | 10 | 458 |
| 2018 | 13 | 624 | 5 | 522 |
| 2019 | 7 | 984 | 7 | 625 |
| 2020 | 32 | 718 | 8 | 1,361 |
| 2021 | 16 | 913 | 13 | 1,001 |
| 2022 | 11 | 676 | 10 | 604 |
| 2023 | 13 | 510 | 11 | 1,345 |
| 2024 | 2 | 89 | 13 | 1,006 |
| 2025 | 6 | 419 | 13 | 909 |
| **Total** | **122** | **6,028** | **98** | **8,593** |

BPS counts permits by issue year, the backtest counts COs, so years shift by 1-3 years. The found total is
43% above BPS. Possible reasons: BPS under-reporting by the city (2024 shows only 2 buildings / 89 units),
permits counting dorm/senior/student beds as units, duplicate permits for one building, or permits issued
before 2016 completing in the window. Not resolved.

## Where the projects are and why the model misses them
Exclusion reasons (projects / units): candidate 46 / 1,898; no by-right multifamily 36 / 4,758
(27 PD, the rest MG/ML-type or conditional zones); zone not in rules 15 / 1,932 (DD 4, form-based T-zones 10, 1 other);
no fit 1 / 5. The largest projects are mostly PDs or downtown (DD).

### Three missed
| Project | Zone | Lot (sq ft) | Actual units | Why missed |
|---|---|---|---|---|
| 424 Straight St (2020) | PD | 134,569 | 700 | Planned Development, treated as not by-right. Tax bill 2% of full rate (abated); CRA match. |
| 601 E Pete Rose Way (2023) | DD | 117,496 | 344 | Downtown Development has no rules row (height/FAR maps not obtained). |
| 2533 Woodburn Ave (2023) | PD | 185,641 | 323 | PD; pays full tax (ratio 1.0). |

### Three found in zone (fit a prototype; none feasible)
| Project | Zone | Lot (sq ft) | Model | Actual units | Baseline ROC | Notes |
|---|---|---|---|---|---|---|
| 1118 Sycamore St (2023) | CC-P-T | 41,244 | podium, 295 units | 155 | 1.9% | CRA match; tax ratio 1.0 on roll. |
| 3109 Madison Rd (2021) | CC-M-T | 15,044 | podium, 107 units | 6 | 2.3% | Tax ratio 0.14 (abated); CRA match. Small actual project (likely one of several permits). |
| 3518 Madison Park Ave (2022) | RM-2.0-T | 42,785 | walk-up, 88 units | 5 | 3.1% (highest) | Tax ratio 0.44. Parcel shares its geometry and values with 3506 Madison Park (a condo-style group), so the lot is counted twice. |

Model units run ~5x actual because `tallest_fit` takes the tallest prototype the envelope allows, and the
T/B variants of RM-1.2, RM-0.7 and the CC districts have no density cap and high or no height limits (so 17 of
46 fits are high-rises). RM and Office setbacks that grow with height are recorded at their 35-ft base values.

## Assumptions and data problems
- Tax rate measured from parcel tax bills (median over 4,711 apartment parcels), not read from the
  auditor's rate sheet (site unreachable). The search-snippet value (82.84 mills) agrees within 0.3%.
- Tax abatements, LIHTC and TIF are not modelled; LVTShift's relief file could not be downloaded, so
  `is_exempt` uses the auditor's MLTOWN = 90 code and land-use classes 600-699 only.
- Census API key in LVTShift's `.env` is rejected ("Invalid Key"); block-group rents come from the ACS
  table-based summary file instead.
- Zoning rules come from a third-party copy (Zoneomics) of the code; DD and form-based districts left out;
  Urban Parking Overlay districts not mapped (parking minimums applied there although the code waives them).
- Cap rate from Northmarq (all-class average 6.5-7.0%); Newmark Class A figure could not be read.

## Final run (b28b418), 2026-11-24

**UNREVIEWED.** Frozen model at b28b418; only `config.yaml`, `model.ipynb` and the city's data were changed.
Notebook rebuilt on the skill template (shared `fetch_block_group_rents`, `match_to_census_blockgroups`,
`run_city`, `write_outputs`, `backtest`; the round-1 hand-rolled ACS/TIGER workaround is gone) and
re-executed headless.

### Inputs (what changed since round 1)
| Input | Final | Round 1 |
|---|---|---|
| Cap rate | 6.5%, rule 1: Northmarq Q1 2026 Midwest, Cincinnati p.3, low end of "6.5% and 7.0%" (no Class A figure; no later Northmarq Cincinnati report found). Threshold 7.5%. | 6.75% (midpoint), threshold 6% |
| assessed_to_cost | Measured by the model: **0.468 from 46 buildings** (not set in config) | none (taxed at full cost) |
| Rent | ZORI all homes, Oct 2026 $1,467 x 1.10 = **$1,614** | ACS built-2020+ $1,627 |
| Cost index | HUD walk-up 0.989 / elevator 0.993 | wage index 1.011 |
| Tax | Class II 28.90 per $1,000 (re-measured on 4,592 unabated apartment parcels); **new: Class I 21.05** (68,293 parcels) as `class_millage`, parcels carry `tax_class` | 28.90 on every parcel |
| Abatement | **0.68**: mean share of the full-rate building tax not billed, 37 recent market-rate apartment parcels, CO 2016-2023 (22 pay no building tax, 11 pay full). Relief-file cross-check 0.62. Treated as permanent although CRA terms are 10-15 years. | 0 |

Parcel data, new this round: the Auditor's `ExemptAbatedTif2025.xlsx` relief file now downloads (round 1 was
blocked), giving abated and exempt value per parcel. `is_subsidized` = HUD LIHTC (PIS 2010+), CMHA owner, or
City HOME/CDBG project; `property_category` = LVTShift's `classify_class_code` on CLASS, overridden to hotel or
assisted care where the new-building permit is IBC R-1 or I-1/I-2; `project_id` = touching recent
new-building parcels with the same owner (20 projects of 2-12 parcels); `is_abated` flagged for information
only. CRA abatement is routine here, so abated projects stay in as market-rate and the abatement enters through
`abatement_share`. Data fixes: duplicate permits for one building (same address and unit count, e.g. 424
Straight St 350+350, 999 Wareham 64+64) counted once (2,029 -> 1,967 permits); condominium unit records set
to 1 unit (55 records had a whole building's permit units on one unit's value and footprint, which also
double-counted lots when merged). No master/aggregate parcels exist in this layer; 57 duplicate AUDPTYIDs
dropped. `parcel_id` is now AUDPTYID (PARCELID repeats on 17 records).

### Results
- **Recall:** 53 market-rate projects tested (5,544 units); left out 6 not housing (hotels/care), 8 exempt,
  16 subsidized. In by-right zone 26%, fit 25%, **feasible 3.8% base / 5.7% low cost** (2 / 3 projects).
  Median model/actual units 1.67. Recent-site roc_baseline p10/p50/p90 = 4.7% / 5.3% / 7.5% (max 8.2%)
  against a 7.5% threshold.
- **Calibration:** 6,246 candidates (roc_baseline p10/p50/p90 3.7% / 4.7% / 6.7%); 165 baseline-feasible
  parcels, **2,819 units**; actual 554 units/yr; implied build-out **5.1 years**.
- **Reform:** **85 units/yr** (range 0-124 over hard costs +/-15%: low 124, high 0). Evidence cap 802/yr does
  not bind. 60 newly feasible parcels, 847 units, mostly commercial CC/CN zones and RM-2.0, on vacant or
  lightly built land in block groups at the top of the rent range (median $2,230). Rates per $1,000: current
  28.90 (Class I 21.05); reform land 69.99, buildings 17.50 (Class I scaled).
- **Land release:** 5,492 vacant or underused parcels in housing zones (4,027 vacant); the reform raises the
  tax on all of them, median +3.29% of land value per year.

### Three missed
| Project | Zone | Units | Why |
|---|---|---|---|
| 424 Straight St (2020) | PD | 350 | Planned Development, not by-right in the rules (PD holds 23 of 53 projects and most large ones). |
| 601 E Pete Rose Way (2023) | DD | 344 | Downtown Development has no rules row (height/FAR overlay maps not obtained); also no land value on the record. |
| 3240 Whitfield Ave (2016) | RM-1.2-T | 117 | In zone and fits (318 model units), ROC 4.7%: Clifton Heights/CUF block-group median rent puts it at the 0.9x floor ($1,453), far below a new building's rent there. Same for most OTR/CUF fits (1505/1521 Vine, Republic St, Calhoun St). |

### Three found (or nearly)
| Project | Zone | Model | Actual | ROC base / low | Note |
|---|---|---|---|---|---|
| 999 Wareham Dr (2020) | RM-0.7-T | walk-up 189 | 64 | 8.2% / 9.7% | Found. Rent at the 1.5x cap ($2,421). |
| 3660 Michigan Ave (2023) | CC-A-MH | low-rise 52 | 51 | 7.6% / 8.9% | Found; size matches. |
| 1118 Sycamore St (2023) | CC-P-T | walk-up 126 | 155 | 7.1% / 8.3% | Feasible at low cost only. |

### Top reasons projects are missed
1. Zoning: 28 of 53 in PD or other non-by-right zones, 11 in DD / form-based districts with no rules row.
2. Rent: block-group ACS medians understate new-building rents in OTR, CUF, Clifton Heights, West End
   (floor 0.9x); feasible sites sit almost only where the 1.5x cap applies.
3. Abatement is real but only in-term: the model's 0.68 is permanent; it helps (round 1: 0% feasible).

### Shared-code notes (not patched)
- `measure_assessed_to_cost` uses every building in the window, including ones the Auditor has only partly
  valued (CO in 2025; e.g. $487 per unit). Effect here is small (0.404 vs 0.408 without 2025 COs, before the
  condo fix).
- `merge_projects` sums lot areas; where several records share one footprint (condo units) the lot is counted
  several times. Avoided here by the data fix above; no change to shared code.
- The reform range is not ordered by cost (high-cost case 0, low-cost 124 > base 85); `summary.md` explains this
  as expected behavior, so not treated as a bug.

## Post-freeze re-run, 2026-11-24

**UNREVIEWED.** Same `config.yaml` (no inputs changed, no `max_project_units`). Shared code updated after
b28b418 (headline = built per year x newly feasible / feasible today, net units, project size cap, screen
drops subsidized and non-housing, assessed-to-cost on merged projects without last-year COs, rent ceiling
1.25x). Notebook: only the API change (`measure_assessed_to_cost` call replaced by printing
`result.calibration`); re-executed headless.

| Measure | Final run (b28b418) | Post-freeze |
|---|---|---|
| Recall: feasible base / low cost | 3.8% / 5.7% (2 / 3 of 53) | **0% / 1.9%** (0 / 1: 999 Wareham low cost only) |
| Recent-site roc_baseline p50 / max | 5.3% / 8.2% | 5.3% / 6.7% |
| Median model/actual units | 1.67 | 1.67 |
| Feasible today, base (units) | 2,819 gross (165 parcels) | **0** (net) |
| Feasible today, low cost (net units) | n/a | 8,863 (442 parcels) |
| Newly feasible, base (net) | 847 | **0** |
| Newly feasible, low cost (net) | 1,241 | 1,947 (99 parcels, median 9 units) |
| Increase (low cost) | n/a | +22% |
| Built per year (market-rate) | 554 | 554 |
| Largest recent project (size cap) | none | 350 units, measured (424 Straight St, 2020; real, not a data error) |
| assessed_to_cost | 0.468 (46 buildings) | 0.504 (41 projects) |
| Headline (base) | 85/yr | **0/yr** |
| Range (hard costs +/-15%) | 0-124 | 0-122 (low 122, high 0) |
| Method | 10-year spread | base/high: 10-year fallback (nothing pencils today); low: proportional |
| Evidence cap 802/yr | does not bind | does not bind |
| Screen | 6,246 candidates | 6,235 (93 subsidized, 37 not housing dropped) |

**Why base fell to zero:** the rent ceiling went from 1.5x to 1.25x of the city rent ($2,421 -> $2,018),
and every site that penciled before (999 Wareham, Michigan Ave, Sycamore St) was priced at the ceiling. The
highest candidate roc_baseline is now 6.9% against a 7.5% threshold, and the reform alone does not lift any
base-cost project over it. assessed_to_cost rising to 0.50 also adds tax. At low cost, 442 parcels pencil
today and 99 become newly feasible (median rent at the ceiling, $2,018), so the result is still driven
entirely by the rent ceiling's block groups.

**Size cap:** binds on 15 candidates (model project cut to 350 units), only 1 of them newly feasible at low
cost. In the backtest it caps 1829 Losantiville Ave (model 350 vs actual 40).

**Calibration block:** looks consistent (left out 6 not housing / 9 exempt / 15 subsidized, same as the
backtest; built per year 554 = backtest actual). No bugs found. Caveat unchanged: the headline hinges on
block-group rents being capped; a base headline of 0 with a low-cost 122 means the result is knife-edge on
costs and the rent ceiling, not evidence of no effect.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| cincinnati | 0%/2% → 2%/2% | 0 → 3,014 | 0 → 58 | – → +2% | $1,546 → $1,554 | 0 → 11 (0–180)  | fallback → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| cincinnati | 2%/2% → 13%/25% | 3,014 → 40,439 | 58 → 2,157 | +2% → +5% | $1,554 → $2,342 | 11 → 30 (9–128)  | prop → prop |

Rent level: 1.51 x the Zillow-based new-build rent ($1,614 -> $2,432), so that 50% of 13 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate ma
