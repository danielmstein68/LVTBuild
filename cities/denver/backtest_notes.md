# Denver backtest notes (2026-11-23)

UNREVIEWED: every config value and choice below was made by an agent and has not been checked by a person.
The zoning setup (`zoning/`) existed already and was not changed. `load_rules('denver')` passes (29 rows).

Run: `model.ipynb`, year 2026, window 10 years (built 2016-2025), projects of 5 or more units. Outputs are in `outputs/` (`backtest.json`, `backtest_projects.csv`, `backtest_projects_detail.csv`, `summary.md`).

## 1. Parcels and coverage

- **Source:** the Denver ODC_PROP_PARCELS_A layer 245 has 240,578 parcels. 1,939 of them are bookkeeping "master" parcels (schedule numbers ending 998/999, with no appraised value) and were dropped. That leaves **238,639**, against about 240k expected (`zoning/notes.md`).
  - Denver is a consolidated city-county, so every parcel is inside the city limits.
- **Values:** `APPRAISED_*` values are Colorado "actual value", which is market value, so no conversion was applied. The assessment ratio is in the tax rate instead.

| Field | Coverage | How it was filled |
|---|---|---|
| Year built | 93.4% | Max of `RES_ORIG_YEAR_BUILT` and `COM_ORIG_YEAR_BUILT` |
| Units | 89.6% | `TOT_UNITS` > 0 |
| Lot area | 100% | `LAND_AREA`, with geometry for the 0.5% missing |
| Zone | 99.999% | `ZONE_10` (3 parcels have none) |
| Block group | 99.99% | TIGERweb block groups, centroid join |
| Block-group rent | 81% of parcels (453 of 571 block groups) | ACS rent from the block group; the rest get the city rent |

- **Zone match:** only 27.8% of parcels have a zone with a rules row. Single- and two-unit zones, Former Chapter 59 zones, PUDs and many DZC multifamily zones have no row (see below).
- **Flags:** 44,764 parcels are condos (`D_CLASS_CN` contains CONDO). 9,938 are exempt (local assessed value > 0 with taxable value 0, or the exemption covers the whole assessed value).

## 2. Recent projects vs permits

- **Model:** 427 parcels with 5+ units built 2016-2025, holding 57,580 units (5,758 per year).
- **Census Building Permits Survey, Denver city, 5+ unit units permitted:**

| Year | Units |
|---|---|
| 2014 | 3,961 |
| 2015 | 5,920 |
| 2016 | 5,581 |
| 2017 | 7,957 |
| 2018 | 5,340 |
| 2019 | 5,066 |
| 2020 | 3,892 |
| 2021 | 8,446 |
| 2022 | 6,958 |
| 2023 | 4,549 |
| 2024 | 3,118 |
| 2025 | 3,688 |

  - Permits 2014-2023 (about 2 years ahead of completion) total **57,670**, which is a close match to the 57,580 units found.
  - Permits 2016-2025 total 54,595.
- **The match is partly coincidental:**
  - The 57,580 includes hotels and hotel mixed use (13 parcels, 1,991 "units", probably rooms), nursing and boarding homes (7 parcels, 460), and rowhouse parcels.
  - It misses for-sale condo buildings. Their units sit on about 2,100 one-unit condo parcels built 2016-2025, and the master parcel that carries the building is mostly the no-value kind that was dropped.
- **Before dropping masters**, the same filter found 510 parcels and 69,076 units. Many buildings were counted twice, once on a land-value-0 master.

## 3. Results

**Recall** (427 projects):

| Measure | Value |
|---|---|
| In a by-right zone with rules | 54.3% |
| Fit a prototype | 50.8% |
| Feasible at baseline | **4.9%** (21 projects, 2,066 units, about 3.6% of units) |
| Feasible at -15% hard cost | 10.1% |
| Median model units / actual units | 1.71 |

Exclusion reasons: 213 candidates, 195 `zone_not_in_rules`, 15 `no_fit`, 4 `not_underbuilt`.

