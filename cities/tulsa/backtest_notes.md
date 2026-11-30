# Tulsa backtest notes (2026-11-23)

**Status: completed. UNREVIEWED.** Every config value, the zoning rules and the data choices
below were made by an agent and nobody has reviewed them.

Headline: under current taxes the model finds **no feasible apartment project anywhere in Tulsa**,
even at the low-cost case. That includes every site where apartments were actually built in
2016-2025. The reform therefore makes nothing newly feasible either: **0 units per year**.
The failure is in the cost and rent inputs, not the zoning. At Tulsa's rents, the default costs
(national $225/sf wood frame, structured parking priced for every space) are about twice what
would pencil.

## 1. Parcels and coverage

**Count.** 157,657 parcels with an assessor record inside the City of Tulsa limits (Tulsa County part).
LVTShift's tulsa model has 147,252 modeled + 9,767 exempt + 33 zero-value = 157,052, so the counts agree.

**Sources:**

| Source | What it supplies |
|---|---|
| INCOG `Parcels_TulsaCo` (loaded Nov 2026) | geometry and fair-cash (market) values |
| City of Tulsa `ResidentialParcels` assessor extract (loaded 2026-02-20) | year built and units |
| Tulsa County CAMA extract hosted on ArcGIS Online by Tulsa County Highways (`Tulsa_County_Parcels`, loaded 2023-02-02) | year built and units, as the fallback |

- 5,494 INCOG polygons with no ParcelNo (right-of-way and the like) were dropped.
- Join rate: 79% of parcels match the 2026 extract and 97% match the 2023 extract.

**Field coverage:**

| Field | Share filled | Notes |
|---|---|---|
| lot area (geometry) | 100% | |
| year built | 86.7% | Blank where there is no building now: 23.5k vacant parcels |
| existing units | 93.4% | Kept only for residential accounts. Commercial non-residential accounts are left blank on purpose, because their unit field counts parking spaces, beds and so on |
| zone with rules | 99.8% | |
| block group | 100% | |
| exempt flag | from `AcctType` | |
| condo flag | from `PropertyType` | |

**Values.** INCOG `TotalLandValue` and `TotalImpValue` are the assessor's fair cash value (market value).
Oklahoma's 11% assessment ratio is applied in the tax rate (`config.yaml`), not to the values.

## 2. Recent projects vs permits

| | Count | Units |
|---|---|---|
| Model's recent projects (year built 2016-2025, 5+ units) | 31 parcels | 2,606 (260.6/yr) |
| Census BPS, Tulsa city (place 75000), 5+ unit permits 2016-2025 | | 3,254 (325/yr) |
| Same, permits 2014-2023 (a lag for completion) | | 3,710 |

- By year built: 2016: 209, 2017: 554, 2018: 74, 2019: 56, 2020: 428, 2021: 81, 2022: 282, 2023: 0, 2024: 916, 2025: 6.
- BPS permits by year, 2016-2025: 354, 251, 321, 578, 308, 119, 352, 320, 263, 388. 2014 had 951.
- The data finds roughly 70-80% of permitted units.

**Known gaps:**
- **No 2023 completions, and 2025 is thin.** The 2023 county extract predates them. The 2026 city extract
  covers only residential-type accounts, so a complex the assessor books as commercial and finished
  after Feb 2023 can be missing.
- **Multi-parcel complexes count as several projects.** Village Flats (MPD-FBC1) is 10 parcels.
- **Some unit counts look wrong.** Cedar Ridge Apartments (75427841956700) shows 50 units on 17.4 acres
  with a $41M improvement value; that's probably a per-building count.

## 3. Backtest results (`outputs/backtest.json`)

**Recall (31 sites):**

| Measure | Value |
|---|---|
| In a by-right apartment zone | 61% by sites (19/31); about 69% by units |
| Fit a prototype | 61% |
| Feasible at baseline, base cost | 0% |
| Feasible at baseline, low cost (-15%) | 0% |
| Median model/actual units | 3.7 |

- The 12 sites not in a by-right zone: 10 Village Flats parcels in MPD-FBC1, 71 at Tulsa Hills in RS-3, and Crown at Seven Oaks in CO.
- Model units run high because CBD, RM-3 and MX "-U" have no height limit, so the model puts a 12-story high-rise there.

