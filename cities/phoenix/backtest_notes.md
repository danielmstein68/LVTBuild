# Phoenix, AZ: baseline backtest notes

> **UNREVIEWED.** Config values, the zoning rules table and every judgment below were made by an agent and
> have not been checked by a person. Numbers come from `model.ipynb` (executed headless, Nov 23 2026) and
> `outputs/`.

## Data

| Check | Value |
|---|---|
| Parcels inside city limits (Assessor polygons, interior point in `Public/CityLimit`) | 526,282 polygons; 526,074 with a Secured Master record (99.96%) |
| LVTShift Phoenix model | 525,042 (Assessor layer `JURISDICTION='PHOENIX'`); within 0.2% |
| Year built | 91.8% of parcels (`ConstrYear`; vacant land has none) |
| Units | 72.0% (Secured Master `NumUnits` for apartments, 1 for PUC 01xx single-family); 27 of 270 5+ unit apartment parcels built 2016-2025 have no unit count |
| Lot area | 100% (from geometry) |
| Zone | 99.99% have a zone code; 89.5% of all and 90.3% of residential + commercial parcels have a rules row |
| Block group | 100% (TIGER 2024); 2,006 of 2,806 Maricopa block groups have an ACS median rent |

Sources: Maricopa County Assessor free downloads (Secured Master, Apartment Master, parcel shapefile, all
dated Nov 16-17 2026); City of Phoenix zoning layer (updated Nov 2026); TIGER 2024 block groups; ACS 2020-2024
5-year B25064 from the Census summary file.

**Assessor value to market value.** Full Cash Value is a median 0.810 of sale price (23,871 single-family sales
since Jan 2025 in the same file). Land and improvement FCV are divided by 0.810.

**Multi-parcel complexes.** The Secured Master repeats a complex's total units on every parcel of the complex
(e.g. MELROSE, 184 units on each of 2 parcels). Units are split across each Apartment Master economic unit in
proportion to improvement value. Without this, recent units were 45,735; with it 43,180.

## Tax rate (current_millage 6.84 per $1,000 market value)

Maricopa County's 2026 rates by tax area code (primary, non-residential, plus secondary) applied to each new
apartment parcel's Assessed LPV / FCV: 241 parcels built 2016-2025, nominal median 12.82 per $100 assessed,
Assessed LPV/FCV median 0.064 (10% class 4 ratio x LPV at ~64% of FCV), giving 8.44 per $1,000 FCV, times
0.810 = 6.84 per $1,000 market value. LVTShift models only the city primary levy (1.2658 per $100 assessed).

## Recall: where apartments were built 2016-2025

246 parcels with 5+ units (PUC 035x-039x) built 2016-2025, **43,180 units** (4,318 a year).