**Return on cost** of the 213 fitted sites: median 3.8% (interquartile 3.1-4.8%, max 6.9%), against a 6% threshold.

| Prototype | Sites | Median ROC |
|---|---|---|
| High-rise | 53 | 3.1% |
| Podium | 31 | 3.9% |
| Mid-rise | 47 | 4.3% |
| Walk-up | 82 | 4.3% |

**Calibration:**

| Measure | Value |
|---|---|
| Candidates | 4,385 |
| Baseline-feasible parcels | 233 |
| Baseline-feasible units | 12,395 |
| Actual units per year | 5,758 |
| Annual conversion | 0.46 |
| Implied build-out | **2.2 years** (model assumes 10) |

**Reform** (`summary.md`): about **135 extra units per year**, range 115-514. The evidence ceiling of 599 does not bind.

## 4. Spot checks

### Found (feasible at baseline)

1. **7108 E Lowry Blvd** (0608417002000), C-MX-5
   - Lot 221,722 sf, land $8.87M ($40/sf). Built 2017.
   - Model: mid-rise, 1,136 units vs 347 actual. ROC 6.19%.
   - Found because the land is cheap per sf. The model fills the whole lot, where the actual site has open space and other uses.
2. **1010 W Colfax Ave** (0504102064000), C-MX-5
   - Lot 78,112 sf, land $7.42M ($95/sf). Built 2022.
   - Model: mid-rise, 400 units vs 280 actual. ROC 6.88%.
   - Moderate land per sf and a mid-rise (wood or podium, not concrete) prototype.
3. **400 N Grant St** (0510104010000), C-MX-8
   - Lot 58,590 sf, land $6.74M ($115/sf). Built 2018.
   - Model: podium, 420 units vs 240 actual. ROC 6.15%.
   - Found sites actually have higher median land per sf ($115) than fitted sites that fail ($84). So land price is not what separates them; rent by block group and prototype are.

### Missed

1. **2501 W 26th Ave** (0229428036000), R-MU-30 (Chapter 59)
   - Lot 116,763 sf, land $12.8M ($110/sf). Built 2022.
   - Model: high-rise, 1,436 units vs 626 actual. ROC 3.3%.
   - Missed because the rules allow 140 ft, so the model picks a concrete high-rise ($325/sf base). That is far more units than were built (626), which suggests the real project is a lower, cheaper form. The prototype choice is "tallest fit", not the most profitable, and high-rise sites have the lowest median ROC (3.1%).
2. **4672 N Beeler Ct** (0115307003000), M-IMX-8
   - Lot 664,426 sf, 571 units. Built 2022.
   - Missed because the zone is not in the rules table (`zone_not_in_rules`).
3. **1275 N Sherman St** (0503311020000), C-MX-8
   - Lot 7,046 sf, land value **0**. Model: podium, 50 units vs 103 actual. Built 2021.
   - Missed because the site's land value sits on another parcel (or a valued master). The value-0 site is screened `not_underbuilt`, and the model's lot area is too small for the actual building.

Also missed: 1350 40th St (C-MX-8, podium, 803 vs 484 units, ROC 3.9%), with land at $180/sf.

## 5. Why projects were missed (by units)

1. **Zone not in rules: 30,599 of 57,580 units (53%).**
   - Downtown D-GT (4,165 units), PUD (2,011), C-MS-8 (1,709), I-MX-8 (1,695), I-MX-12 (1,452), C-MX-16 (1,419), C-RX-8, T-MU-30, D-AS-20+, U-MS-5, I-MX-5, M-IMX-8.
   - Adding these DZC zones to `rules.csv` is the biggest single fix.
2. **Pro forma too pessimistic for sites that were actually built.** The median ROC is 3.8% against the 6% threshold, and only 21 of 213 fitted sites pencil.
   - The land value is the post-development assessment, which is higher than the pre-development price (a known caveat).
   - The tax rate leaves out metro district levies, which would make it worse.
   - The high-rise prototype is picked whenever height allows.
   - The 5.0% cap rate and the 6% threshold leave a thin margin.