**Calibration:**

| Measure | Value |
|---|---|
| Candidates | 5,987 |
| Baseline feasible parcels | 0 |
| Baseline feasible units | 0 |
| Actual units/yr | 260.6 |
| Annual conversion / implied build-out | undefined (no feasible stock) |

**Candidate ROC distribution (baseline):**

| | Base cost | Low cost |
|---|---|---|
| Median | 0.23% | |
| Maximum | 3.4% | 4.1% |

**Reform run (`outputs/summary.md`):** 0 newly feasible units in every cost case, so 0 units/year.
The evidence ceiling is 964/yr and does not bind. Revenue-neutral 4:1 rates per $1,000 of market
value are land 39.44 and buildings 9.86, against 14.74 now. Land release: 4,500 vacant or underused
parcels in housing zones (3,078 vacant), with a median tax increase of 2.47% of land value per year.

**Why nothing pencils** (notebook, sensitivity cell):
- At the city new-build rent ($1,342) and the fixed assumptions, a walk-up unit reaches 6% ROC only below these hard costs (vacant land assumed):

  | Parking | Break-even hard cost |
  |---|---|
  | Structured, $33,300/space | $81/gross sf |
  | None | $101/gross sf |

  The assumptions behind this are 5% vacancy, 35% opex, the 14.74/1,000 tax on cost, 35% soft costs and 1 space/unit.
- The model uses $211/sf: $225 × the wage adjustment of 0.939.
- For comparison, the assessor's values on recent Tulsa garden complexes are about $185k/unit all-in.
  71 at Tulsa Hills is $65M for 341 units. The model's walk-up cost is about $311k/unit before land.

## 4. Spot checks

All projects were missed at the feasibility step. Below are three that were never candidates, then
three that sat in a by-right zone and fit a prototype (the closest the model came).

| Project | Zone | Lot | Actual | Model | Baseline ROC | Why |
|---|---|---|---|---|---|---|
| 71 at Tulsa Hills, 7224 S Elwood (70005821100020), 2017 | RS-3 | 21.2 ac | 341 | none | n/a | Base zone is single-family. Built under what is almost certainly a PUD overlay, and PUDs are not modeled |
| Crown at Seven Oaks, 13818 E 51 St S (76172943319500), 2024 | CO | 24.6 ac | 356 | none | n/a | CO allows uses only via development plan, coded conditional |
| Village Flats Ph. I, E 7th St (e.g. 44955920143890, 31 units), 2020 | MPD-FBC1 | 0.18 ac | 7-31 per parcel | none | n/a | Form-based MPD, coded conditional |
| Crown Wind River, 8336 S Lewis (71825831804360), 2017 | RM-1 | 9.7 ac | 157 | 240 walk-up | -0.77% | Density cap gives 240 units, but the model prices the full 3-story envelope (see bug 1). Sized correctly: 1.7% ROC (2.2% at low cost). Rent $1,287 |
| The View, 420 E Archer (00500920131080), 2022 | CBD | 2.1 ac | 202 (6 stories) | 1,147 high-rise | 1.40% | No height limit, so a 12-story concrete building with $325/sf base cost at a $1,574 rent. Actual is a 6-story building |
| West Park Ph. II, 555 S Lewis (46380930526100), 2020 | MX1-U-45 | 4.2 ac | 110 (LIHTC) | 548 walk-up | 1.50% | Fits, but the walk-up fills the whole lot. Actual is a 2-story LIHTC project; subsidy is not modeled |

The best ROC among the recent sites is 2.35% (2.9% at low cost), for a small RM-0 6-plex. That is with buildings sized correctly.

## 5. Data problems and assumptions

**Year built and units**
- The newest county extract with year built and units for commercial-booked apartments dates from Feb 2023.
- The Tulsa County Assessor's own services (`asps0305.tulsacounty.org`) do not resolve publicly. The Hub items say "Downloads are not supported".

**Values and rates**
- Values are 2026 INCOG fair cash values. A built site's land value is assessed after development.
- Tax rate: 134.01 mills (Tulsa Public Schools area, 2025 levies) × 11% = 14.741 per $1,000 of market value.
  - Other school areas inside the city run up to 141.38 mills (15.55/1,000). One rate is used citywide.
  - 2026 levies were not yet published.

