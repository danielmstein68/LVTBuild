# Spokane, WA: backtest notes (2026-11-23)

**UNREVIEWED.** Agent run. Config sources and the zoning rules table have not been checked by a person.

## Data and coverage
- Parcels: Spokane County Assessor `Parcels` layer (the LVTShift source), downloaded for the city bounding box (105,467) and kept where a point inside the parcel lies in the City of Spokane limits: **81,357 parcels**, all unique PID_NUM. That is a plausible count: ACS has 102,834 housing units, and 64,600 parcels are "Single Unit".
- The LVTShift layer has no year built or unit count. Those come from the Assessor's parcel data file downloads: `comm_impr_info` (apartment buildings, `num_units`, `year_built`) and `res_impr_info` (dwellings; condos flagged by house type "88 Condo").
- Values: land = `land_value`; building = `assessed_amt - land_value`. WA assesses at 100% of market value, so no conversion. Exempt = `taxable_amt <= 0` (as in LVTShift).
- Coverage after standardizing: lot area 100% (from geometry); year built 90.3%; units 84.9%; zone 99.8% matched to a rules row (126 CA1 + 1 outside the map); block group 100%; block-group rent estimate 82.5% (the rest get the city rent).
- **Unit counts are missing for many apartments.** 365 of 1,101 "Five-Plus Unit" parcels have apartment building records with `num_units = 0`. 100 of them were built in 2016-2025 ($564M assessed), and they are concentrated in 2022-2025 (59 parcels, $369M), e.g. 849 E Magnesium Rd (2023, $89M), 4415 E Longfellow Ave (2024), 1411 E Iron Bridge Way (2023), 206 W Riverside Ave (2022). I set their units to unknown rather than estimating them, so **the backtest misses most of the recent boom**.

## Recent projects vs permits
- Backtest projects (5+ units, built 2016-2025, units recorded): **38 parcels, 1,261 units** (126/yr). By year built: 2016 4/252, 2017 5/63, 2018 1/5, 2019 8/250, 2020 5/194, 2021 13/440, 2022 1/48, 2023 1/9, 2024-25 none.
- Census Building Permits Survey, Spokane city (place 67000), 5+ unit permits 2016-2025: **210 buildings, 4,370 units** (2016 443, 2017 463, 2018 435*, 2019 117, 2020 178*, 2021 220*, 2022 234, 2023 962, 2024 896, 2025 422; * imputed years, "months reported" = 0). 2015-2024 permits (lagged a year for completion): 4,419.
- So the parcel data captures about 29% of permitted 5+ units. The causes are the missing unit counts above, permits not yet completed or assessed (2024-25), and projects split into several parcels or condo parcels.

## Recall (baseline, as vacant lots)
- In a by-right zone: 100%. Fit a prototype: 100%. **Feasible at baseline: 0%; feasible at low cost (-15%): 0%.**
- Median model/actual units: **4.6x**. The model always fits the tallest allowed prototype over the whole envelope. Real Spokane projects are garden or podium buildings at lower density.
- Baseline ROC on the 38 sites: 0.9% to 4.7% (median 2.4%), against a 6% threshold.

## Calibration (today's parcels)
- 67,714 candidates; **baseline feasible: 0 parcels, 0 units**. Actual units/year: 126 (parcel data) or about 437 (BPS). Annual conversion and implied build-out years are undefined (division by zero).

## Why nothing pencils
A walk-up unit (800 sf net, 976 sf gross) costs about $229k hard at $225/sf x wage factor 1.044, or $309k with 35% soft costs. NOI = $1,637 x 12 x 0.95 x 0.65 = $12.1k, less tax at 10.14/1,000 on $309k ($3.1k) = $9.0k. That is a ROC of 2.9% before land. Reaching 6% needs rent of about $2,900/month or a cost of about $150k per unit. Spokane builders evidently build for much less than the national default (smaller units, garden walk-ups), and many use the city's 8/12/20-year MFTE property-tax exemption, which the baseline ignores. Concrete high-rise ($325/sf) downtown gives ROC under 1%.