3. **Model building size is 1.7x the actual.** Large sites are filled edge to edge, and the land value on part-built or shared sites is 0 (`not_underbuilt`).

## 6. Data problems and assumptions

- **Census API key:** the CENSUS_API_KEY in LVTShift's `.env` is rejected ("Invalid Key"), so `fetch_block_group_rents` fails. The notebook falls back to the Census ACS table-based summary file (`acsdt5y2024-b25064.dat`, free, no key) for block-group B25064. City rent (B25111) and housing units (B25001) come from the same summary files.
- **Tax rate:** 2025 mill levies (2026 levies are not certified yet) at the 2026 assessment rates (6.8% local, 7.05% school), giving **5.54 per $1,000 market value**.
  - Metro district, BID and GID levies are excluded.
  - So is the 2026 residential actual-value reduction.
  - Both should be checked.
- **Reform ratio 2:1** comes from the LVTShift Denver notebook. That notebook applies it only inside a downtown district, while LVTBuild applies it citywide.
- **Master parcels:** dropped as described above. 30 master parcels that carry values are kept. A few may still double up with their member parcels; 1 such pair remains in the backtest.
- **Year built:** the larger of the residential and commercial original year built. This is the original year, not the year of a renovation.
- **Projects include hotels and nursing homes.** `TOT_UNITS` counts rooms and beds, and `recent_projects` has no land-use filter.

---

# Round 2 (2026-11-23): re-run on the fixed shared code

UNREVIEWED: every config value and choice below was made by an agent and has not been checked by a person.
The rules table was **not** expanded this round (instruction), so the zone gap from round 1 is unchanged.
`model.ipynb` re-executed headless; it wrote `outputs/backtest.json`, `backtest_projects.csv`, `backtest_projects_detail.csv`, `summary.md`, `results.csv` and the charts.

## Inputs changed (old → new)

| Input | Round 1 | Round 2 |
|---|---|---|
| Rent, city new-build | $2,220 (ACS B25111 built 2020+) | **$2,020** = Zillow ZORI all homes, Denver city, Oct 2026 $1,836 × 1.10 |
| Hard cost scaling | wage index 1.050 on the labor share | **HUD 2024 TDC cost index**: walk-up 0.996, elevator 1.004 |
| `assessed_to_cost` | 1.0 (default) | **0.85**, measured (below) |
| `abatement_share` | 0 (default) | 0, checked (below) |
| Tax classes | one rate, 5.54 | residential 5.54 (default and new building); `nonresidential_25` 19.90; `nonresidential_26` 20.70 per $1,000 actual value |
| Threshold | 6.0% (assumptions default) | 6.0% = cap rate 5.0% + 1 point (round 1 set no `roc_threshold` slider; none now) |
| Cap rate, current millage, reform ratio, housing units | — | unchanged |

- **assessed_to_cost:** 181 taxable market-rate apartment parcels (D_CLASS_CN multi-unit apts / apartment) built 2016-2025 with 5+ units.
  - For each: `APPRAISED_IMP_VALUE` per unit ÷ the model's cost per unit (800 / 0.82 × base × HUD index × 1.35).
  - Garden apartments (structure type 211) are priced as wood frame ($295,156 per unit); "apartments high rise" (212) as podium ($343,809).
  - Median 0.846 (interquartile 0.72-0.97). All-wood would give 0.93, all-podium 0.80.
  - This is above the 0.3-0.7 range typical elsewhere. Colorado "actual value" is a market value, and the rate here is per $1,000 of actual value, so this is a building-value-to-cost ratio.
- **abatement_share 0:** Colorado has no routine abatement for new market-rate apartments.
  - The same 181 parcels pay a median general-levy rate of 5.54 per $1,000 of actual value, which is the full configured rate.
  - 59 of 184 taxable recent apartment parcels are in special tax districts (metro districts and similar). Those levies are still left out.