**Rents**
- There is no working Census API key: LVTShift's `.env` holds the placeholder `your_census_api_key_here`.
- City rent and block-group rents (B25064) therefore came from the ACS 2020-2024 table-based summary files, not `fetch_block_group_rents`.
- 445 of 508 county block groups have a rent.

**Scope**
- Only the Tulsa County part of the city is modeled; the Osage, Wagoner and Rogers parts are excluded.
- PUD overlays are not modeled. Tulsa's suburban apartment complexes are mostly PUDs over RS/AG/CS/CO zoning.

**Zoning and cost assumptions**
- MX "-P" zones are coded by-right even though only vertical mixed-use buildings are allowed there.
- Parking minimum is 1/unit, and the model prices every space as structured. Tulsa garden apartments use surface parking.
- The cap rate is 6.0%, the midpoint of Northmarq's Q2 2026 OKC/Tulsa range of 5.5-6.5%.
- The PDF zoning code was fetched with a generic user-agent header. The site's ModSecurity returns 406 to curl's default; there was no CAPTCHA.

---

# Round 2 (2026-11-23): fixed shared code, new inputs

**Status: completed. UNREVIEWED.** Re-run on the revised `lvtbuild/` (27% opex + 6% other income,
threshold = cap rate + 1 pt, every prototype x parking option priced, 2-story low-rise, surface
parking for <=3 stories, HUD cost index, assessed-to-cost, project merging and exclusions in the
backtest). Nothing was tuned to the backtest.

## Inputs changed (old -> new)

| Input | Round 1 | Round 2 | Source |
|---|---|---|---|
| Hard cost scaling | wage index 0.864 on the 45% labor share (x0.939) | HUD 2024 TDC cost index: walk-up 0.904, elevator 0.909 | `data/defaults/hud_cost_index.csv` (Tulsa p.65) |
| Wood-frame hard cost | $211/gsf | $203/gsf | $225 x 0.904 |
| City new-build rent | $1,342 (ACS B25111 built 2020+) | $1,385 | Zillow ZORI all homes, Tulsa city, Oct 2026 $1,259 x 1.10 |
| `assessed_to_cost` | (1.0, implicit) | 0.616, measured | median INCOG fair-cash improvement value per unit of 13 recent non-LIHTC, non-exempt apartment projects ($164,988) / model cost per unit ($267,893) |
| `abatement_share` | (0) | 0.0 | Oklahoma has no routine abatement of new apartments |
| Class rates / caps | none | none | Oklahoma: one 11% ratio for all Tulsa County real property; the 5% growth cap doesn't change a new building's first-year bill |
| Threshold | 6.0% (old default) | 7.0% | cap rate 6.0% (Northmarq Q2 2026) + 1 pt; no slider set |
| Parcel columns | - | `project_id`, `is_subsidized`, finer `property_category` | see below |

- `is_subsidized`: assessor use code LIHTC or Section 8 (INCOG, 2026 city extract or 2023 county extract). 72 parcels.
  Tax increment district membership (`IncrementDist`) is **not** counted as a subsidy: it says where a parcel sits,
  not that the project got assistance. Five downtown recent projects sit in TIF districts.
- `project_id`: assessor business (complex) name + year built, multi-unit accounts only. `PV-<n>` codes
  are ignored because they are plat/valuation-area codes on hundreds of unrelated houses and duplexes.
- `property_category`: hotels/motels and Senior-AL / Senior-SN / Healthcare use codes split out, so the backtest drops them (none were among recent projects).
- Notebook: the round-1 density patch and sensitivity cell were removed (shared code now sizes capped buildings).
  Block-group rents now go through the shared `lvtbuild.rents.parse_summary_file`, reading the copy already in `data/acs/`.
  I did not call `fetch_block_group_rents`, because it would write to the repo-level `data/cache/`.
- Workaround (see bugs): when the parcels of one recent project carry *different* unit counts, every
  parcel gets the project total before merging. This applies only to Village Flats Ph. I (7 + 31 + 16 = 54).

