# Fort Collins backtest notes

**UNREVIEWED.** All config values and the zoning table were chosen by an agent and have not been reviewed.
The run is `model.ipynb`; outputs are in `outputs/` (`backtest.json`, `backtest_projects.csv`, `backtest_detail.csv`, `summary.md`).

## Parcels

- **60,693 real-property parcels** have a polygon point inside the City of Fort Collins city limits.
  - Account, value and improvement data come from Larimer County Assessor public exports (tax year 2026, run 2026-08-24).
  - Polygons come from the county's `GIS_ParcelOwnerSHP.zip`.
  - The account file lists 71,448 real accounts with situs city "FORT COLLINS". The gap is mostly condo units without their own polygon, plus situs addresses outside the limits.
- **Units recorded: 76,698.** ACS 2024 counts 77,858 (1-year) and 74,558 (5-year) housing units, so the unit field is about complete.
- **Field coverage:**

| Field | Share | Notes |
|---|---|---|
| year built | 93.2% | the rest are vacant lots |
| units | 93.3% | NA only on parcels with no building |
| lot area | 100% | 8,960 parcels with zero or missing assessor `LANDGROSSSF` use polygon area |
| zone | 100% | |
| block group | 100% | |

- **Values:** Colorado "actual value" is market value at the appraisal date, so no conversion was applied.
- **Units:** the sum of `LANDUNITCOUNT` on improvement abstract codes 12xx (residential) and 92xx (exempt residential). In this data the unit field is the dwelling-unit count: code 1231 (9+ units) averages 39 per row.
- **Year built:** `BLTASYEARBUILT` of the parcel's highest-value building. Phased complexes get the main building's year.
- **Exempt:** `ACCTTYPE == "Exempt"`.
- **Condo:** a condo improvement abstract (1237/1238/1239) or a condo property type.
- **Tax:** 6.44 per $1,000 of market value. This is the full bill in tax area 1100: (6.80% × 38.638 local mills) + (7.05% × 54.090 school mills).
  - It is the median effective rate on all 234 in-city 9+ unit apartment parcels and on those built 2016–2025.
  - New buildings in metro districts pay more (the value-weighted mean for new buildings is 7.06).

## Recent projects vs permits

- **Found in the assessor data:** 49 parcels with 5+ units and year built 2016–2025, holding **4,971 units**.
  - That is 497 per year: 2016: 860, 2017: 1,095, 2018: 744, 2019: 368, 2020: 214, 2021: 634, 2022: 497, 2023: 285, 2024: 171, 2025: 103.
- **Census Building Permits Survey, Fort Collins place, units in 5+ unit buildings:**
  - 2014: 323, 2015: 405, 2016: 1,345, 2017: 698, 2018: 640, 2019: 607, 2020: 172, 2021: 458, 2022: 497, 2023: 619, 2024: 310, 2025: 957.
  - That is 6,303 units over 2016–2025, or 5,764 over 2014–2023 (allowing a two-year permit-to-completion lag).
- **The assessor data captures about 79–86% of permitted 5+ units.** Why the rest are missing:
  - Condo-platted buildings appear as single condo parcels, not one project.
  - Projects permitted in 2024–25 are not finished.
  - Some projects are on CSU or other exempt land.

## Recall (each recent site put back to a vacant lot, current taxes)

| | |
|---|---|
| Projects / units | 49 / 4,971 |
| In a by-right multifamily zone | 100% |
| Fits a prototype | 100% |
| Feasible at baseline | **0%** |
| Feasible at baseline, hard costs −15% | **0%** |
| Median model/actual units | 3.65 |

- **Exclusions:** 47 sites are candidates. 2 are `not_underbuilt` because their assessed land value is $0 (an assisted-living site and a parcel the assessor carries as a duplex), so the screen cannot judge them.
- **Return on cost across the 47 sites:** median 3.1%, range 1.5% to 5.0%.

## Calibration (today's parcels)

- 5,625 candidates.
- **0 feasible at baseline**, so annual conversion and implied build-out are undefined.
- At hard costs −15%, 86 candidates pencil at baseline. The backtest does not report this case.
- Actual production is 497 units per year.

## Why nothing pencils

- At the city rent, a new unit has an ROC of about 3.7% before land:
  - Cost is $292k per 800 sf unit: hard cost $221/gsf (wood frame $225 × wage index 0.964 on labor) plus 35% soft cost, on 976 gsf.
  - NOI is $10.8k: rent $1,713 × 12 × 0.95 × 0.65, less $1.9k tax.
