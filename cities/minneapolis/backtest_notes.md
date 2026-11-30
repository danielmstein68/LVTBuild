# Minneapolis backtest: sanity checks

**UNREVIEWED.** Run 2026-11-23, `model.ipynb`, year 2026, window 2016-2025, min 5 units. Outputs: `outputs/backtest.json`, `outputs/backtest_projects.csv`, `outputs/backtest_projects_detail.csv`.

## Headline

**The baseline finds where apartments were built but says none of them pencil.** 95% of recent projects sit in a by-right multifamily zone and 89% fit a prototype, but **0% are feasible at base or low cost**. Median return on cost on the recent sites is 1.2% (90th percentile 2.4%, max 3.6%) against a 6% threshold. Today, 0 of 15,920 candidates reach even 4%. So baseline feasible stock is 0 and the conversion rate / implied build-out are undefined, and the reform headline is 0 units/year. The pro forma, not the data or the zoning, is what fails here (see "Why nothing pencils").

## Parcels

| Check | Value |
|---|---|
| Assessor records (2026 assessment) | 132,079 building records -> **131,075 parcels** (625 PINs had several building records; collapsed, units summed) -> 131,012 after merging multi-parcel projects |
| Expected | Hennepin County layer has 128,754 Minneapolis parcels; the city table adds 2,409 PINs (95% exempt public land: parks, city, MnDOT) with no county polygon |
| Year built | 88.0% (missing: vacant land, condo garage stalls) |
| Units | 89.1% (TOTALUNITS for apartments/mixed use; 1/2/3 from property type for small homes; unknown for commercial/industrial) |
| Lot area | 100% (assessor PARCELAREA, polygon area as fallback) |
| Zone | 99.99% (14 parcels outside both layers) |
| Block group | 100%; 304 of 398 city block groups have an ACS median rent |
| Values | Minnesota estimated market value = 100% of market; no conversion |

Screen (today): candidate 15,920; no by-right multifamily 42,908 (mostly UN1); condo 25,451; no fit 37,017 (mostly Interior 1/2, 2.5 stories); exempt 4,633; not underbuilt 3,519; recent construction 1,549.

## Recent projects vs permits

| Source | Projects | Units | Per year |
|---|---|---|---|
| Assessor, 5+ units, built 2016-2025, as recorded | 323 parcels | 32,736 | 3,274 |
| Same, after merging multi-parcel projects | **260** | **25,598** | **2,560** |
| Census BPS, Minneapolis 5+ unit permits 2016-2025 | 264 bldgs | 24,763 | 2,476 |
| Census BPS, 2014-2023 (two-year permit-to-completion lag) | 280 bldgs | 27,274 | 2,727 |

BPS by year (5+ units): 2014 1,808; 2015 1,354; 2016 2,724; 2017 2,094; 2018 3,414; 2019 4,646; 2020 3,207; 2021 3,066; 2022 3,563; 2023 1,398; 2024 351; 2025 300 (www2.census.gov/econ/bps/Place/Midwest Region/mwYYYYa.txt, place 43000).

After the merge the assessor count is within 3-7% of permits. Condominium buildings are recorded unit by unit, so condo projects are missing from the recent set (about 780 condo units built 2016-2024, mostly 2017 and 2019). Some recent projects are 4d affordable / LIHTC buildings (MPHA, Currie Commons, Malcolm Yards), which the market-rate model is not meant to find.

Where they were built (units): Corridor 6 8,025; Transit 30A/30B 7,093; Corridor 4 2,695; Core 50 2,171; Transit 10 2,042; Transit 15/20 2,598; Interior 3 484; Interior 2 281; Corridor 3 153; Production 56.

## Recall

| Measure | Share |
|---|---|
| In a by-right multifamily zone | 95.4% |
| Fits a prototype | 89.2% |
| Feasible, base cost | 0% |
| Feasible, low cost (-15%) | 0% |
| Median model / actual units (fits) | 1.36 |
| Exclusions | candidate 232, no_fit 16, no_by_right_multifamily 12 |