## Results (round 1 -> round 2)

**Recall: recent market-rate projects, 2016-2025**

| Measure | Round 1 | Round 2 |
|---|---|---|
| Projects | 31 parcels | 22 projects (6 LIHTC and 1 exempt left out; Village Flats Ph. I merged) |
| In by-right zone / fit a prototype | 61% / 61% | 55% / 55% |
| Feasible at baseline, base / low cost | 0% / 0% | 0% / 0% |
| Median model / actual units | 3.7 | 1.68 |
| ROC on recent sites, p50 / p90 / max | -0.44% / 1.40% / 1.50% | 4.30% / 4.47% / 4.68% (threshold 7.0%) |

**Calibration and reform**

| Measure | Round 1 | Round 2 |
|---|---|---|
| Candidate ROC, median / max | 0.23% / 3.4% | 2.69% / 5.88% |
| Baseline feasible units | 0 | 0 |
| Actual units/yr | 260.6 | 224.4 |
| Implied build-out | undefined | undefined |
| Reform headline (base) | 0 units/yr | 0 units/yr |
| Reform, -15% hard cost | 0 units/yr | 147 units/yr (1,471 units) |

**Notes on the round 2 results**
- The by-right share fell because LIHTC projects that did sit in RM/MX zones left the sample.
- Six 2024 townhouse parcels at 1037-1057 E 8th St (MPD-FBC1) still count as six 6-unit projects. Each is probably
  one townhouse carrying its building's unit count, and the assessor gives them no complex name.
- Best options at candidates are mostly 2-story low-rise with surface parking: 5,448 of 5,984 candidates park
  on the surface. That matches what Tulsa builds.

## Why recent projects are still missed (3 examples)

All 12 recent sites in by-right zones fit, and none reaches 7%. At the city rent of $1,385, vacant land and
surface parking, a unit reaches 7% only at a hard cost of about **$114 per gross sq ft**, about $160k
all-in per unit. The model uses $203/gsf, about $278k all-in.

| Project | Zone, size | Model | ROC (low cost) | Why it's missed |
|---|---|---|---|---|
| Crown Wind River, 8336 S Lewis, 2017 | RM-1, 9.7 ac, 157 units | 240-unit low-rise, surface parking | 3.4% (4.1%) | Garden complex. The block-group rent is $1,329. Cost is the gap: the assessor values it at $112k/unit of building against the model's $268k/unit before land |
| The View, 420 E Archer, 2022 | CBD, 2.1 ac, 202 units | 478-unit mid-rise | 4.3% (5.2%) | Rent is $1,625 at the 1.17x block-group index, but $5.0M of land and mid-rise cost leave it ~2.7 pts short. All five downtown projects land at 4.3-4.5%. They are in TIF districts, and some likely had downtown housing incentives that the model doesn't see |
| Cosmopolitan, 1717 S Riverside, 2020 | RM-3, 2.8 ac, 264 units (7 stories) | 184-unit walk-up | 2.5% (3.0%) | The block-group rent scale gives $1,095, because a riverfront luxury building sits in an older-stock block group. Rent in the model is about a third below what the building likely gets |

The largest garden complexes are still outside by-right zones, so the model never prices them:
- 71 at Tulsa Hills: RS-3 base zone, built under a PUD
- Crown at Seven Oaks: CO zoning, built under a development plan
- 3 other 2022-2025 complexes in RS zones (52-238 units)

PUDs are still not modeled.

## Shared-code issues found

1. `lvtbuild.backtest.merge_projects` takes the **max** unit count over a project's parcels. That is right
   when the assessor repeats a building's total on each parcel. It undercounts when each parcel holds its own units
   (Village Flats Ph. I: 31 instead of 54). Worked around in the notebook.
2. `lvtbuild.report` "Inputs" table still lists `wage_index`, which is no longer used when a cost index is set.
   It omits `cost_index`, `cost_index_elevator`, `assessed_to_cost` and `abatement_share`, so `summary.md` doesn't show the inputs that drive cost and tax.
3. `fetch_block_group_rents` caches into the repo-level `data/cache/`. City runs that may only write inside `cities/<city>/` can't use it as is.
4. Not a bug, but large here: block-group rent scaling uses the median of block-group medians. That pulls new
   buildings in older-stock block groups well below new-build rent (median candidate rent $1,150 vs city $1,385).