- **Reaching 6% on a free lot needs about $2,615 per month.** That is 53% above the ACS median gross rent for units built in 2020 or later.
- Block-group rents (clipped at 1.5×) only push the best sites to 5.0%.
- So the model's cost, opex and threshold settings are inconsistent with the 400–1,000 units per year Fort Collins actually builds. A 6% ROC against a 5.38% cap rate leaves a thin development spread, and $225/gsf hard is high for 3-story garden walk-ups.

## Spot checks

All projects were missed, so instead of "3 found" there are 3 missed and the 3 closest to feasible.

| Parcel | Zone | Lot (sf) | Model | Actual | ROC | Why |
|---|---|---|---|---|---|---|
| 1663551, 2163 Cutting Horse Dr (2017) | LMN | 746,226 | walk-up, 205 units | 323 units | 2.7% | Actual density of 18.9 du/ac exceeds today's LMN cap of 12 du/ac. It was probably approved under the pre-2024 code, a PUD or an affordable bonus (not checked). Land at $22.4M ($109k per model unit) sinks ROC. |
| 1676414, 149 Remington St (2021) | D | 10,891 | walk-up, 31 units | 79 units, 5 stories | 2.2% | The rules table holds Downtown to the most restrictive map height (3 stories); the real site is mapped higher. Land at $1.57M on a small lot. |
| 1678709, 1775 Ashlar Dr (2022) | MMN | 581,918 | walk-up, 1,712 units | 317 units | 3.0% | No density cap, coverage or FAR in MMN, so the model fills the setback envelope at 3 stories (5.4× actual). Cost per unit, not land, keeps ROC low. |
| 1672211, 255 Johnson Dr (2021) | CG | 109,379 | mid-rise, 481 units | 193 units | **5.0%** (best) | Envelope oversizes the building 2.5×. A higher block-group rent lifts ROC, but it is still below 6%. |
| 1667186, 251 Lupine Dr (2019) | CCN | 245,591 | walk-up, 683 units | 161 units | 4.5% | Same oversizing (4.2×). Low land cost per unit; rent limits ROC. |
| 1673141, 240 Osiander St (2025) | CCN | 35,198 | walk-up, 81 units | 25 units | 4.5% | Oversized 3.2×; rent limits ROC. |

## Top reasons for misses

1. **Cost/rent economics.** No site reaches 6% ROC at today's ACS new-build rent with $225/gsf hard cost, 35% soft cost and 35% opex. This is the only reason feasibility fails.
2. **Envelope oversizing.** Fort Collins has no coverage, FAR or parking limits, so model units run a median 3.65× actual. Real projects are shaped by open space, landscaping and building-separation standards that are not in the table. Oversizing does not change ROC much, because cost scales with units, but it inflates any feasible stock.
3. **Zoning simplifications.** Downtown is held to the base 3-story height. LMN density is capped at 12 du/ac, but older projects were built denser. PUDs and overlays are ignored.

## Data problems and assumptions

- **No valid Census API key.** LVTShift's `.env` holds the template placeholder. Block-group rents (B25064) and the place-level B25111/B25001 values were read from the ACS 2024 table-based summary files on www2.census.gov, which need no key. That is the same variable as `fetch_block_group_rents`.
- **Cap rate** is a Denver all-class average (Matthews Q3 2026). No verified free Fort Collins survey was found.
- **Notebook patch.** `lvtbuild.prototypes.fit_prototype` keeps the full envelope gross area when a density cap cuts the units. The notebook works around this; see the next section.
- **Reform revenue neutrality is wrong for Colorado.** It is computed by applying 6.44 to every parcel's market value. Commercial property is actually taxed at about 23 per $1,000 (27% assessment rate), so the land and building rates (11.02 / 5.51) are not true revenue-neutral rates for Colorado's classified system.

## Gap in shared code (worked around, not patched)

- **What:** `lvtbuild/prototypes.py` `fit_prototype` caps `units` by the density limit but not `gross_sqft`. In LMN it produced negative ROC: the model paid for three stories over the whole lot but rented only 12 du/ac.
- **Workaround:** the notebook monkey-patches it (`PATCH_DENSITY_GROSS`).
- **Suggested fix:** when the cap binds, set `gross = units × unit_size / efficiency` and adjust the footprint to match.

# Final run (b28b418)