- **Tax classes:** each PROP_CLASS code gets the class matching its median local assessment ratio in the parcel layer:
  - 6-7%: residential.
  - 25%: commercial, warehouse, most industrial.
  - 26%: vacant land, manufacturing, 8xxx codes.
  - The class rates are 79.602 mills × 25% and × 26%, and they match the measured effective rates (19.9006, 20.6965).
  - Parcels: residential 216,574, `nonresidential_25` 12,794, `nonresidential_26` 9,271.
  - Revenue-neutral reform rates (residential) are now land 8.16 and buildings 4.08.

## Parcel columns added

- `project_id`: the first 10 digits of SCHEDNUM (map + block + parcel). It merges a valued master parcel with its member, e.g. 3850 Blake St, which round 1 counted twice.
- `is_subsidized`: the owner name contains HOUSING AUTH, DENVER HOUSING, LIHTC or AFFORDABLE. 751 parcels.
  - This is a heuristic: privately owned LIHTC projects without those words in the owner name are missed.
  - The HUD LIHTC database would be the better source and was not used.
- `property_category`: now `D_CLASS_CN` text (was the PROP_CLASS code), so the backtest drops hotels and nursing homes.
- `tax_class`: as above.
- `max_units_per_lot`: not added. Round 1 found no per-lot unit caps.

## Notebook changes

- Removed the private Census summary-file fallback. Block-group rents now come from the shared `lvtbuild.rents.parse_summary_file`, reading the file already cached in `data/acs/`.
  - `fetch_block_group_rents` was not called. The API key is rejected, and its fallback caches under the repo-level `data/cache/`, which is outside this city's folder.
- Rewrote the spot-check cell. Round 1 used `backtest.as_vacant` and `screen(...)['prototype']`, which no longer exist, and aligned rows by index. It now joins on `parcel_id`.

## Results, round 1 → round 2

| Measure | Round 1 | Round 2 |
|---|---|---|
| Recent projects (units) | 427 (57,580) | 344 (49,436). Left out: 17 hotel/nursing, 57 exempt, 8 subsidized |
| In a by-right zone with rules | 54.3% | 56.1% |
| Fit a prototype | 50.8% | 54.1% |
| Feasible, base cost | 4.9% | **12.2%** (42 projects, 6,468 units, 13% of units) |
| Feasible, -15% hard cost | 10.1% | **29.7%** |
| Median model / actual units | 1.71 | 1.44 |
| ROC on recent sites, p50 / p90 | 3.8% median (IQR 3.1-4.8%) | **5.27% / 7.01%** (p10 3.6%, max 8.1%) |
| Baseline-feasible parcels / units today | 233 / 12,395 | 709 / **44,348** |
| Actual units per year | 5,758 | 4,944 |
| Implied build-out | 2.2 years | **9.0 years** (model assumes 10) |
| Reform headline | ~135 units/yr (115-514) | **~599 units/yr, the evidence ceiling binds** (range 147-599; uncapped 1,062 base, 873 low cost, 147 high cost) |

- **Prototypes:** recent sites are now priced as mid-rise (84), walk-up (91) or low-rise (11). Round 1 used the tallest fit, often a concrete high-rise.
  - Median ROC is 5.4%, 5.3% and 4.8% respectively.
  - No recent site picks a podium or a high-rise as most profitable.
- **Feasible sites have higher land value** ($111 per sf median) than fitted sites that fail ($85). As in round 1, land price is not what separates them; block-group rent is.
- **Low-cost newly feasible (8,725) is below base (10,621).** At -15% cost more parcels are already feasible at baseline, so fewer are newly feasible. This is how the model works, not an error, but the range in `summary.md` is not ordered by cost.

## Why projects are still missed (by units)

1. **Zone not in rules: 26,195 of 49,436 units (53%).** Unchanged by design this round.
   - D-GT 4,165; PUD 1,967; I-MX-8 1,695; C-MS-8 1,449; C-MX-16 1,419; D-AS-20+ 1,068; C-RX-8 995; I-MX-12 989; T-MU-30 977; U-MS-5 955.