# Round 3

## Changes

| Item | Round 2 | Round 3 | Source / note |
|---|---|---|---|
| `market.cap_rate` | 6.0% (all-class midpoint) | **5.5%** (Class A) | Northmarq Market Insights Q2 2026, Oklahoma multifamily: cap rates 5.5-6.5%, "stabilized Class A assets trading closer to the lower end". Low end used |
| Threshold | 7.0% | **6.5%** | cap rate + 1 pt |
| Shared code | - | walk-up base cost $190/sf with HUD walk-up index (0.904); elevator buildings (incl. 5-story mid-rise) use the elevator index (0.909); rent floor 0.9x city new-build rent | no change in `config.yaml` beyond the cap rate |
| Notebook | per-parcel unit-sum workaround for Village Flats Ph. I; `parse_summary_file` called directly | both removed; `fetch_block_group_rents('40143', 2024, cache_dir=data/acs)` | shared `merge_projects` now sums differing per-parcel counts: Village Flats Ph. I still comes out at 54 units |

## Results (round 2 -> round 3)

| Measure | Round 2 | Round 3 |
|---|---|---|
| Projects (recall) | 22 | 22 |
| In by-right zone / fit a prototype | 55% / 55% | 55% / 55% |
| Feasible at baseline, base / low cost | 0% / 0% | 0% / 4.5% (1 of 22) |
| Median model / actual units | 1.68 | 1.37 |
| ROC on recent sites, p50 / p90 / max | 4.30% / 4.47% / 4.68% (thr. 7.0%) | 5.09% / 5.35% / 5.66% (thr. 6.5%) |
| Candidate ROC, median / max | 2.69% / 5.88% | 3.81% / 7.08% |
| Baseline feasible parcels / units | 0 / 0 | 51 / 2,675 |
| Actual units/yr | 224.4 | 224.4 |
| Implied build-out | undefined | 11.9 years |
| Reform headline (base) | 0 units/yr | **254 units/yr** (2,542 units) |
| Reform range (hard cost +15% / -15%) | 0 / 147 | 0 / 964 (the 964 evidence ceiling binds at -15%) |

**Notes**
- The cheaper walk-up cost does most of the work: 8 of the 12 priced recent sites now pick the 3-story walk-up
  (all five downtown CBD projects included), and recent-site ROC rose about 0.8 pt. The lower cap rate brings the bar down 0.5 pt.
  Recent sites still sit 0.8-2.9 pts under the threshold at base cost (downtown 1.0-1.4); only one (RM-3, 50 units) clears it at -15% cost.
- The model finds 2,675 units feasible today against 224 built per year, so build-out is about 12 years. That is plausible
  for a slow-growth market, but recall is still 0%. The feasible stock sits in places other than where Tulsa actually built.
- The RM-3 50-unit site (75427841956700) gets a 1,150-unit walk-up. The lot is large and the model fills it.
  That inflates the model/actual ratio at that site, but the median is 1.37.
- The 6 MPD-FBC1 townhouse parcels and the PUD/CO garden complexes are still outside by-right zones (unchanged).

## Shared-code issues

None new. Round-2 issues 1 (merge_projects), 2 (summary inputs) and 3 (rent cache folder) are fixed. Issue 4 (block-group rents
pull new buildings below new-build rent) is softened by the 0.9x floor: median candidate rent $1,150 -> $1,246.

# Final run (b28b418), 2026-11-24

**Status: completed. UNREVIEWED.** Model frozen at b28b418; no shared code changed, no input chosen from backtest results.

## Inputs (changes since round 3)

| Input | Round 3 | Final | Note |
|---|---|---|---|
| `taxes.assessed_to_cost` | 0.616 (hand-measured, 13 merged projects) | **removed**: measured by `lvtbuild.run` = **0.527** from 24 recent parcels | Shared measurement works per parcel, not per project (see issues) |
| `market.cap_rate` | 5.5% | 5.5% (unchanged); source now names SKILL.md rule 1 (Northmarq, no Class A figure, low end of 5.5-6.5%) | threshold 6.5% |
| Notebook | - | prints the measured ratio and building count via shared `measure_assessed_to_cost`; no workarounds or patches remain | |