UNREVIEWED: every config value and data choice below was made by an agent and has not been checked by a person. `model.ipynb` was rewritten to the current template and re-executed headless; everything in `outputs/` was rewritten. Inputs were set by the SKILL.md rules, not by looking at backtest results.

## Inputs, and what changed since round 1

| Input | Round 1 | Final |
|---|---|---|
| Cap rate / threshold | 5.38% (Matthews Denver all-class) / 6% fixed | **5.0% / 6.0%**: rule 1, Northmarq. No Fort Collins or Northern Colorado report exists, so the state's only report (Denver) is used. Q1-Q3 2026 Denver reports state no cap rate; the latest that does (Q4 2025) gives an average of about 5.0%, with no Class A figure or range |
| Rent | ACS B25111 built-2020+ $1,713 | **$2,107**: Zillow ZORI all homes, Fort Collins, Oct 2026 $1,915.17 × 1.10 |
| Costs | wage index 0.964 on labor | **HUD cost index 0.961 walk-up / 0.973 elevator** |
| Assessed-to-cost | none (1.0) | **0.789, measured** from 42 recent market-rate buildings |
| Tax | 6.44 on every parcel | **6.44 residential (default and new buildings)**; class rates 23.18 (commercial, agricultural: 25%) and 24.11 (industrial, vacant land: 26%) from the measured assessment ratios × tax area 1100 levies (92.728 mills) |
| Abatement | none | 0 (no Colorado program; recent apartment bills show the full rate) |
| Reform rates | land 11.02 / building 5.51 | **land 10.79 / building 5.39** (revenue neutral across classes) |

Parcel fields added in `prep_parcels.enrich`:
- **tax_class**: the Colorado classification holding most of a parcel's value in the value-detail export.
- **project_id**: owner name and subdivision for apartment accounts. This merges, for example, the 4 Crowne at Old Town North and 4 Foothills (Cycle) buildings.
- **is_subsidized**: any of these:
  - matched to HUD's LIHTC database (ArcGIS layer, by address or project name);
  - owned by a housing authority or nonprofit (Housing Catalyst, CARE Housing, Volunteers of America, and others);
  - account type `Partial Exempt`.
- **property_category**: the account type, replaced by the occupancy when any building is a nursing home, assisted living, hotel or similar.
- **Shared polygons:** 6,471 accounts share a polygon with other accounts (condo units, commercial condos, mobile homes, possessory interests). They are treated as condos. Larimer has no master parcels that aggregate other accounts' values, so none were dropped.

Notebook changes:
- Removed the `PATCH_DENSITY_GROSS` monkey-patch, because `fit_prototype` now trims gross area when the density cap binds.
- Removed the Census API try/except and the summary-file helper. The notebook now calls `fetch_block_group_rents(FIPS, 2024, cache_dir=data/acs)`.
- Block groups now use LVTShift's `match_to_census_blockgroups`.

## Results

| Measure | Round 1 | Final |
|---|---|---|
| Recent projects tested | 49 parcels | **33 projects, 4,350 units**. Left out: 3 not housing (memory care, senior living, assisted living), 3 exempt, 1 subsidized (Oakridge Crossing) |
| In a by-right zone / fits a prototype | 100% / 100% | **100% / 97%** (1 has no land value) |
| Feasible, base / −15% hard cost | 0% / 0% | **66.7% / 87.9%** |
| Median model / actual units | 3.65 | **2.90** |
| ROC on recent sites, p10 / p50 / p90 | median 3.1% | **5.4% / 6.4% / 8.2%** (max 8.7%); threshold 6.0% |
| Baseline-feasible parcels / units today | 0 | **2,347 / 522,592** |
| Actual units per year | 497 | **435** |
| Implied build-out | undefined | **1,201 years** (model assumes 10) |
| Reform headline | none | **~130 units/yr; the evidence ceiling binds.** Range 33-130. Uncapped: 826 base, 33 at −15% cost, 1,085 at +15% cost |

- **Newly feasible:** 78 parcels and 8,257 units, of which 5,553 are in MMN.
  - 9 existing apartment complexes ("Multiple Unit") supply 5,260 units. They are big, low-density garden complexes rebuilt as dense walk-ups that sit just under 6% today and just over it under the reform (for example 1524151: 2,042 units, ROC 5.98% → 6.05%).
  - One of them, Oakbrook Manor I (0647357, LIHTC, 752 units), is flagged subsidized but is still a candidate. See the shared-code issues below.
  - Spot checks:
    - 1589304, CG, 44,503 sf, walk-up, 106 units, 5.99% → 6.07%.
    - 1600380, MMN, 6,372 sf, walk-up, 12 units, 5.996% → 6.05%.
    - 0110710, CG, 42,689 sf, walk-up, 101 units, 5.95% → 6.02%.
  - Every newly feasible parcel sits within about 0.1 points of the threshold.