Census Building Permits Survey, Phoenix city (place 55000), 5+ unit units permitted: 2016-2025 **58,596**;
2014-2023 (two-year completion lag) 53,838. The Assessor count is 74% / 80% of those. The gap includes 5+ unit
condominium buildings (2,909 condo unit parcels built 2016-2025 can't be grouped into buildings), build-to-rent
communities recorded as single-family or 2-4 unit parcels, the 27 apartment parcels without a unit count, and
projects permitted but not yet on the roll.

| Share of recent projects | Value |
|---|---|
| In a by-right multi-family zone with rules | 63.4% (156 of 246) |
| Fits a prototype | 33.3% (82; 12,758 units) |
| Feasible at baseline (6% return on cost) | **0%** |
| Feasible at low cost (-15% hard cost) | **0%** |
| Median model / actual units (fitted) | 1.17 |

Exclusion reasons: zone not in rules 85 (PUD 47, Downtown Code 27, R-4A 7, PAD/PCD 2, RSC 1, UR 1);
no fit 74 (R-3 35, C-2 30, R-2 6, C-1 3); not by right 5 (S-1 4, WU T6:HWR 1).
By units: zone not in rules 19,797; no fit 9,408; not by right 1,217; fitted 12,758.

Fitted projects' baseline return on cost: median 1.2%, max 4.0%.

**Sensitivity (not in results), `outputs/backtest_sensitivity_interior_height.json`:** with the PRD interior
height (4 stories / 48 ft) in R-2, R-3, R-3A, R-4 and C-1/C-2/C-3, share fit rises to 63.4% (every by-right
project fits); feasible still 0%; median model/actual units 1.06.

**Diagnostic (not in results), `outputs/backtest_roc_diagnostic.json`, 82 fitted sites:**

| Variant | Median ROC | Share >= 6% |
|---|---|---|
| A. Model as run | 1.2% | 0% |
| B. Floor area cut to what the density-capped units need | 3.2% | 0% |
| C. B with no structured-parking cost | 3.7% | 1.2% (1 site) |

Floor area under B is a median 46% of what the model prices: `fit_prototype` caps units at the zone's density
limit but keeps the full height x coverage envelope's floor area, so cost is roughly doubled in every Phoenix
zone with a du/acre cap (R-2 to R-5, C-1 to C-3). Median assessed land per modeled unit is $30,600, so land is
not the main cost.

## Calibration: how much

| | Value |
|---|---|
| Candidates today | 6,155 parcels |
| Baseline feasible parcels / units | **0 / 0** |
| Actual units per year (2016-2025, Assessor) | 4,318 |
| Annual conversion / implied build-out | undefined (no feasible stock) |

The model finds no feasible stock under current taxes while Phoenix built about 4,300 apartment units a year,
so the model is far too pessimistic here. Reform headline: about 0 units a year (3 newly feasible units at
-15% hard costs). It is not meaningful until the cost side is fixed.

## Spot checks

**Found (fitted; none feasible; highest return on cost):**

| Parcel | Address | Zone | Lot (sq ft) | Model | Actual | ROC base / low cost | Why short |
|---|---|---|---|---|---|---|---|
| 15531091 | 100 W Indian School Rd | WU T5:5 | 360,957 | walk-up, 887 units | 403 (2022) | 4.0% / 4.7% | No density cap in WU, so the envelope gives 2.2x the actual units; 56-ft height rules out mid-rise (60 ft). Rent $2,126; cost per gross sq ft ($218 hard + 35% soft) too high for the rent. |
| 16226091 | 502 W Camelback Rd | WU T5:5 | 169,114 | walk-up, 416 | 280 (2023) | 3.7% / 4.3% | Same as above. |
| 11827933 | 4001 N Central Ave | WU T6:7 | 116,189 | podium, 750 | 223 (2017) | 3.5% / 4.2% | Podium cost ($260 base) at a $2,107 rent; model units 3.4x actual. |

R-zone example: 21504724, 6800 E Mayo Blvd, R-3A, 802,317 sq ft, walk-up 423 model units vs 441 actual
(2018), ROC 1.1% (3.2% with floor area matched to the density cap).

**Missed:**

| Parcel | Address | Zone | Lot (sq ft) | Actual | Reason |
|---|---|---|---|---|---|
| 11145192 | 601 N Central Ave | DTC-GTWY | 86,201 | 747 (2023) | Downtown Code: height and density from regulating maps not available as GIS; no rules row. |
| 10233529 | 2121 N 99th Ave | PUD | 1,305,375 | 678 (2023) | PUD: standards set by the case's development narrative; no rules row. |
| 12520107 | 1000 N 44th St | R-3 | 664,919 | 452 (2023) | No fit: R-3 PRD height recorded as 30 ft / 3 stories (perimeter limit); the walk-up prototype is 35 ft. Interior of a large site may reach 48 ft. |

## Top reasons the model misses

1. **Cost side: nothing pencils.** Units capped by density but floor area isn't (cost about 2x); every
   space priced as structured parking at $33,300 (1.5/unit) where Phoenix garden apartments park on surface
   lots; national base $225/gsf wood frame (x0.97 after the wage index) plus 35% soft costs is high against
   $1,600-2,600 rents. Even with the first two fixed, median ROC is 3.7% against a 6% threshold.
2. **Planned and special districts:** PUD (27% of recent units) and Downtown Code (15%) have no rules.
3. **Height vs prototype:** R-2/R-3/C-1/C-2/C-3 are capped at 30 ft near the perimeter and the smallest
   prototype is 35 ft, so 74 projects (9,408 units, mostly 2-3 story garden apartments) get no fit.

## Assumptions and data problems

- Zoning text: Z-TA-1-25-Y staff report Exhibit A (adoption not confirmed); WU Code from Zoneomics (official
  host blocked). C-1/C-2/C-3 sub-items allowing more than R-3 standards not read. R-4A, R-O, UR, C-O, PAD, PUD
  and Downtown Code have no rules.
- The backtest uses today's assessed land value on built sites (post-development) and today's rents and costs.
- Condo buildings and build-to-rent single-family communities are not in the recent-project set.
- The Census API key in LVTShift's `.env` is rejected ("Invalid Key"); ACS values come from the Census
  table-based summary files instead.
- `write_outputs` ran out of memory drawing ~526k polygons; the notebook passes parcel points for the map.
- 2026 tax rates applied to tax year 2027 values (the latest values in the roll).

## Round 2 (Nov 23 2026): re-run on the revised shared code

> **UNREVIEWED.** Same caveat as above. Round 1 outputs are kept in `outputs/round1/`; the round 1
> diagnostic and interior-height sensitivity files (which diagnosed code that has since changed) were moved
> there too.

### Inputs changed (old -> new)

| Input | Round 1 | Round 2 |
|---|---|---|
| Rent (city new build) | $2,105 (ACS B25111 built 2020+) | **$1,725** = Zillow ZORI Phoenix city, Oct 2026, $1,568 x 1.10 |
| Hard cost scaling | wage index 0.936 on labor share (x0.97) | HUD 2024 TDC index: walk-up **0.951**, elevator **0.940** |
| assessed_to_cost | 1.0 (default) | **0.80**, measured: 180 Apartment Master economic units, 5+ units, built 2016-2023, not LIHTC; median improvement FCV per unit / 0.810 = $226,759 vs model cost $281,821 per unit |
| abatement_share | 0 | 0 (no routine abatement; GPLET parcels are city-owned and exempt) |
| Class rates | none (one rate for all parcels) | Arizona legal classes, measured per $1,000 market value: 1: 8.06, 2: 5.75, 3: 4.37 (residential primary rate), 4: 4.83, 5: 6.05, 6: 2.47; new building stays at 6.84 |
| Threshold | 6.0% | **7.0%** (cap rate 6.0% + 1 point; no slider was set) |
| Parcel columns | - | `tax_class` (first LandClass), `project_id` (Apartment Master EconUnit), `is_subsidized` (HUD LIHTC layer within 30 m, placed-in-service year within 2 years of construction year; covers projects placed in service through 2020) |
| Notebook | map drawn from points by hand; ACS rents parsed by hand; density/parking diagnostic | shared `write_outputs` map; shared `parse_summary_file` on the cached summary file; diagnostic removed |

Reform rates now: land 15.31, buildings 3.83 per $1,000 (round 1 land and building rates were for a single class).

### Results (old -> new)

| | Round 1 | Round 2 |
|---|---|---|
| Recent projects (merged by project) | 246 parcels | 233 projects (4 LIHTC left out) |
| Share in by-right zone | 63.4% | 62.7% |
| Share fit | 33.3% | **62.7%** (every by-right project now fits; 111 as low-rise) |
| Share feasible (base / low cost) | 0% / 0% | **0% / 1.7%** |
| Median model / actual units | 1.17 | 1.05 |
| roc_baseline on recent sites p50 / p90 | 1.2% / 3.0% | **3.6% / 4.9%** (max 6.7%) |
| Baseline feasible parcels / units today | 0 / 0 | 176 / **1,985** |
| Actual units per year | 4,318 | 4,341 |
| Implied build-out | undefined | **0.46 years** (built per year is 2.2x the whole feasible stock) |
| Reform headline (cost channel) | ~0 | **117 units/yr** (0 to 149 across hard costs +/-15%; ceiling 3,265 does not bind) |
| Candidates | 6,155 | 19,464 |

Returns roughly tripled (density caps now shrink the building, surface parking, lower opex), but the threshold
rose a point and the rent fell 18%, so the recent sites still sit about 3.4 points below it. A typical
fitted site: about $282,000 hard + soft per unit, $15,000 surface parking, $44,500 land; rent $1,675 gives NOI
about $13,300 after $1,850 tax, a 3.9% return. Clearing 7% at that cost needs about $2,800 a month.

### Recent projects still missed

| Parcel | Address | Zone | Lot (sq ft) | Actual | Model | Why |
|---|---|---|---|---|---|---|
| 11145192 | 601 N Central Ave | DTC-GTWY | 86,201 | 747 (2023) | none | Downtown Code: no rules row (regulating maps not in GIS). Downtown Code and PUD hold 35% of recent units. |
| 10233529 | 2121 N 99th Ave | PUD | 1,305,375 | 678 (2023) | none | PUD: standards come from the case narrative; no rules row. |
| 12520107 | 1000 N 44th St | R-3 | 664,919 | 452 (2023) | low-rise, 236 units, ROC 2.8% (3.3% low cost) | Now fits (low-rise at 25 ft), but the 15.5 du/ac cap gives half the actual units (the project likely used the density bonus or a rezoning), and the block-group rent is $1,426 (index 0.83) against about $282,000 of cost per unit. |

Best fitted sites: 6500 S 35th Ave (R-4, 6.7%; 7.8% at low cost), 8050 S 59th Ave and 43843 N 43rd Ave (C-2,
6.3%), all low-rise on cheap land with high block-group rents. The largest, 6850 E Mayo Blvd (R-3A, 784 units),
models 751 units at 4.8%.

### Top reasons projects are still missed

1. **Rent vs cost.** City rent $1,725 (ZORI x 1.10) scaled by whole-stock block-group medians: median $1,675
   on fitted sites, 21% at the 0.7 floor. Against about $282,000 hard + soft per unit for a garden apartment
   (national $225/sq ft x 0.951, + 35% soft) the return is ~3.6-3.9%. Either the cost is high for Phoenix garden
   product or ZORI x 1.10 understates new-build rents in the submarkets where they were built; I did not change
   either.
2. **Threshold 7%** (6% cap + 1 point) vs Northmarq's ~5% Class A cap in Q1 2026. Left as the spec says.
3. **Planned and special districts:** PUD (11,604 units) and Downtown Code (4,638 units) have no rules.

### Notes for the shared code

- `backtest.recent_projects` drops projects with no unit count before the exempt/subsidized exclusions, so
  `left_out.exempt` is 0 here: Phoenix's tax-credit and city-owned projects (PUC 90-99) carry no units in the
  roll and vanish silently instead of being counted.
- `merge_projects` takes a project's units as the max over parcels. The notebook splits a complex's units
  across its parcels for the screen, so for the backtest it gives recent parcels the complex total again.
- `fetch_block_group_rents` falls back to writing the national summary file into the repo's `data/cache/`;
  the notebook calls `parse_summary_file` on its own cached copy instead.

## Round 3 (Nov 23 2026): Class A cap rate and shared-code changes

> **UNREVIEWED.** Same caveat as above. Round 2 outputs are kept in `outputs/round2/`.

### Inputs changed (old -> new)

| Input | Round 2 | Round 3 |
|---|---|---|
| `market.cap_rate` | 0.060 (Northmarq Q3 2026, all-class 2026 average ~6%) | **0.050**: Northmarq Market Insights Q1 2026 Phoenix, "Class A cap rates averaged about 5.0%" (Class C 6.5-7.0%); PDF saved as `data/sources/northmarq_q1_2026_phoenix.pdf`. Q3 2026 gives no Class A figure and says cap rates are trending higher, so 5.0% may be slightly low for late 2026. |
| Feasibility threshold | 7.0% | **6.0%** (cap + 1 point) |
| Shared code | - | walk-up base $190/sq ft with HUD walk-up index; elevator index for every elevator building; rent floor 0.9x city rent (was 0.7x); `merge_projects` sums differing parcel counts |
| Notebook | recent parcels reset to the complex total before `backtest`; `parse_summary_file` on the cached file | both removed: `fetch_block_group_rents('04013', 2024, cache_dir='data/sources')` (Census API key still rejected, falls back to the cached summary file); `merge_projects` sums the value-split parcel units |

Nothing else in `config.yaml` changed.

### Results (old -> new)

| | Round 2 | Round 3 |
|---|---|---|
| Recent projects / units | 233 / 43,408 | 233 / 42,799 |
| Share in by-right zone / fit | 62.7% / 62.7% | 62.7% / 62.7% |
| Share feasible (base / low cost) | 0% / 1.7% | **4.3% / 12.4%** (10 / 29 projects) |
| Median model / actual units | 1.05 | 1.04 |
| roc_baseline on recent sites p50 / p90 | 3.6% / 4.9% | **4.5% / 5.7%** (max 7.8%) |
| Candidate median rent | $1,368 | $1,552 (0.9 floor) |
| Baseline feasible parcels / units today | 176 / 1,985 | 978 / **16,536** |
| Actual units per year | 4,341 | 4,280 |
| Implied build-out | 0.46 years | **3.9 years** (built per year is 0.26 of the feasible stock) |
| Reform headline (cost channel) | 117 units/yr (0-149) | **169 units/yr** (156 to 1,115 across hard costs +/-15%; ceiling 3,265 does not bind) |

Returns rose about 0.9 points (cheaper walk-up base, rent floor at 0.9x) and the threshold fell a point, so
recent sites now sit about 1.5 points below it instead of 3.4. The 10 feasible recent projects are all low-rise
on cheap outer land (R-2, R-3, R-3A, R-4, C-1, C-2), 6.0-7.8%. Walk-ups (35 projects, mostly WU Code) have median
4.6%; 100 W Indian School Rd is 5.0% (5.8% low cost); 6850 E Mayo Blvd 5.5%; 1000 N 44th St 3.6%. The low-cost
headline (1,115/yr) is large because many candidates sit just under 6% at base costs.

The recent-unit total fell 609 because of the `merge_projects` change on three Apartment Master economic units
that combine a new parcel with an old one (EU402, 330 E Roeser Rd, 2022 + 1962; EU1272, 3435 N 16th St, 2017 +
1999; EU433, 311 E Buchanan St, 2021 + 1928). Round 2 gave the new parcel the whole complex total (190, 312, 278);
round 3 gives it its improvement-value share (35, 11, 125), which is closer to what was actually built recently.

### Notes for the shared code

- `backtest.recent_projects` still drops projects with no unit count before the exempt/subsidized exclusions, so
  `left_out.exempt` stays 0.
- `_project_units` counts a project once when every parcel has the same count. A city that splits a complex's
  units equally across parcels (here only when no parcel has a building value) would be undercounted; no recent
  Phoenix project hit this.

## Final run (b28b418)

> **UNREVIEWED.** Same caveat as above. Model frozen at commit b28b418; no shared code changed. Round 3 outputs
> are kept in `outputs/round3/`. Notebook re-executed headless Nov 24 2026.

### Inputs (what changed since round 3)

| Input | Round 3 | Final |
|---|---|---|
| `market.cap_rate` | 0.050 (Northmarq Q1 2026 Class A ~5.0%) | **0.060**: SKILL.md rule 1 applied to the *latest* Northmarq Phoenix report, Market Insights Q3 2026 (published Nov 13 2026, the newest on northmarq.com/insights/research). It gives no Class A figure and no range, only "cap rates have averaged approximately 6%" for 2026 closings, so 6.0% is used. Threshold = **7.0%**. |
| `taxes.assessed_to_cost` | 0.80 in config (Apartment Master economic units 2016-2023) | **removed**; the shared code measures **0.819** over 240 recent (2016-2025) 5+ unit market-rate parcels |
| Rent | $1,725 (ZORI Oct 2026 $1,568 x 1.10) | unchanged: re-checked, Oct 2026 ($1,567.74) is still ZORI's latest month |
| Cost indexes | HUD walk-up 0.951 / elevator 0.940 | unchanged (matches `data/defaults/hud_cost_index.csv`) |
| Tax rate / classes / abatement | 6.84; Arizona classes 1-6; abatement 0 | unchanged (6.84 re-checked in the notebook: 241 parcels, median 8.438 per $1,000 FCV x 0.810) |
| Parcel columns | `project_id`, `is_subsidized`, `property_category`, `tax_class` | unchanged; Maricopa has no master/aggregate parcels of the Denver kind (complexes are split across parcels, units allocated by improvement value) |
| Notebook | assessed-to-cost check computed by hand | uses shared `measure_assessed_to_cost`; no other workarounds remain |

### Results

| | Round 3 | Final |
|---|---|---|
| Recent projects / units (left out) | 233 / 42,799 | 233 / 42,799 (4 subsidized, 0 exempt, 0 not housing) |
| Share in by-right zone / fit | 62.7% / 62.7% | 62.7% / 62.7% |
| Share feasible base / low cost | 4.3% / 12.4% | **2.1% / 3.4%** (5 / 8 projects) |
| Median model / actual units | 1.04 | 1.04 |
| roc_baseline on recent sites p10 / p50 / p90 | - / 4.5% / 5.7% | **3.7% / 4.5% / 5.7%** (max 7.8%) |
| Threshold | 6.0% | **7.0%** |
| Baseline feasible parcels / units today | 978 / 16,536 | **602 / 10,119** |
| Actual units per year | 4,280 | 4,280 |
| Implied build-out | 3.9 years | **2.4 years** |
| Reform headline (cost channel) | 169/yr (156-1,115) | **159 units/yr** (48 to 163 across hard costs +/-15%); evidence ceiling 3,265 does not bind |

Land release channel (descriptive): 16,220 vacant or underused parcels in housing zones (10,317 vacant); the
reform raises tax on all of them, by a median 0.71% of land value a year.

The baseline feasible stock (10,119 units) is 2.4 years of actual construction, plausible in size, but the
model finds it on cheap outer land while recent projects sit 1.3-3.3 points below the 7% threshold (32 of 146
fitted sites are at 5-7%).

### Three recent projects found (feasible at baseline)

| Parcel | Address | Zone | Actual | Model | ROC base / low cost |
|---|---|---|---|---|---|
| 10589989 | 6500 S 35th Ave | R-4 | 172 (2024) | low-rise 423 | 7.8% / 9.0% |
| 30002932 | 8050 S 59th Ave | C-2 | 130 (2024) | low-rise 155 | 7.3% / 8.4% |
| 10237197 | 2250 N 95th Ave | R-2 | 163 (2022) | low-rise 164 | 7.2% / 8.2% |

All are large, cheap outer-city lots with block-group rents above the 0.9 floor.

### Three recent projects missed

| Parcel | Address | Zone | Actual | Why |
|---|---|---|---|---|
| 11145192 | 601 N Central Ave | DTC-GTWY | 747 (2023) | Downtown Code has no rules row (regulating maps not in GIS). |
| 10233529 | 2121 N 99th Ave | PUD | 678 (2023) | PUD standards come from the case narrative; no rules row. PUD + Downtown Code = 82 projects, 19,769 units (46%). |
| 21504725 | 6850 E Mayo Blvd | R-3A | 784 (2019) | Fits (low-rise 751 units) but ROC 5.5% (6.2% low cost) vs 7%: about $282,000 of hard + soft cost per unit against a $1,552-1,725 rent; the land is assessed post-development at $54m. |

### Top reasons projects are missed

1. **Return below the 7% threshold** on fitted sites (median 4.5%): cost per unit vs ZORI-based rent, with
   whole-stock block-group rents (most fitted sites at the 0.9 floor). The 6% all-class cap rate (older vintages
   dominate 2026 sales, per Northmarq) is higher than the Class A rate new buildings trade at.
2. **No rules for PUD and Downtown Code** (35% of projects, 46% of units).
3. **Not by right**: 5 projects (S-1, WU T6:HWR), 1,217 units.

### Notes for the shared code (not patched)

- `backtest.recent_projects` filters to 5+ units before the exempt / subsidized exclusions, so Phoenix's
  city-owned (GPLET) and tax-credit parcels with no unit count disappear instead of being counted:
  `left_out.exempt` = 0. Does not change recall shares of market-rate projects; it understates the left-out count.
- `measure_assessed_to_cost` uses a 10-year window that includes 2024-2025 buildings, which may be part-assessed
  in tax year 2027; round 3's hand measure (2016-2023 only, by economic unit) gave 0.80 vs 0.819 now. Small effect.

## Post-freeze re-run

> **UNREVIEWED.** Shared code changed after b28b418 (uncommitted on `feat/build-pipeline`): proportional headline,
> net units, project size cap, subsidized / non-housing screen, assessed-to-cost on merged projects skipping the
> last year, 1.25x rent ceiling. **No config input changed.** Final-run outputs kept in `outputs/final_b28b418/`.
> Notebook re-executed headless Nov 24 2026.

Notebook changes (API only): the assessed-to-cost check now passes `city_history(parcels, year).projects` to
`measure_assessed_to_cost` (it takes projects, not parcels) and prints the largest project and built per year;
the run cell prints `result.calibration` and `result.baseline_stock`. `max_project_units` not added: the measured
784 units (6850 E Mayo Blvd, 2019, Apartment Master economic unit) is a real project, not a data error.

| | Final (b28b418) | Post-freeze |
|---|---|---|
| Recall share feasible base / low cost | 2.1% / 3.4% (5 / 8) | **0.0% / 0.9%** (0 / 2) |
| Recall roc_baseline p10 / p50 / p90 / max | 3.7 / 4.5 / 5.7 / 7.8% | 3.7 / 4.5 / 5.6 / **6.5%** |
| Median model / actual units | 1.04 | 1.04 |
| Recent projects left out (not housing / exempt / subsidized) | 0 / 0 / 4 | **23 / 151 / 4** (now counted before the unit filter) |
| Candidates | 19,464 | 19,443 (19 subsidized, 218 not housing now screened out) |
| Feasible today (base) | 602 parcels / 10,119 units (gross) | **536 / 7,357 net** (low cost 14,844; high cost 0) |
| Newly feasible (base) | 1,594 (gross) | **1,206 net** (low 1,962; high 0) |
| Increase over today | - | **+16%** (low +13%) |
| Market-rate units built per year | 4,280 | 4,280 |
| Largest recent project (size cap) | none | **784** (measured); binds on 4 of today's parcels, no recall site |
| assessed_to_cost | 0.819 (240 parcels) | **0.818** (222 merged projects, 2016-2024) |
| Implied build-out | 2.4 years | 1.7 years |
| Headline (cost channel) | 159/yr (48-163), 10-year spread | **702/yr (0-702)**, proportional (base and low); high-cost case falls back to build-out (nothing pencils) = 0 |
| Evidence ceiling | 3,265, does not bind | 3,265, does not bind |

Why recall fell: the 1.25x rent ceiling caps block-group rents at $2,156 (was $2,588). The three projects found
in the final run (6500 S 35th Ave, 8050 S 59th Ave, 2250 N 95th Ave) all drew rents above the new ceiling and now
return 6.5%, 6.0% and 5.9% against the 7% threshold. No recall model sizes changed (largest 751 units, under the cap).

Why the headline rose: it is now 4,280 x 1,206 / 7,357 rather than 1,594 / 10. The proportional method takes
recent building (which includes PUD and Downtown Code projects, 46% of units, that the model cannot represent) as
the pace and scales it by the modelled stock's increase; with only 7,357 feasible today the +16% is a ratio of
two small numbers on the model's outer-city cheap-land sites.

### Notes for the shared code (not patched)

- The range 0-702 mixes methods: the high-cost case has nothing feasible today, so it falls back to the build-out
  spread and gives 0, while base and low use the proportional method. The low end is a method switch, not a
  cost response.
- `calibration.left_out` now reports 151 exempt / 23 not housing, but the recall still lists 233 projects:
  the left-out counts include window parcels with no unit count, so they are not comparable with `projects`.
- `built_per_year` (4,280) counts projects in zones with no rules row (PUD, Downtown Code), while the
  increase ratio is from modelled zones only. In Phoenix that is 46% of recent units.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| phoenix | 0%/1% → 1%/4% | 7,357 → 9,952 | 1,206 → 2,383 | +16% → +24% | $1,552 → $1,530 | 702 → 1,025 (103–1,025)  | prop → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| phoenix | 1%/4% → 31%/49% | 9,952 → 98,597 | 2,383 → 8,062 | +24% → +8% | $1,530 → $2,442 | 1,025 → 350 (96–409)  | prop → prop |

Rent level: 1.60 x the Zillow-based new-build rent ($1,725 -> $2,753), so that 50% of 146 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate m