Model units on the 232 fitting sites total 49,954 against 23,875 actual: the model fills downtown and Transit 30 lots to base FAR with 12-story concrete, where actual buildings were often smaller (and some downtown towers bigger).

## Spot checks

Found (no site is feasible; these are the three closest):

| Site | Zone | Lot (sq ft) | Model | Actual | ROC | Why |
|---|---|---|---|---|---|---|
| 4901 France Ave S | CM3_BFC4 | 32,508 | walk-up, 79 units | 47 units, 5 stories, 2025 | 3.6% | Block-group median rent $3,501 (2.5x the city reference, clipped to 1.5x). Corridor 4 allows 4 stories, so the 5-story mid-rise does not fit and the 3-story walk-up is used |
| 721 1st St N | DT1_BFC6 | 35,918 | mid-rise, 125 | 124, 7 stories, 2018 | 3.6% | North Loop, block-group rent 1.83x reference (clipped to 1.5x); unit count almost exact. Actual 7 stories exceeds the Corridor 6 base height (premiums) |
| 730 1st St N | RM3_BFC6 | 117,640 | mid-rise, 361 | 217, 6 stories, 2020 | 3.2% | Same area. Model fills 3.0 FAR; the actual project used less |

Missed:

| Site | Zone | Lot (sq ft) | Actual | Reason |
|---|---|---|---|---|
| 495 Malcolm Ave SE (Malcolm Yards) | PR1_BFT15 | 56,956 | 210 units, 2022 | PR1 makes 4+ units conditional (approved by CUP); 4d affordable |
| 187 Humboldt Ave N (Currie Commons) | PR1_BFC4 | 72,360 | 187 units, 2023 | Same: PR1 conditional use; LIHTC project |
| 2201 Jefferson St NE | UN2_BFI2 | 40,920 | 112 units, 4 stories, 2020 | Interior 2 allows 2.5 stories / 35 ft; the project predates the July 2023 code. Why it was allowed then (old district, PUD or variance) was not checked |

The 16 `no_fit` misses: 10 in UN2/RM1 + Interior 2 (10-112 units, several built 2023-2025 under the current code at 2-2.5 stories; **LVTBuild has no prototype under 3 stories**, so small 2.5-story apartment buildings that Interior 2 allows can never fit); 5 adjacent 2,037-2,205 sq ft lots in UN3_BFC3 with 5 units each (2024 row-style project, below the 5,000 sq ft minimum lot, separate owners so not merged); and 2 slivers of larger sites (e.g. 2713 38th Ave S, 4,252 sq ft, 53 units).

## Why nothing pencils

Per unit (800 sq ft net, 976 gross), base costs, Minneapolis wage index 1.2035:

| Construction | Hard $/gsf | Cost/unit incl. 35% soft | Tax/yr at 18.99 | ROC at $1,709 rent | Rent needed for 6% |
|---|---|---|---|---|---|
| Wood walk-up/mid-rise | 245.6 | ~$324k + land | $6,428 | 1.8% | ~$3,600 |
| Podium | 283.8 | ~$374k + land | $7,383 | 1.4% | over $4,000 |
| Concrete | 354.8 | ~$467k + land | $9,158 | 0.7% | far above |

1. **Rent input is low for new market-rate units.** ACS B25111 "built 2020 or later" ($1,709 gross) likely includes many subsidized/4d units (not checked); even with the 1.5x block-group ceiling ($2,564) wood frame reaches only 3.7%.
2. **Operating expenses (35% of effective gross income) are charged before property tax**, and Minnesota's apartment tax (about 1.9% of value, roughly 30% of gross rent here) comes on top, so total expenses are about 65% of gross income. Market pro formas usually carry 35-45% including taxes. This is in shared `assumptions.py`/`proforma.py`, not city config.
3. **Cost per unit** ($324k-$467k before land, plus the wage index of 1.20 on 45% of cost) is at the high end for Minneapolis wood frame.