2. **Fitted but below the 6% threshold:** 144 of 186 candidates, typically 5.0-5.9%. Most clear at -15% cost.
3. **No land value:** 5 projects, 266 units, e.g. 1275 N Sherman (103 units), where the land sits on another parcel.

### Three recent projects still missed

1. **2501 W 26th Ave** (0229428036000), R-MU-30. Built 2022, 626 units.
   - Model: mid-rise, 598 units, ROC 5.27% (6.02% at low cost).
   - The building size now matches well (round 1: high-rise, 1,436 units, 3.3%).
   - Still short at base cost. Land is $110/sf, and the block-group-scaled rent is likely below what a new Highlands building gets.
2. **1350 40th St** (0223314080000), C-MX-8. Built 2021, 484 units.
   - Model: mid-rise, 574 units, ROC 5.10% (5.96% at low cost).
   - Land is $180/sf, the post-development assessment in RiNo, likely above what the developer paid. New RiNo rents likely exceed the block-group-scaled ZORI.
3. **1776 Curtis St** (0234518042000), D-C. Built 2016, 359 units.
   - Model: mid-rise, 181 units, ROC 5.05%.
   - Land is $300/sf downtown. The actual building is a high-rise, but the model's concrete high-rise prices worse than a 5-story wood building, so it picks mid-rise and half the units.
   - The downtown high-rise rent premium is not captured.

## Shared-code issues found (not fixed; `lvtbuild/` not edited)

- `report.write_outputs` summary says parking is "priced as structured at $33,300 per space". 220 of the 308 candidates with a minimum now use surface parking at $10,000.
- `fetch_block_group_rents` falls back to a cache in the repo-level `data/cache/`. City runs that may only write inside `cities/<city>/` can't use it, so the notebook calls `parse_summary_file` directly.
- `merge_projects` sums land value over a project's parcels. Where a valued master and its member both carry land (3850 Blake St: $4.87M + $4.58M), the land may be counted twice. This affects 1 project here.

# Round 3 (2026-11-23): Class A cap rate, shared-code changes

UNREVIEWED: every config value and choice below was made by an agent and has not been checked by a person.
`model.ipynb` re-executed headless and rewrote everything in `outputs/`.

## Changes

- **Cap rate 5.0% → 4.7%**, so the threshold (cap rate + 1 point) goes from 6.0% to **5.7%**.
  - Source: Apartment Loan Store's "Cap Rates in Denver, Colorado" table, dated 11/23/2026. It gives Class A metro mid- and high-rise 4.70%, suburban Class A 4.75% and Class B 5.10%.
  - That table names no underlying survey, so treat it as weak. I found no free Denver survey that breaks out Class A:
    - Northmarq Q1 and Q2 2026 Denver give no cap rate. Q4 2025 gives an all-class rate of about 5.0%.
    - Matthews Q3 2026 gives an all-class rate of 5.38%.
    - CBRE's H1 2026 survey has Class A rates by market but is gated.
  - Nothing else in `config.yaml` changed.
- **Notebook:** the block-group rent cell now calls `fetch_block_group_rents(FIPS, ACS_YEAR, cache_dir=DATA / 'acs')`. It replaces the direct `parse_summary_file` call and reuses the file already cached in `data/acs/`. There was no `merge_projects` workaround to remove.
- **Shared code** (from the brief): a separate walk-up base cost ($190/sf with the walk-up HUD index), the elevator index for the mid-rise, a 0.9× rent floor, and the `merge_projects` unit count. Recent units are now 49,438 (was 49,436).

## Results, round 2 → round 3

| Measure | Round 2 | Round 3 |
|---|---|---|
| Cap rate / threshold | 5.0% / 6.0% | **4.7% / 5.7%** |
| Feasible, base cost | 12.2% | **32.6%** (112 projects, 17,375 units, 35% of units) |
| Feasible, -15% hard cost | 29.7% | **48.3%** |
| Median model / actual units | 1.44 | **1.15** |
| ROC on recent sites, p50 / p90 | 5.27% / 7.01% | **5.92% / 8.03%** (p10 4.9%, max 9.2%) |
| Baseline-feasible parcels / units today | 709 / 44,348 | **2,252 / 139,606** |
| Actual units per year | 4,944 | 4,944 |
| Implied build-out | 9.0 years | **28.2 years** (model assumes 10) |
| Reform headline | ~599/yr (147-599) | **~599/yr, the evidence ceiling binds** (range 406-599; uncapped: 1,431 base, 406 at -15% cost, 901 at +15% cost) |