- **Land release:** 2,779 vacant or underused parcels sit in housing zones, 2,390 of them vacant. The reform raises tax on all 2,779, by a median 1.63% of land value per year. Most vacant land is in the 26% class, where the land rate rises from 24.1 to 40.4 per $1,000.
- **The baseline-feasible stock is far too large.** 1,158 vacant parcels alone carry 219,000 feasible units. Fort Collins zones have no FAR or coverage limits in the rules table, so the setback envelope at 3 stories gives very large buildings on big lots (median 34 units, max 25,025 on one parcel). The calibration ratio is therefore meaningless here. The headline is set by the evidence ceiling, not the stock.
- **The cost range is not ordered by cost** (33 low < 826 base < 1,085 high, uncapped), as in other cities: at −15% cost most parcels already pencil at baseline.

## Three recent projects missed

1. **Uncommon, 302 S College Ave** (1660764). Zone D, built 2016, 114 units, 5 stories.
   - Model: walk-up, 104 units, ROC 5.43% (6.28% at −15% cost).
   - The rules table holds Downtown to its most restrictive mapped height (3 stories), and land is $135/sf.
   - The new ZORI-based rent scaled to the block group doesn't cover downtown land.
2. **Bucking Horse, 2163 Cutting Horse Dr** (1663551). Zone LMN, built 2017, 323 units.
   - Model: low-rise, 205 units (the 12 du/ac cap), ROC 5.25%.
   - The actual density (18.9 du/ac) exceeds today's LMN cap, so it was likely approved under the old code or a PUD.
   - The land ($22.4M) is spread over fewer units.
3. **Union on Elizabeth, 1208 W Elizabeth St** (1667188). Zone CC, built 2018, 105 units, 5 stories.
   - Model: walk-up, 252 units, ROC 5.61% (6.52% at −15% cost).
   - It is student housing near CSU, rented by the bed, so ZORI understates its rent per unit. Land is $100/sf.
   - The other CSU-area student projects miss for the same reason, all at 5.5-5.7%: Stadium Apartments, The Standard (2 parcels) and West Plum.

## Three recent projects found

1. **Northfield Commons townhomes, 821 Mangold Ln** (1679644). LMN, 2023, 20 units. Model: low-rise, 20 units, ROC 7.97%.
2. **Enclave at Redwood** (1687689, 2 parcels merged). LMN, 2025, 50 units. Model: low-rise, 47 units, ROC 7.97%.
3. **The Mark, 255 Johnson Dr** (1672211). CG, 2021, 193 units. Model: mid-rise, 481 units, ROC 8.04%. Feasible, but the size is oversized 2.5×.

## Top reasons projects are missed

1. **Land at $100-140/sf in Downtown and the CSU-area zones (CC, HMN, D).** 8 of the 10 priced misses sit at 5.2-5.7% (the others: 830 S College 4.8%, a 12-unit Northfield condo row 2.8%). Student and downtown rents likely run above the block-group-scaled ZORI. The 11th miss (883 Torino Cir, a senior-housing building) has no land value.
2. **Zoning simplifications:**
   - Downtown is held to 3 stories.
   - The LMN 12 du/ac cap binds below what older projects built.
3. **Envelope oversizing** (median 2.9× actual) inflates units on found sites and inflates the feasible stock. It changes ROC little.

## Shared-code issues (not patched)

- **`backtest.merge_projects` counts units once when every parcel has the same count.** In Larimer data each parcel holds its own units. North Flats (ACTARUS LLC, 3 recent parcels of 5 units each) counts as 5 units instead of 15. Effect: −10 units over 10 years (about −1 unit/yr in the actual rate). No other project here hits this.
- **`screen` keeps `is_subsidized` parcels as candidates.** The flag only removes them from the backtest. Oakbrook Manor I (LIHTC, 752 units) is 9% of the newly feasible stock. The screen also keeps nursing homes and hotels, which contribute 472 units. The headline is capped, so it is unchanged; the uncapped base would be about 9-15% lower without them.
- **No FAR or coverage limits in the rules table** (a city data gap, not code). Together with the 3-story setback envelope, this makes the baseline stock (522,592 units) and the implied build-out meaningless. The evidence ceiling, not the stock, sets the headline.