## Spot checks (no project was "found", so 3 closest misses and 3 furthest)
| Parcel | Zone | Built | Lot sf | Model | Model units / actual | ROC | Why missed |
|---|---|---|---|---|---|---|---|
| 26221.0902 | O-35 | 2016 | 193,654 | walk-up | 581 / 96 | 4.65% | Highest rent index and cheap land; still below 6%. Envelope far larger than the garden complex built. |
| 34031.0007 | R1 | 2019 | 212,192 | walk-up | 228 / 60 | 3.70% | Land use "Inst Lodging" (likely senior or group). R1 caps density at 10 du/ac on sites over 2 acres (about 48 units), which is not in rules.csv, so model units are overstated. |
| 25236.0057 | OR-55 | 2020 | 218,131 | walk-up | 656 / 144 | 2.99% | The 55 ft limit rules out the 60 ft mid-rise prototype, so it is a walk-up on the whole envelope. Cost vs rent. |
| 35192.2918 | DTS | 2021 | 23,970 | high-rise | 294 / 60 | 0.87% | 12-story concrete at $325/sf; the actual building is about 5 stories. |
| 35202.0708 | DTG | 2019 | 17,618 | high-rise | 216 / 51 | 0.87% | Same: tallest-prototype rule plus concrete cost. |
| 35173.1323 | DTU | 2021 | 37,488 | high-rise | 461 / 134 | 0.88% | Same. |

## Tax rate check
- `millage_info` 2026 total levy for TCA 0010 (71,300 of 81,357 city parcels): 10.1442 per $1,000. The taxable-weighted mean over all city TCAs is 10.136.
- Against the Assessor's 2026 `charge_info` (A/V Principal Regular + Excess), parcel tax / taxable value on TCA 0010 parcels has a median of 10.144 and an aggregate of 10.07; Five-Plus Unit parcels aggregate 10.34. So the millage is the full ad valorem bill. Non-ad-valorem fees (stormwater, weed, conservation, aquifer) are excluded.

## Reform run (summary.md)
- Base costs: 0 newly feasible units, **0 units/yr**. Low costs (-15%): 17,754 newly feasible units, 1,775/yr uncapped, capped at 514/yr (the split-rate evidence ceiling binds). High costs: 0. Reform rates at 4:1 (revenue-neutral): land 22.94, buildings 5.73 per $1,000.
- Land release: 6,506 vacant or underused parcels in housing zones (4,440 vacant); median tax increase 1.28% of land value per year.

## Assumptions and workarounds
- Zone code = zoning map `ZoneLabel` (height suffix and center type). R1/R2 are treated as by-right multifamily (Table 17C.111.115-1 permits multi-unit buildings), with coverage 35% (per-building footprint). See `zoning/notes.md`.
- Block-group rents come from the ACS 2024 5-year table-based summary file (B25064), because the Census API key in LVTShift's `.env` is rejected.
- City limits come from the county `City_Boundaries` layer (last edited 2022).
- Year built = newest apartment building on the parcel, else the largest commercial building, else the newest dwelling.
- `spokane_data.py` holds the downloads and caches (`data/`, gitignored). `make_notebook.py` regenerates `model.ipynb`.

## Final run (b28b418), 2026-11-24

**UNREVIEWED.** Agent run on the frozen model. No model code changed; inputs were set before looking at backtest results.

### Inputs (and what changed since round 1)
| Input | Final | Round 1 | Note |
|---|---|---|---|
| Cap rate | 5.7% (threshold 6.7%) | 6.0% (flat 6% threshold) | Rule 2: Northmarq has no free Spokane or WA report. Kidder Mathews 2026 Q4 Eastern WA study, p.6: 50+ units built 2010-current, 2026 YTD. |
| assessed_to_cost | measured 0.591 (87 buildings) | not set | Removed from config; measured by `run.measure_assessed_to_cost`. |
| Rent | $1,591 | $1,637 (ACS built 2020+) | Zillow ZORI Spokane city Oct 2026 $1,446.69 x 1.10. |
| Cost index | HUD walk-up 1.018, elevator 1.020 | wage index 1.098 | Spokane locality, HUD 2024 TDC limits. |
| Tax rate | 10.144 per $1,000 | same | Full consolidated levy, TCA 0010; no caps or classes in WA. |
| Abatement | 0.50 | 0 | MFTE (RCW 84.14): 47 of 87 recent market-rate buildings carry code MFUH; mean exempt share of building value 0.504 (median 0.82, value-weighted 0.60). |
| Reform ratio | 4 | 4 | Unchanged (LVTShift states none). |