With 0 baseline-feasible units the calibration ratio (built per year / feasible stock) cannot be computed. Actual building ran at ~2,560 units/year (2016-2025), falling to ~300-350 permitted units/year in 2024-2025.

## Data problems and assumptions

- **Assessor building records**: the city table has one record per building; parcel values repeat. Collapsed to one row per PIN (units summed; year built and use from the building with most units).
- **Multi-parcel projects** repeat the building's total units on every PIN. 35 groups (same owner, year, unit count, within 300 m) were merged into one site (lot, land and building values summed). This heuristic may merge two real buildings by the same owner, and it misses projects whose PINs have different owner names.
- **Land value after development**: recent sites keep today's land value, assessed after construction (backtest caveat in `backtest.py`).
- **No Census API key**: the LVTShift `.env` key is a placeholder and the Census API now refuses keyless calls. Block-group rents (B25064), B25111 and B25001 were read from the ACS 2024 table-based summary files on www2.census.gov.
- Tax rate: observed median bill / market value for non-exempt apartments built 2016-2023 = 18.99 per $1,000; statutory build-up from the proposed payable-2026 rate card gives 18.69-18.95.
- Zoning simplifications are listed in `zoning/notes.md`; the main ones for the backtest are base FAR/height (premiums ignored) and no max lot area.

## Round 2 (fixed shared code)

**UNREVIEWED.** Run 2026-11-23 on the revised `lvtbuild/` (opex 27% + 6% other income, threshold = cap rate + 1 point, every prototype x parking option priced, 2-story low-rise, surface parking, class rates, HUD cost index, `project_id` merge in the shared backtest).

### Inputs changed (old -> new)

| Input | Round 1 | Round 2 |
|---|---|---|
| Rent, city new build | $1,709 (ACS B25111 built 2020+, gross, includes subsidized) | **$1,924** = Zillow ZORI all homes, Minneapolis city, Oct 2026 $1,748.97 x 1.10 |
| Construction cost scaling | wage index 1.2035 on labor share | **HUD 2024 TDC index**: walk-up 1.177, elevator 1.171 (wage index kept as fallback only) |
| `assessed_to_cost` | 1.0 (default) | **0.42**, measured: median 2026 assessed building value per unit of 195 recent market-rate APARTMENT projects ($169,175) / model podium cost per unit ($400,996 = 800/0.82 x $260 x 1.171 x 1.35). 189 of 195 are "Frame with Concrete" (podium). Against wood-frame cost it would be 0.49 |
| `abatement_share` | none | **0**: no routine abatement in Minneapolis; recent market-rate apartments pay the full 18.99 |
| Tax classes | one rate (18.99) for all | `new_building_class: apartment` (18.99, default); `class_millage` measured as median bill / market value: residential homestead 14.80, residential non-homestead single unit 15.48, commercial/industrial 33.72, 4d low income rental 3.87, cooperative 12.17. No caps in Minnesota. Parcel `tax_class` from Hennepin property type + city HOMESTEAD flag (`tax_classes.py`) |
| Threshold | 6.0% (assumption default) | **6.3%** = cap rate 5.3% + 1 point (no slider set) |
| Reform rates (revenue neutral, by class) | land 40.07 / building 10.02 (single class) | apartment class land 39.78 / building 9.94 |
| Multi-parcel projects | merged in the notebook (parcels dropped from all runs) | `project_id` (same heuristic: owner, year, units, within 300 m; 35 projects over 98 rows); merged by the shared backtest |
| Subsidized | not flagged | `is_subsidized` = Hennepin type LOW INCOME RENTAL (class 4d); 39 projects left out. TIF not available in public data |
| Block-group rents | notebook read of the summary file | shared `lvtbuild.rents.parse_summary_file` on the cached city file |

### Results (old -> new)