# Post-freeze re-run

UNREVIEWED. Shared code changed after b28b418 (proportional headline, net units, project size cap, screen drops subsidized and non-housing, assessed-to-cost on merged projects, rent ceiling 1.25x). No `config.yaml` input changed. The notebook's run cell now reads `result.calibration` instead of calling `measure_assessed_to_cost(parcels, ...)`; nothing else changed. It was re-executed headless and `outputs/` rewritten.

## Before -> after

| Measure | Final run (b28b418) | Post-freeze |
|---|---|---|
| Backtest feasible, base / -15% cost | 66.7% / 87.9% | **60.6% / 87.9%** |
| Median model / actual units | 2.90 | **1.72** (size cap pulls oversized sites down) |
| ROC on recent sites p10 / p50 / p90 | 5.4% / 6.4% / 8.2% | 5.4% / 6.3% / 8.0% |
| Candidates | 5,133 | **5,016** (213 subsidized and 70 non-housing now screened out) |
| Feasible today, parcels / units | 2,347 / 522,592 (gross) | **2,226 / 197,504 net** |
| Newly feasible units, low / base / high cost | 333 / 8,257 / 10,851 (gross) | **447 / 4,016 / 5,218 net** (72 parcels in base) |
| Increase (newly / today) | n/a | **+0.2% / +2.0% / +5.1%** |
| Market-rate units built per year | 435 | 435 (10 yr, 33 projects) |
| Largest recent project (size cap) | none | **406 units, measured** (Cycle, 312 E Foothills Pkwy: 4 buildings merged; a real project, so no `max_project_units` override) |
| Assessed-to-cost | 0.789 (42 buildings) | **0.816 (28 merged projects, 2025 completions skipped)** |
| Method | 10-year build-out | **proportional** |
| Headline (range) | ~130/yr, cap binds (33-130) | **~9/yr (range 1-22); cap 130 does not bind** |
| Uncapped, low / base / high | 33 / 826 / 1,085 | 0.8 / 8.8 / 22.2 |

## What changed and why

- **The headline fell from 130 to about 9 units a year.** The proportional method scales the city's actual pace (435/yr) by how much the reform enlarges the feasible stock. That is only 2%, because today's model stock is very large (197,504 net units; implied build-out 454 years). The large stock comes from the missing FAR and coverage limits in the rules table (see the final run). In principle that overstatement cancels between numerator and denominator. It cancels only if the envelope inflates both stocks alike, and nothing checks this.
- **Newly feasible halved (8,257 -> 4,016).** Three causes:
  - The 406-unit cap trims the giant garden-complex rebuilds; 1524151 alone had 2,042 units.
  - Net units subtract the existing apartments on those complexes.
  - Oakbrook Manor I (LIHTC) and the nursing homes and hotels are now screened out.
- The newly feasible parcels are now mostly vacant or commercial land in E, CG, HC and MMN. Three of them hit the 406-unit cap. All sit within about 0.1 points of the 6.0% threshold, as before.
- **Backtest share feasible fell 66.7% -> 60.6%.** Capping the oversized sites at 406 units removed some scale; two large recent sites now miss (Cycle 5.61%, Quarry 5.66%). Harmony 23 (369 actual) sits at 6.00%.

## Notes on calibration and data

- The calibration block looks sound:
  - The size cap is a real project.
  - Built per year (435.04) matches the backtest's actual pace.
  - Left out: 3 not housing, 3 exempt, 1 subsidized, the same as the backtest.
- **Fractional unit counts are a pre-existing data quirk.** Four recent projects have fractional `existing_units` (for example Union on Elizabeth 104.86, Uncommon 113.87), so the window totals 4,350.4 units. The units come from `prep_parcels`, which splits units across accounts. The effect is negligible.
- The cost range is now ordered by cost (1 low < 9 base < 22 high), unlike in the final run.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| fort_collins | 61%/88% → 70%/88% | 197,504 → 211,545 | 4,016 → 2,513 | +2% → +1% | $2,079 → $2,114 | 9 → 5 (1–82)  | prop → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| fort_collins | 70%/88% → 48%/88% | 211,545 → 151,608 | 2,513 → 7,703 | +1% → +5% | $2,114 → $1,934 | 5 → 22 (2–22)  | prop → prop |

Rent level: 0.92 x the Zillow-based new-build rent ($2,107 -> $1,928), so that 50% of 32 recent market-rate projects, re-run as vacant lots, pencil today