Parcel changes (`spokane_data.prepare_parcels`):
- **Unit counts estimated where the Assessor left them at 0**: building sq ft / median sq ft per unit of records with counts in the same vintage band (564 before 1980, 672 for 1980-2009, 1,074 from 2010). 2,616 apartment records citywide; 62 of the 91 backtest projects (2,246 of 3,145 units) use an estimate. This brings most of the 2022-2025 boom (round 1's main gap) into the test.
- Only finished buildings count (`pct_complete` = 100; 293 apartment records under construction ignored).
- `project_id` = street address without unit; `is_subsidized` = DOR or GOVT exemption; `property_category` marks Inst Lodging and senior-care buildings as care. No master parcels exist to drop.
- Rents via shared `fetch_block_group_rents('53063', 2024, cache_dir=data/acs)` (Census key rejected; summary-file fallback). The notebook's own rent loader (`sd.block_group_rents`) is no longer used.

### Results
- **Backtest projects**: 91 market-rate projects, 3,145 units (left out: 4 not housing, 22 exempt, 4 subsidized).
- In by-right zone 96.7%; fit 96.7%; **feasible at baseline 3.3%** (3 projects); at low cost 23.1%.
- Median model/actual units **3.19x**; roc_baseline on recent sites p10 4.6% / p50 5.2% / p90 6.3% (max 8.0%), threshold 6.7%.
- **Calibration**: 2,657 baseline-feasible parcels, **66,610 units**; actual 314.5 market-rate units/yr (BPS: about 437 5+ units/yr permitted, all types); conversion 0.47%/yr, **implied build-out 212 years**.
- **Reform headline: 514 units/yr** (range 233-514 across hard costs +-15%); **the evidence cap binds** in the base and low cases (uncapped base 1,512/yr from 15,123 newly feasible units; low 763/yr; high 233/yr, uncapped). 58% of the base stock (8,816 units) is one 66-acre vacant GC-70 parcel (25291.9067); without it the base would still be 631/yr uncapped and capped at 514. Newly feasible parcels sit just under the line (ROC about 6.6-6.7% baseline).
- Land release (unchanged): 6,506 vacant or underused parcels in housing zones (4,440 vacant); the reform raises tax on all of them, median +1.28% of land value per year. Reform rates: land 22.94, buildings 5.73 per $1,000.

### Three projects found
| Parcel | Address | Zone | Built | Actual / model units | ROC | Why found |
|---|---|---|---|---|---|---|
| 26221.0902 | 8808 N Indian Trail Rd | O-35 | 2016 | 96 / 581 | 7.85% | Cheap land ($3.50/sf) in a high-rent block group; garden walk-up. |
| 35213.2735 | 1415 E 11th Ave | CC1-NC | 2019 | 6 (est.) / 64 | 8.00% | Cheap land ($12/sf) on a small infill lot. |
| 35274.0717 | 4107 E 28th Ave | R1 | 2024 | 16 (est.) / 34 | 7.47% | R1 walk-up allowed by right since 2024; high-rent block group. |

### Three projects missed
| Parcel | Address | Zone | Built | Actual / model units | ROC | Why missed |
|---|---|---|---|---|---|---|
| 36201.0016 | 849 E Magnesium Rd | O-35 | 2023 | 420 (est.) / 3,442 | 4.75% | 26-acre garden complex in a low-rent block group; 94% of its building value is MFTE-exempt (model uses the 0.50 average). Envelope far larger than what was built. |
| 35173.1323 | 15 N Grant St | DTU | 2021 | 134 / 115 | 4.70% | East Central rents below city median; MFTE 100%. Cost vs rent gap of about 2 points. |
| 35176.3518 | 1411 E Iron Bridge Way | LI | 2023 | 97 (est.) / - | - | LI allows housing only within 1/4 mile of the river, entered as conditional, so not by-right. |

### Why projects are missed
1. **Rent vs cost**: median site ROC 5.2% vs a 6.7% threshold. Spokane's new-build rent ($1,591) is low against near-national HUD costs; with costs -15%, 23% of projects pencil. Real builders evidently build cheaper (garden walk-ups, smaller units) or accept lower yields.
2. **MFTE is uneven**: about half of recent buildings get a near-full building exemption and half none; the model applies the 0.50 average to all, which understates the incentive where builders actually used it.
3. **Envelope over-fit**: model units 3.2x actual on large sites (walk-up over the whole lot).
4. Minor: zone rules (LI conditional, CA1 not in rules), and unit estimates from sq ft (62 projects).

### Shared code
No bugs found that change results. Note: the summary range (233-514) is not monotonic in cost because lower costs make more parcels feasible already (the summary says so).

## Post-freeze re-run, 2026-11-24

**UNREVIEWED.** Shared code after b28b418 (uncommitted): proportional headline, units net of existing homes, project size cap, screen drops subsidized and non-housing parcels, assessed-to-cost on merged projects (skipping the last year), rent ceiling 1.25x. **No config inputs changed.** Notebook: only the API changes (`calibrate(...)` replaces `measure_assessed_to_cost`, passed to `run_city(calibration=...)`; prints `baseline_stock` and method; diagnostics store the calibration block). Edited via `make_notebook.py`, re-executed headless.

### Before -> after
| Measure | Final run (b28b418) | Post-freeze |
|---|---|---|
| Backtest share feasible (base / low cost) | 3.3% / 23.1% | 1.1% (1 project) / 23.1% |
| Median model/actual units | 3.19x | 2.95x |
| Feasible today, base (net units) | 66,610 (2,657 parcels) | 10,394 (36 parcels) |
| Newly feasible, base (net units) | 15,123 | 11,317 (73 parcels) |
| Increase (newly / today) | - | +109% base; +8% low; high 0 / 0 |
| Market-rate built per year | 314.5 | 314.5 |
| Largest recent project (size cap) | none | 420 units, measured (849 E Magnesium Rd, 2023, units estimated from sq ft) |
| assessed_to_cost | 0.591 (87 bldgs) | 0.591 (86 projects) |
| Headline (range) | 514/yr, capped (233-514) | **342/yr (0-342)** |
| Method | build-out (10 yr) | proportional (base, low); build-out fallback for high (nothing feasible today) |
| Evidence cap 514/yr | binds | does not bind |

Low case: 104,564 net units feasible today, 8,817 newly -> 26.5/yr. High case: nothing pencils today or under the reform -> 0.

### What drives the change
- **Rent ceiling 1.25x** ($1,989) is the main one: the best block groups lose rent, so the baseline-feasible stock falls from 2,657 to 36 parcels. Candidate ROC max is 6.75% against a 6.7% threshold; everything feasible or newly feasible sits at the ceiling rent, within about 0.1 point of the line.
- **Size cap 420** now binds on nearly every feasible parcel: both stocks are mostly large R1 lots (20-40 acres; 55 of 73 newly feasible parcels are R1) each at exactly 420 units. The 66-acre GC-70 parcel (25291.9067) that was 58% of the old stock is no longer newly feasible.
- The largest project (420) is a real 26-acre garden complex; its count is a sq-ft estimate but not clearly a data error, so no `max_project_units` was added.

### Concerns (not fixed, shared code or rules)
- Headline rests on a knife edge: 36 vs 73 parcels within ~0.1 point of the threshold, all at the 420 cap and the rent ceiling. The range (0-342) shows it.
- Large R1 tracts take 420-unit low-rise/walk-up projects by right. Worth checking the R1 rules row (middle-housing density limits) in `zoning/`.
- Calibration `left_out` (not_housing 7, exempt 70, subsidized 5) now counts all recent parcels including those with unknown units, and the backtest's `recall.left_out` reports this city-wide block, not the exclusions behind its 91 projects (round 1: 4 / 22 / 4). Counts are not comparable across the two runs.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| spokane | 1%/23% → 1%/19% | 10,394 → 6,486 | 11,317 → 8,065 | +109% → +124% | $1,591 → $1,594 | 342 → 391 (0–391)  | prop → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| spokane | 1%/19% → 49%/75% | 6,486 → 310,997 | 8,065 → 18,566 | +124% → +6% | $1,594 → $2,153 | 391 → 19 (6–25)  | prop → prop |

Rent level: 1.35 x the Zillow-based new-build rent ($1,591 -> $2,149), so that 50% of 88 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate ma

## Zoning fix: large-site density (2026-11-30)

Checked R1/R2 against SMC 17C.111.205 and .210 (Ord. C36810, effective 2026-01-18). The rules row was
right that multi-unit buildings are permitted in R1 and R2 with **no density maximum on sites of 2 acres
or less** (Building Opportunity for Housing, 2024), no FAR, 35% footprint per building, 40 ft. It
was missing the density limit on larger sites: 10 du/acre (R1) and 20 du/acre (R2) above 2 acres.
Entered with the new optional rules column `density_applies_above_sqft` (87,120). RMF and RHD have no
density maximum at any size, so the 420-unit RMF projects are what the code allows.

| | Before | After |
|---|---|---|
| Feasible today (net units) | 310,997 | 263,533 |
| Newly feasible (net) | 18,566 | 17,287 |
| Increase | +6% | +7% |
| Headline (units/yr) | 19 (6–25) | 21 (6–26) |

R1 is still 65% of units feasible today and 69% of newly feasible units, from ~15,000 ordinary lots
where a 3-story walk-up of about 9 units is legal and pencils at the calibrated rent. That is what the
code allows, not a data error. The open question is the method: the city's pace of building (314/yr)
comes from 2016-2025, mostly before R1 allowed apartments, so it doesn't yet reflect that capacity.
Not modeled: 17C.111.210(J)(1) measures the 2 acres net of critical areas; the 2,450 sq ft footprint
cap on lots of 7,000 sq ft or less (35% entered, understating small lots); 250 sq ft outdoor area per unit.