- **The walk-up now wins almost everywhere.** It is the most profitable prototype on 174 of 186 recent candidate sites (round 2: 91), against 11 low-rise and 1 mid-rise.
  - Most of the ROC gain comes from the cheaper walk-up cost and the higher rent floor. The 0.3-point lower threshold adds to it.
  - On 1776 Curtis St (downtown, $300/sf land, 359-unit high-rise), the model now builds a 108-unit walk-up at 5.1% ROC. 1350 40th St (484 actual): walk-up, 344 units, 5.5%. 2501 W 26th Ave (626 actual): walk-up, 359 units, 5.8%, now feasible.
  - Recent Denver projects in mixed-use and downtown zones are mostly 5+ story elevator buildings. A 3-story walk-up winning on high-value urban land suggests the walk-up base cost is low relative to the mid-rise, or that the density gain is not paying for itself in the model.
- **The model is now too optimistic about today's stock.** 139,606 baseline-feasible units is 28 years of actual building, against 9 years in round 2. Round 2 was close to the 10-year assumption.
- **The cost range is still not ordered by cost** (low 406 < high 901 < base 1,431 uncapped), for the same reason as in round 2: more parcels are already feasible at baseline in the cheaper case.
- Feasible and infeasible candidates have the same median land value ($90/sf). Land value still doesn't separate them.

# Final run (b28b418), 2026-11-24

UNREVIEWED: every config value and choice below was made by an agent and has not been checked by a person.
The model is frozen at commit b28b418, and nothing in `lvtbuild/` was changed. No input was chosen by looking at backtest results. `model.ipynb` was re-executed headless and rewrote everything in `outputs/`.

## Inputs (changes since round 3)

| Input | Round 3 | Final |
|---|---|---|
| Cap rate / threshold | 4.70% (Apartment Loan Store lender table) / 5.7% | **5.0% / 6.0%**. SKILL rule 1: Northmarq Denver Q4 2025, average cap rate "approximately 5.0%". |
| `assessed_to_cost` | 0.85 (set in config) | **Removed**. The shared code measures **0.976 from 342 buildings**. |
| Master parcels | Dropped only masters with NaN values (1,939); 30 valued masters kept | Dropped **1,968 of 1,969** masters. Kept 1: 0525102006999, the only valued record of its building. |
| Rent | $2,020 | $2,020, unchanged |
| Cost index | walk-up 0.996, elevator 1.004 | Unchanged |
| Tax rate | 5.5436 residential; 19.90 / 20.70 nonresidential | Unchanged |
| Abatement | 0 | 0, unchanged |
| Reform | 2:1 | 2:1. Revenue-neutral rates: land 8.16, buildings 4.08. |

### Cap rate

Northmarq's Q1, Q2 and Q3 2026 Denver reports state no cap rate. Q4 2025 is the latest Northmarq Denver report that does, and it gives no Class A figure and no range, so its single stated average is used.

### Masters

The rule follows SKILL.md section 4: drop masters, since their value repeats on member parcels.
- Most valued masters were rowhouse "LAND/IMPS MASTER" parcels whose value equals the member's value.
- Also dropped: the Central Park condo master and the 3850 Blake RES/COM master.
- Also dropped: one master carrying 0 values, The Scene at Sloans Lake.

### Measured `assessed_to_cost`

The shared `measure_assessed_to_cost` takes every recent, taxable, non-subsidized 5+ unit parcel. It compares that against a 5-story wood frame building at the elevator index ($225 × 1.004).
- Round 2 measured 0.85 by hand. That measurement used only apartment classes and priced high-rises as podium.
- The shared rule includes mixed-use and high-rise buildings priced as wood, so it comes out higher.