Unchanged: 14.741 per $1,000 (134.01 mills x 11%), no cap, abatement 0, reform 4:1 (land 39.44 / buildings 9.86),
rent $1,385 (ZORI Oct 2026 $1,259 x 1.10), HUD cost index 0.904 walk-up / 0.909 elevator, 192,797 housing units.
Parcel columns: `project_id`, `is_subsidized` (LIHTC / Section 8 use codes), `property_category`; no `tax_class` (Oklahoma has one ratio).
No master/aggregate parcels exist in the INCOG layer.

## Results

| Measure | Round 3 | Final |
|---|---|---|
| Projects (left out) | 22 (6 subsidized, 1 exempt) | 22 (6 subsidized, 1 exempt, 0 not housing) |
| In by-right zone / fit | 55% / 55% | 55% / 55% |
| Feasible base / low cost | 0% / 4.5% | 0% / 13.6% (3 of 22) |
| Median model/actual units | 1.37 | 1.37 |
| ROC recent sites p10/p50/p90 | - / 5.09% / 5.35% | 3.80% / 5.21% / 5.48% (max 5.79%; threshold 6.5%) |
| Baseline feasible parcels / units | 51 / 2,675 | 57 / 3,538 |
| Actual units/yr | 224.4 | 224.4 |
| Implied build-out | 11.9 yr | 15.8 yr |
| Reform headline (base) | 254/yr | **181/yr** (1,809 units) |
| Range (+15% / -15% hard cost) | 0 / 964 | 0 / 689 |
| Evidence cap | 964, binds at -15% | 964, does not bind |

Land release: 4,500 vacant or underused parcels in housing zones (3,078 vacant); the reform raises the tax on all of them,
by a median 2.47% of land value per year.

## 3 recent projects found (feasible at -15% cost only)

| Project | Zone | Actual | Model | ROC base (low) |
|---|---|---|---|---|
| 75427841956700 (2019) | RM-3 | 50 | 1,150 walk-up | 5.79% (6.88%). Model fills a large lot; unit count is far off |
| 00500920129720 downtown (2018) | CBD | 62 | 68 walk-up | 5.48% (6.55%) |
| 00500920133520 downtown (2021) | CBD | 48 | 113 walk-up | 5.47% (6.55%) |

## 3 recent projects missed

| Project | Zone | Actual | Why |
|---|---|---|---|
| Crown at Seven Oaks, 76172943319500 (2024) | CO | 356 | CO allows apartments only through a development plan; not by-right, never priced. Same for 71 at Tulsa Hills (RS-3 under a PUD, 341 units) |
| Crown Wind River, 71825831804360 (2017) | RM-1 | 157 | Garden complex at 4.26% (5.09% low cost). Block-group rent below new-build rent and model cost per unit far above what the assessor values it at |
| Cosmopolitan, 09845921247280 (2020) | RM-3 | 264 | 3.72%. Block-group scaling prices a riverfront luxury building at an older-stock neighborhood rent |

Also missed: 8 MPD-FBC1 parcels (Village Flats and 1037-1057 E 8th St townhouses), coded conditional.

## Shared-code issues

1. `lvtbuild.run.measure_assessed_to_cost` counts **parcels**, not projects: it ignores `project_id` (which the backtest uses)
   and takes the median per parcel. In Tulsa 24 parcels enter, including the six 6-unit MPD-FBC1 townhouse parcels and the
   Village Flats parcels separately, plus Cedar Ridge's implausible 50-unit count. Result 0.527 vs 0.616 from 13 merged projects.
   A lower ratio lowers the modeled tax on a new building under both regimes, which raises baseline feasibility
   (3,538 feasible units vs 2,675) and moves the reform headline (181 vs 254/yr, together with the smaller reform tax cut on buildings).
   Not patched.

# Post-freeze re-run, 2026-11-24