| Measure | Round 1 | Round 2 |
|---|---|---|
| Recent projects tested (units) | 260 (25,598) | 203 (21,560); left out 17 exempt, 39 subsidized (4d), 1 not housing |
| In a by-right multifamily zone | 95.4% | 97.5% |
| Fits a prototype | 89.2% | 93.6% |
| Feasible, base cost | 0% | 0.5% (1 project) |
| Feasible, low cost (-15%) | 0% | 13.8% |
| Median model / actual units | 1.36 | 0.99 |
| ROC on recent sites p10 / p50 / p90 / max | - / 1.2% / 2.4% / 3.6% | 2.6% / 3.9% / 5.5% / 6.4% |
| Candidates today | 15,920 | 19,396 |
| Baseline feasible today | 0 parcels / 0 units | 80 parcels / 10,869 units |
| Actual units per year (market-rate) | 2,560 (all recent) | 2,156 |
| Annual conversion / implied build-out | undefined | 19.8% / 5.0 years |
| Reform headline (cost channel) | 0 units/yr | **832 units/yr** (731 at -15% cost, 0 at +15%); evidence ceiling 1,081 does not bind |

The recent sites now sit about 2.4 points below the threshold at the median instead of 4.8. Return on cost tracks the block-group rent index almost one for one (correlation 0.99 across recent sites), so the model finds the projects in the highest-rent block groups (downtown, North Loop, Linden Hills) and misses the rest. Only 200 12th Ave S (DT1/Transit 20, 2021, 225 units; rent capped at 1.5x = $2,886) clears 6.3% at base cost.

### Recent projects still missed

| Site | Zone | Built | Actual | Model | ROC | Why |
|---|---|---|---|---|---|---|
| 2500 2nd St NE | CM2_BFC6 | 2022 | 209 units, 7 stories | mid-rise, 151 | 2.6% | Block-group median rent $942 puts the parcel at the 0.7x floor ($1,347). New buildings in older, low-rent tracts rent far above the tract median; the scaling cannot see that |
| 2630 University Ave SE (Stadium Village) | CM3_BFT30A | 2023 | 605 units, 16 stories | mid-rise, 314 | 3.0% | Student housing priced by the bed; block-group rent ($1,220, 0.98x) reflects student rentals, not purpose-built towers. Model's mid-rise is half the actual size |
| 3536 Nicollet Ave | CM2_BFC6 | 2022 | 204 units, 6 stories | walk-up, 140 | 3.1% | Same rent problem (block-group $1,235, 0.99x -> $1,533); at that rent even the cheapest prototype is about 3 points short |

Other remaining misses: 5 PR1/PR2 sites (conditional use; e.g. Malcolm Yards, now in the set because its parcel is typed APARTMENT, not 4d); 8 `no_fit` (five 2,037-2,205 sq ft row lots on Golden Valley Rd/Thomas Ave N below the minimum lot, one sliver of a larger site, two small Interior 2/Corridor 4 lots). 1425 4th St SE is a 5,012 sq ft McDonald's-owned parcel that carries the 308 units of the neighbouring Dinkytown student building (405 15th Ave SE): different owner, so the project-id heuristic does not merge it and the units are double counted.

## Round 3 (walk-up costs, Class A cap rate)

**UNREVIEWED.** Run 2026-11-23. Shared code: 2-3 story walk-ups priced at their own $190/sq ft base with the HUD walk-up index (1.177); elevator buildings, including the 5-story mid-rise, on the HUD elevator index (1.171); block-group rent floor 0.9x (was 0.7x); `merge_projects` counts repeated building totals once.

### Inputs changed

| Input | Round 2 | Round 3 |
|---|---|---|
| `market.cap_rate` | 5.3% (Northmarq Q2 2026 all-class 2026 average) | **5.1%**, Class A: midpoint of Northmarq Q2 2026 "Class A assets trading in the high-4% to mid-5% range" (p.4; same wording p.1). Broker commentary; CBRE H1 2026 market-by-class table is behind registration |
| Threshold | 6.3% | **6.1%** (cap + 1 point) |
| Notebook | block-group rents read with `parse_summary_file` on the cached file | `fetch_block_group_rents('27053', 2024, cache_dir='data/acs')`. No merge workaround existed (multi-parcel projects already used `project_id`) |