### Parcel columns

`project_id`, `is_subsidized`, `property_category` and `tax_class` are unchanged from round 2.

## Results

| Measure | Round 3 | Final |
|---|---|---|
| Recent projects (units) | 344 (49,438) | **342 (49,299)**. Left out: 17 not housing, 57 exempt, 8 subsidized |
| In a by-right zone with rules | 56.1% | 56.4% |
| Fit a prototype | 54.1% | 54.4% |
| Feasible, base cost | 32.6% | **25.7%** (88 projects, 12,675 units) |
| Feasible, -15% hard cost | 48.3% | **41.8%** |
| Median model / actual units | 1.15 | **1.23** |
| ROC on recent sites p10 / p50 / p90 | 4.9 / 5.92 / 8.03% | **4.82 / 5.86 / 7.73%** (max 9.1%) |
| Threshold | 5.7% | **6.0%** |
| Baseline-feasible parcels / units today | 2,252 / 139,606 | **1,516 / 100,829** |
| Actual units per year | 4,944 | 4,930 |
| Implied build-out | 28.2 years | **20.5 years** (model assumes 10) |
| Reform headline | ~599/yr, ceiling binds | **~599/yr, the evidence ceiling binds**. Range 429-599. Uncapped: 1,425 base, 756 at -15% cost, 429 at +15% cost. |

### Land release (descriptive)

- 7,998 vacant or underused parcels sit in zones that allow housing, 1,058 of them vacant.
- The reform raises the tax on all 7,998, by a median 0.24% of land value per year.

### Prototypes

- The walk-up is the most profitable option on 165 of 186 recent candidate sites. Low-rise wins on 11 and mid-rise on 10.
- Feasible and infeasible sites have about the same median land value ($87 vs $90 per sf).

## Three recent projects missed

1. **2501 W 26th Ave** (R-MU-30, 2022, 626 units).
   - Model: walk-up, 359 units, ROC 5.74% (6.48% at low cost). Just under the 6% line.
   - The model's 3-story walk-up holds about half the actual units. The real 5+ story building is priced worse than the walk-up.
2. **1350 40th St** (C-MX-8, 2021, 484 units).
   - Model: walk-up, 344 units, ROC 5.44%.
   - Land is $180 per sf, the post-development RiNo assessment. New RiNo rents are likely above the block-group-scaled ZORI.
3. **1776 Curtis St** (D-C, 2016, 359 units).
   - Model: walk-up, 108 units, ROC 5.07%.
   - Land is $300 per sf downtown, and the actual building is a high-rise. The model's concrete prototype prices worse than a wood walk-up, and the downtown rent premium is not captured.

## Three found

1. **3299 N Brighton Blvd** (C-MX-12, 2020, 417 units). Model: walk-up, 364 units, ROC 6.40%.
2. **4545 E Warren Ave** (C-MX-5, 2020, 361 units). Model: walk-up, 483 units, ROC 7.15%. Land is $95 per sf.
3. **7108 E Lowry Blvd** (C-MX-5, 2017, 347 units). Model: walk-up, 681 units, ROC 8.32%.
   - Land is $40 per sf, and the model fills the whole lot.
   - Similarly, 4550 N Kittredge St is found with 2,557 model units against 400 actual.

## Why projects are missed

1. **Zone not in rules: 149 projects, 26,058 of 49,299 units (53%).**
   - D-GT 4,165; PUD 1,967; I-MX-8 1,695; C-MS-8 1,449; C-MX-16 1,419; D-AS-20+ 1,068.
2. **Fitted but below 6%:** 98 of 186 candidates.
   - 71 are between 5% and 6%, 27 below 5%.
   - Likely causes: post-development land values, flat neighborhood rent scaling in RiNo, LoHi and downtown, and elevator prototypes pricing worse than the walk-up.
3. **No land value:** 5 projects, 266 units, where the land sits on another parcel.

## Shared-code notes