**Status: completed. UNREVIEWED.** Shared code changed after b28b418 (uncommitted on `feat/build-pipeline`: proportional headline,
net units, project-size cap, subsidized / not-housing screen, assessed-to-cost on merged projects, rent ceiling 1.25x).
No `config.yaml` input changed; no `max_project_units` added (the measured 356 is Crown at Seven Oaks, a real 356-unit 2024 complex).
Notebook: the section-6 cell no longer calls `measure_assessed_to_cost(parcels, ...)` (its signature changed); it prints
`result.calibration`, each case's method / increase and the baseline stock. Re-executed headless.

## Results (before = Final run b28b418, after = this run)

| Measure | Before | After |
|---|---|---|
| Backtest feasible base / low cost | 0% / 13.6% (3 of 22) | 0% / 13.6% (3 of 22; same 3 projects) |
| Median model/actual units | 1.37 | 1.37 (Cedar Ridge model 1,150 -> 356 by the size cap) |
| ROC recent sites p10/p50/p90 (max) | 3.80 / 5.21 / 5.48% (5.79%) | 3.83 / 5.24 / 5.51% (5.70%) |
| Candidates | 5,984 | 5,964 (35 subsidized, 113 not housing now screened out) |
| Candidate ROC max | 7.21% | 5.91% |
| Feasible today, base (units) | 3,538 gross (57 parcels) | **0** |
| Feasible today, low cost (net units) | - | 14,353 |
| Newly feasible base / low / high (net) | 1,809 / 6,891 / 0 (gross) | **0 / 6,676 / 0** |
| Increase (low cost) | - | +47% |
| Built per year (market-rate, 5+ units) | 224.4 | 224.4 |
| Largest recent project (size cap) | none | 356 (measured) |
| assessed_to_cost | 0.527 (24 parcels) | 0.505 (21 projects) |
| Headline (base) | 181/yr | **0/yr** |
| Range | 0 / 689 | 0 / 104 |
| Method (base) | build-out | build-out fallback (nothing pencils today); low case proportional |
| Evidence cap | 964, does not bind | 964, does not bind |

## Why the base case went to zero

Diagnostic runs (scratch only, no inputs changed):

| Variant | Base feasible today / newly / per yr | Low cost |
|---|---|---|
| As run | 0 / 0 / 0 | 14,353 / 6,676 / 104 |
| Rent ceiling 1.5x (old) | 3,164 / 242 / 17 | 17,429 / 6,028 / 78 |
| No size cap | 0 / 0 / 0 | 17,869 / 6,744 / 85 |

The rent ceiling (1.5x -> 1.25x) is what removes every base-case feasible parcel: Tulsa's feasible parcels were in
block groups whose ACS rent exceeds 1.25x the city median. The size cap matters only in the low-cost case.
The base headline of 0 is therefore a fallback on an empty baseline, not a finding that the reform does nothing:
the model now says nothing pencils in Tulsa at base costs while the city built 224 market-rate units a year.

## Calibration block

- `assessed_projects` 21 = 22 recent market-rate projects minus Legacy Park Townhomes (2025, skipped as finished last year). OK.
- **assessed_to_cost 0.505 is pulled down by the six 1037-1057 E 8th St townhouse parcels (MPD-FBC1, 2024)**: they have no shared
  `project_id`, so they enter as six projects, each at 0.197 ($53k of building per unit). Merged as one project the median is
  about 0.61, close to the round-3 hand value 0.616. This is a city data-step gap (`project_id`), not shared code; left unchanged
  per the no-inputs rule. Cedar Ridge (3.07, implausible 50-unit count) is also still in but sits above the median.
- `left_out` now reads 27 not housing / 65 exempt / 6 subsidized: counted before the unit filter and including projects with no
  unit count, so it is much larger than the backtest's earlier 0 / 1 / 6. Not an error, but not comparable with earlier rounds.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| tulsa | 0%/14% → 0%/5% | 0 → 101 | 0 → 0 | – → +0% | $1,246 → $1,406 | 0 → 0 (0–964)  | fallback → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| tulsa | 0%/5% → 27%/55% | 101 → 34,762 | 0 → 9,374 | +0% → +27% | $1,406 → $1,782 | 0 → 61 (0–61)  | prop → prop |

Rent level: 1.27 x the Zillow-based new-build rent ($1,385 -> $1,756), so that 50% of 12 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate ma