Nothing else in `config.yaml` changed.

### Results (round 2 -> round 3)

| Measure | Round 2 | Round 3 |
|---|---|---|
| Recent projects tested (units) | 203 (21,560) | 203 (21,560) |
| Feasible, base cost | 0.5% | **13.8%** (28 projects) |
| Feasible, low cost (-15%) | 13.8% | **34.5%** |
| Median model / actual units | 0.99 | **0.77** |
| ROC on recent sites p10 / p50 / p90 / max | 2.6 / 3.9 / 5.5 / 6.4% | **4.0 / 4.7 / 6.5 / 7.4%** |
| Candidates today (ROC p50 / p90) | 19,396 | 19,396 (4.1% / 5.4%) |
| Baseline feasible today | 80 parcels / 10,869 units | **1,099 parcels / 33,078 units** |
| Actual units per year (market-rate) | 2,156 | 2,156 |
| Annual conversion / implied build-out | 19.8% / 5.0 years | **6.5% / 15.3 years** |
| Reform headline (cost channel) | 832 units/yr (731 to 0) | **876 units/yr (653 at +15% cost to 1,081 at -15%)**; evidence ceiling 1,081 binds only in the -15% case |

Recent sites now sit about 1.4 points below the threshold at the median (2.4 in round 2). The cheaper walk-up base and the 0.9x rent floor (which lifts 2500 2nd St NE and similar low-rent block groups) did most of the work; the 0.2-point cap-rate cut moved the threshold only.

### Issue: prototype mix no longer matches what gets built

Of the 190 recent projects that reach the pro forma, the model now picks a **walk-up for 172 and a low-rise for 18; none get a mid-rise**, though 189 of 195 recent market-rate apartment projects are "Frame with Concrete" podium buildings of 5-7+ stories. The $190 walk-up base makes the smaller building the best ROC almost everywhere, so model/actual units fell to 0.77. Related: `assessed_to_cost` 0.42 was measured against the podium cost ($400,996/unit); against walk-up cost the measured ratio would be higher, so the tax on a modelled walk-up is likely understated. Not changed here (brief allows the cap rate only); worth re-measuring `assessed_to_cost` per construction type or a shared fix.