None of these were patched.
- `measure_assessed_to_cost` includes mixed-use and high-rise buildings but prices them all against a wood mid-rise. It also does not merge parcels by `project_id`. This likely raises the ratio (0.976 here vs 0.85 by hand), which raises the modeled tax on new buildings and lowers ROC slightly.
- The `summary.md` cost range is not ordered by cost (documented behaviour).

# Post-freeze re-run, 2026-11-24

UNREVIEWED. Re-run on the uncommitted shared-code fixes on `feat/build-pipeline` (proportional headline, net units, project size cap, subsidized / non-housing screen, assessed-to-cost on merged projects). **No input in `config.yaml` changed.** The only notebook change: section 6 printed `measure_assessed_to_cost(parcels, ...)`, whose signature changed; it now prints `result.calibration`. `model.ipynb` was re-executed headless and rewrote `outputs/`.

## Results

| Measure | Final (b28b418) | Post-freeze |
|---|---|---|
| Recent projects (units) | 342 (49,299) | 342 (49,299), unchanged |
| Left out: not housing / exempt / subsidized | 17 / 57 / 8 | 56 / 107 / 10 (now also counts recent projects with no unit count) |
| Feasible, base / -15% hard cost | 25.7% / 41.8% | **24.6% / 41.8%** |
| Median model / actual units | 1.23 | **1.15** (size cap trims the biggest fits) |
| ROC on recent sites p10 / p50 / p90 | 4.82 / 5.86 / 7.73% | 4.82 / 5.82 / 7.14% (max 8.2%) |
| Candidates | 5,981 | 5,927 (35 subsidized, 113 not housing now screened out) |
| Feasible today, units | 100,829 gross (1,516 parcels) | **78,924 net** (1,319 parcels) |
| Newly feasible, base | 14,246 gross | **11,328 net** |
| Increase over today | n/a | **+14.4%** |
| Market-rate units built per year | 4,930 | 4,930 |
| Largest recent project (size cap) | none | **626 units, measured** (2501 W 26th Ave, R-MU-30, 2022: a real building, so no `max_project_units` override) |
| `assessed_to_cost` | 0.976 (342 parcels) | **0.987 (315 merged projects; 2025 buildings skipped)** |
| Method | 10-year spread | **proportional** (4,930 x 14.4% = 708 uncapped) |
| Headline | ~599/yr, ceiling binds; range 429-599 | **~599/yr, ceiling binds**; range **172-599** |
| Cost cases (net newly feasible / increase / per yr) | -15%: 7,556 / 599; +15%: 4,291 / 429 | -15%: 5,754 / +3% / 172; +15%: 5,348 / +21% / 599 (capped from 1,013) |

## Notes

- The headline is unchanged at the evidence ceiling, but the uncapped base estimate fell from 1,425 to 708 a year: the proportional method no longer assumes the whole feasible stock builds out in 10 years (old implied build-out was 20.5 years; now 16.0).
- The low end of the range fell to 172 because at -15% cost far more units pencil today (165,297), so the reform's 5,754 is only +3%.
- `assessed_to_cost` went up slightly (0.976 -> 0.987) even though it now uses merged projects. It still prices every building (including high-rise and mixed-use) against a wood mid-rise, so it likely remains above the 0.85 measured by hand on apartments only in round 2.
- The `left_out` counts roughly doubled because `city_history` now counts excluded projects with no unit count; the 342 market-rate projects are the same.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| denver | 25%/42% → 23%/42% | 78,924 → 105,015 | 11,328 → 11,639 | +14% → +11% | $2,020 → $2,081 | 599 → 546 (118–599)  | prop → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| denver | 23%/42% → 28%/42% | 105,015 → 113,096 | 11,639 → 6,765 | +11% → +6% | $2,081 → $2,106 | 546 → 295 (166–599)  | prop → prop |

Rent level: 1.01 x the Zillow-based new-build rent ($2,020 -> $2,044), so that 50% of 186 recent market-rate projects, re-run as vacant lots, pencil today