Still open from round 2: 1425 4th St SE (McDonald's-owned 5,012 sq ft parcel) carries the 308 units of 405 15th Ave SE, double counted; 5 PR1/PR2 conditional-use sites; 8 `no_fit` row lots.

## Final run (b28b418)

**UNREVIEWED.** Run 2026-11-24 on the frozen model (commit b28b418), `model.ipynb` re-executed headless. Shared code only: `fetch_block_group_rents('27053', 2024, cache_dir='data/acs')`, `run_city`, `write_outputs`, `backtest`; no monkey-patches or workarounds (none existed after round 3).

### Inputs (changes since round 3)

| Input | Round 3 | Final |
|---|---|---|
| `market.cap_rate` | 5.1% (midpoint of Northmarq Class A range) | **4.75%**: SKILL.md rule 1, low end of Northmarq Q2 2026's Class A range "high-4% to mid-5%" (no single Class A figure stated; "high-4%" read as 4.75%) |
| Threshold | 6.1% | **5.75%** (cap + 1 point; no slider) |
| `taxes.assessed_to_cost` | 0.42 in config (podium reference) | **removed; measured by shared code: 0.412 from 263 recent market-rate buildings** (wood-frame reference) |
| Unchanged | | rent $1,924 (ZORI Oct 2026 $1,748.97 x 1.10; latest month on 2026-11-23); HUD cost index walk-up 1.177 / elevator 1.171; 18.99 per $1,000 (class 4a, observed bills, no caps in MN); class rates as round 2; abatement 0; reform 4:1 -> land 39.78 / building 9.94; `project_id`, `is_subsidized` (4d), `property_category`, `tax_class` provided. No master/aggregate parcels in the Minneapolis data. |

### Results (round 3 -> final)

| Measure | Round 3 | Final |
|---|---|---|
| Recent projects tested (units) | 203 (21,560) | 203 (21,560); left out 1 not housing, 17 exempt, 39 subsidized |
| In a by-right multifamily zone / fits | 97.5% / 93.6% | 97.5% / 93.6% |
| Feasible, base / low cost | 13.8% / 34.5% | **18.7% / 43.3%** |
| Median model / actual units | 0.77 | 0.77 |
| ROC recent sites p10 / p50 / p90 | 4.0 / 4.7 / 6.5% | 4.0 / 4.7 / 6.5% |
| Baseline feasible today | 1,099 parcels / 33,078 units | **1,517 parcels / 45,445 units** |
| Actual units/yr (market-rate) | 2,156 | 2,156 |
| Conversion / implied build-out | 6.5% / 15.3 yrs | **4.7% / 21.1 yrs** |
| Reform headline (cost channel) | 876 (653-1,081) | **1,026 units/yr (856 at +15% cost to 1,081 at -15%)**; evidence ceiling 1,081 binds only in the -15% case |
| Land release | | 10,403 vacant/underused parcels in housing zones (2,077 vacant); reform raises tax on all, median +1.17% of land value per year |

Every recent project still gets a walk-up (173) or low-rise (17); none a mid-rise or podium, though nearly all were built as 5-7+ story podiums.

### Found (3)
| Site | Zone | Built | Actual | Model | ROC |
|---|---|---|---|---|---|
| 4901 France Ave S | CM3_BFC4 | 2025 | 47 | walk-up 79 | 7.5% (Linden Hills/Edina edge, rent at 1.5x ceiling) |
| 200 12th Ave S | DT1_BFT20 | 2021 | 225 | walk-up 102 | 7.4% (downtown East, high rent) |
| 1010 2nd St NE | CM2_BFC4 | 2020 | 175 | walk-up 119 | 6.8% (Northeast, near river) |

### Missed (3)
| Site | Zone | Built | Actual | ROC | Why |
|---|---|---|---|---|---|
| 2630 University Ave SE | CM3_BFT30A | 2023 | 605 | 4.3% | Student housing rented by the bed; block-group rent reflects older student rentals; model builds a walk-up (188 units), a third of the actual tower |
| 2500 2nd St NE | CM2_BFC6 | 2022 | 209 | 4.4% | Low block-group median rent ($942, at the 0.9x floor): new buildings in older tracts rent well above the tract median |
| 495 Malcolm Ave SE (Malcolm Yards) | PR1_BFT15 | 2022 | 210 | - | PR1 makes 4+ units conditional (CUP), so not by-right |

Top reasons for misses: block-group rent scaling understates new-building rents in low-rent tracts (ROC tracks the block-group index); prototype choice capped at walk-up/low-rise (no podium/mid-rise wins), so big sites are undersized; conditional-use districts (PR1/PR2, 5 sites); 8 `no_fit` small row lots. Still open: 1425 4th St SE (5,012 sq ft, McDonald's-owned) carries the 308 units of 405 15th Ave SE and is double counted (the owner-based `project_id` heuristic misses it; not changed, to avoid choosing inputs from backtest results).

### Shared-code issue: assessed_to_cost ignores `project_id`

`lvtbuild.run.measure_assessed_to_cost` works parcel by parcel. On multi-parcel projects the assessor repeats the building's total units on every PIN while each PIN holds only its share of building value, so value per unit is understated on those rows (263 rows measured vs 203 projects). Measured with projects merged first (`merge_projects`), the ratio is **0.488** instead of 0.412. Not patched. A higher ratio raises the modelled tax on new buildings, so the baseline feasible stock, recall and the reform headline here are somewhat overstated.

## Post-freeze re-run

**UNREVIEWED.** Run 2026-11-24 on the uncommitted post-freeze shared code (`feat/build-pipeline`). No `config.yaml` inputs changed; no `max_project_units` added. Notebook change only where the API changed: section 6 no longer calls `measure_assessed_to_cost(parcels, ...)` directly (it now expects merged projects) and prints `result.calibration` instead (edited in `make_notebook.py`, notebook regenerated and re-executed headless).

### Calibration (measured by shared code)

| Measure | Value |
|---|---|
| assessed_to_cost | **0.488** from 200 merged market-rate projects (was 0.412 from 263 parcel rows; matches the 0.488 measured by hand in the final round) |
| Largest recent market-rate project (size cap) | **605 units**, measured: 2630 University Ave SE (2023 student housing tower). A real building, not a data error, so no config override |
| Built per year | 2,156 market-rate units (unchanged) |
| Left out (all recent projects, incl. unknown unit counts) | 58 not housing, 65 exempt, 40 subsidized. Backtest still tests 203 projects / 21,560 units; the larger counts come from `city_history` counting projects with no unit count too |

### Results (final -> post-freeze)

| Measure | Final (b28b418) | Post-freeze |
|---|---|---|
| Feasible, base / low cost | 18.7% / 43.3% | **11.8% / 39.9%** |
| Median model / actual units | 0.77 | 0.77 |
| ROC recent sites p10 / p50 / p90 | 4.0 / 4.7 / 6.5% | 3.8 / 4.6 / 5.8% (max 6.2%) |
| Feasible today (base) | 1,517 parcels / 45,445 units (gross) | **445 parcels / 26,225 net units** (26,649 gross) |
| Newly feasible (base) | ~10,260 units (gross; 1,026 x 10-yr build-out) | **662 parcels / 13,809 net units** (14,665 gross) |
| Increase over today's feasible stock | - | **+53%** (low cost +36%) |
| Conversion / implied build-out | 4.7% / 21.1 yrs | 8.2% / 12.2 yrs |
| Method | 10-year build-out | **proportional** (base, low cost); build-out fallback at +15% cost |
| Uncapped units/yr (low / base / high cost) | 1,081+ / 1,026 / 856 | 783 / 1,135 / 1,442 |
| **Headline** | 1,026 (856-1,081) | **1,081 units/yr (783-1,081)** |
| Evidence ceiling 1,081 binds? | only at -15% cost | **yes at base and +15% cost** |
| Project size cap 605 binds? | n/a | yes on 20 candidate parcels (chosen projects at exactly 605 units, all cost cases) |

Land release unchanged: 10,403 vacant/underused parcels in housing zones (2,077 vacant), median tax rise 1.17% of land value per year.

### Notes

- The headline is now the evidence ceiling: 2,156 x 13,809 / 26,225 = 1,135 > 1,081.
- **+15% cost case mixes methods.** Nothing pencils today at +15% cost (0 of 19,074 candidates; max ROC 5.49% vs 5.75%), so that case falls back to the 10-year build-out: 14,423 newly feasible / 10 = 1,442 uncapped, more than the base case. The range's upper case therefore uses a different method than its other two cases; capped, it reads 1,081 either way.
- Lower recall at base cost (11.8% vs 18.7%) is the expected effect of the higher measured assessed_to_cost (higher modelled tax on new buildings), noted as a shared-code issue in the final round and now fixed.
- The 605-unit cap comes from a by-the-bed student tower (see "Missed" in the final round); it is the largest real project but atypical for the city. Left as measured per the brief.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| minneapolis | 12%/40% → 19%/40% | 26,225 → 27,863 | 13,809 → 5,690 | +53% → +20% | $1,924 → $1,919 | 1,081 → 440 (440–1,081)  | prop → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| minneapolis | 19%/40% → 47%/70% | 27,863 → 93,071 | 5,690 → 27,648 | +20% → +30% | $1,919 → $2,350 | 440 → 640 (303–979)  | prop → prop |

Rent level: 1.23 x the Zillow-based new-build rent ($1,924 -> $2,357), so that 50% of 190 recent market-rate projects, re-run as vacant lots, pencil today
