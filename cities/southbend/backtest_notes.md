# South Bend, IN: baseline backtest notes (2026-11-23)

**UNREVIEWED.** Nobody has checked the config values, the property-record-card parsing, or these numbers.
The zoning setup (`zoning/`) predates this run and was not changed.

## Result in one paragraph

The model finds every recent apartment site (11/11 in a by-right zone, 11/11 fit a prototype) but finds
**none of them feasible**, at base or low (-15%) hard costs, and finds **zero baseline-feasible units**
citywide (1,618 candidates, best baseline ROC 3.2%, 4.1% at low cost; threshold 6%). South Bend actually
built about **125 units/year** in 5+ unit buildings (1,247 units in 11 projects, 2016-2025). So the
calibration ratio is undefined: the model is far too pessimistic for South Bend at baseline. The reform
headline is **0 units/year** because the 2% circuit breaker binds on new apartments both before and
after the 4:1 split (ROC before = ROC after on every candidate).

## Parcels

| Check | Value |
|---|---|
| Parcel_Civic polygon rows, TAXDIST like SB | 47,158 |
| Parcels after dissolving multipart parcels (same PARCELID, repeated values) | 46,921 |
| LVTShift's filter (also PROP_CITY contains SOUTH BEND) | 44,337 rows; drops ~2,800 in-city parcels with blank PROP_CITY, mostly vacant lots, so not used |
| ACS 2020-2024 housing units, South Bend city | 47,775 |
| year_built filled | 81% (homes from YEAR_BUILT; 2,182 of 2,184 improved class-4xx parcels from property record cards; vacant lots blank) |
| existing_units filled | 76% (homes from property type; apartments from cards; non-residential commercial and vacant unknown) |
| lot area | 100% (from dissolved geometry) |
| zone | 99.9% (46,407 attribute join on PARCELID, 487 spatial fallback, 27 none); 96% of non-exempt parcels have a zone in rules.csv (unmatched: I 1,349, C 832, OS 154) |
| block group | 100% (TIGERweb 2020 block groups, centroid join); 139 of 237 county block groups have an ACS rent estimate |

Assessed values are Indiana "true tax value" (market value-in-use, no fractional ratio), used as market value.

### Year built and units: a separate source was needed
`Parcel_Civic.YEAR_BUILT` is 0 for all commercial-class parcels (class 4xx), which includes every
apartment building of 4+ units. Year built and units come from the county's **public property record
card PDFs** (the `PARCPRC` link on each parcel, https://engageblob.blob.core.windows.net/stjoseph/pdf/2026/<state parcel no>.pdf),
read with `prc.py` in this folder (2,184 cards downloaded, cached in `data/prc/`).
- Year built = YearBuilt of the highest-value improvement on the card.
- Units = sum of "# of Units" on the card's C/I building pages. On older complexes this field is often 0
  or blank on some buildings (e.g. a 9.2-acre complex shows 8), so 20-39 and 40+ family classes are floored
  at 20 / 40 (22 parcels). All 11 recent projects have card unit counts above the floor.
- Mixed-use commercial buildings whose card lists an "Apartment" use take the card units (24 parcels).
  Hotels are excluded.

## Recent projects (5+ units, built 2016-2025)

| Parcel | Address | Year | Units | Zone | Lot sq ft | Model proto / units | Rent used | ROC base | ROC with no property tax |
|---|---|---|---|---|---|---|---|---|---|
| 024-1003-0565 | 1924 Victory March Way | 2023 | 372 | U3 | 469,094 | walk-up / 865 | $1,558 | 1.6% | 3.9% |
| 018-5003-006603 | 230 Sycamore St | 2020 | 138 | DT | 33,983 | high-rise / 417 | $1,886 | 0.9% | 3.2% |
| 018-5098-3455 | 1028 N Eddy St | 2018 | 129 | NC | 60,212 | walk-up / 181 | $2,068 | 2.8% | 5.1% |
| 018-5105-3691 | 1145 N Eddy St | 2018 | 128 | NC | 73,439 | walk-up / 221 | $2,205 | 3.2% | 5.5% |
| 018-5105-3696 | 1015 N Eddy St | 2018 | 115 | NC | 68,509 | walk-up / 206 | $2,205 | 3.2% | 5.5% |
| 018-5087-3095 | 1018 South Bend Ave | 2024 | 108 | NC | 111,448 | walk-up / 337 | $2,068 | 2.8% | 5.1% |
| 018-5101-3561 | 1120 N Eddy St | 2018 | 82 | NC | 48,551 | walk-up / 145 | $2,068 | 2.8% | 5.1% |
| 018-3015-0581 | 535 S Main St | 2024 | 62 | DT | 55,802 | high-rise / 686 | $1,153 | -0.3% | 2.0% |
| 018-3014-051502 | 415 S Lafayette Blvd | 2018 | 58 | DT | 54,760 | high-rise / 673 | $1,029 | -0.6% | 1.8% |
| 018-3014-051501 | 416 S William St | 2018 | 45 | DT | 118,569 | high-rise / 1,458 | $1,029 | -0.6% | 1.8% |
| 018-1055-2359 | 618 W Marion St | 2025 | 10 | NC | 27,546 | walk-up / 82 | $1,477 | 1.3% | 3.7% |

Total 1,247 units, 124.7/year. Median model/actual units 3.0. Full table: `outputs/backtest_diagnostics.csv`.

**Comparison with permits:** South Bend city does not appear in the Census Building Permits Survey place
files for 2014-2025 (`www2.census.gov/econ/bps/Place/Midwest Region/mw20XXa.txt`; only Mishawaka, the
unincorporated county and towns are listed for St. Joseph County), so no BPS comparison was possible.
ACS 2020-2024 B25127 (renter-occupied, built 2020 or later, 20+ units) gives 74 +/- 48 units, a weak
check against the 690 units the cards show for 2020-2025 (lease-up lag and survey timing; the 2023-2025
projects are barely in the ACS window).

Not counted as projects: 12 condo parcels built 2016+ (one unit per parcel, so never 5+) and exempt projects.

## Spot checks

**Found:** none. No recent project is feasible at baseline, even at -15% hard cost. The three closest:
- **1145 N Eddy St (Eddy Street Commons area, NC, 2018, 128 units).** Model: walk-up, 221 units, rent $2,205
  (block-group index capped at 1.5x), TDC $298k/unit, tax $6,940/unit/yr, ROC 3.2%. Break-even rent $3,353.
- **1015 N Eddy St (NC, 2018, 115 units).** Same block group and numbers: ROC 3.2%.
- **1028 N Eddy St (NC, 2018, 129 units).** ROC 2.8%, rent $2,068.

**Missed (all are missed; three representative):**
- **1924 Victory March Way (U3, 2023, 372 units, 10.8-acre lot).** The model fits an 865-unit walk-up. Rent
  $1,558; TDC $298k/unit; tax $6,925/unit (2.3% of modeled cost); ROC 1.6%, 3.9% with no tax at all. The
  actual building is assessed at $147k/unit of improvement, half the modeled $298k.
- **416 S William St / 415 S Lafayette Blvd (DT, 2018, 45 + 58 units).** The model puts a 12-story concrete
  high-rise ($326/gsf, $430k/unit) of 1,458 and 673 units on these lots, where the actual buildings are
  mid-size. Block-group rent index is at the 0.7x floor ($1,029): the block group's existing-stock median
  is low, but these are new downtown units. ROC -0.6%.
- **230 Sycamore St (DT, 2020, 138 units).** High-rise at $430k/unit, rent $1,886, ROC 0.9%. Assessed
  improvement $184k/unit.

### Why the model misses South Bend's projects
1. **Costs too high for this market.** The national RLB base ($225/gsf wood frame, mostly large coastal
   metros) plus 35% soft cost gives $298k per 800 sq ft unit. Even with **zero property tax**, the best
   recent site reaches only 5.5% ROC. Break-even rent at today's taxes is about $3,350/month for wood frame
   and $4,830 for concrete, against $1,000-2,200 modeled rents. Actual assessed improvement values of the
   recent projects are $72k-$184k per unit.
2. **Property tax on cost, not on Indiana's income-based assessment.** The model taxes the new building at
   2.33% of hard + soft cost ($6,900-10,000/unit/yr). Indiana assesses 5+ unit apartments with income
   methods, and the recent projects carry roughly 25-60% of the modeled building value. Tax abatements or TIF support,
   if any of these projects had them, would also be invisible to the model (not checked).
3. **Prototype choice and rents.** The tallest fit is always taken (12-story concrete in DT), which is the
   most expensive per unit and 3x the units actually built; and new-build rents are scaled down by the
   block group's existing-stock median (downtown at the 0.7x floor), although new downtown units rent near
   the city new-build level.

## The reform result (0 units/year)
With the cap at 2% of gross AV, the split levies on a new apartment building are min(127.4 x land +
31.8 x building, 20) per $1,000; the building rate alone (31.8) exceeds 20, so the cap binds before and
after the reform and the tax doesn't change. The acquisition-price term is also zero because the same
2% cap is applied to the parcel as it stands, so the land release summary reports "raises the tax on 0".
This matches the warning in `data/defaults/inputs_research.md` section 5, but the land-side zero is partly
a model gap (vacant and commercial land is capped at 3% in Indiana, homesteads at 1%).

## Data problems and assumptions
- **Census API key:** the key in LVTShift's `.env` is a placeholder ("Invalid Key"), so
  `lvtbuild.rents.fetch_block_group_rents` cannot run. Block-group rents (ACS 2020-2024 B25064) and the
  city figures were read from the free Census Reporter API instead.
- Tax district: rates use district 026 South Bend-Portage (85% of parcels). Penn district (396 parcels) is
  in a different school corporation with a different referendum levy.
- The SEA 1-2025 deduction (6% for pay 2026) is applied as a 0.94 net-to-gross factor; it rises to 33.4% by
  pay 2031, which would lower the uncapped rate but not the 2% cap.
- Split-zoned parcels take the zone of their largest zoning record.
- Revenue-neutral reform rates (land 127.4, buildings 31.8 per $1,000) are computed before caps, so they
  are not revenue neutral after circuit-breaker credits.
- PRC parsing is regex on pypdf text; year built on cards without a building page falls back to the
  largest improvement (e.g. paving). Unit counts on the 11 recent project cards were not checked against outside sources.

---

# Round 2 (2026-11-23): re-run on the fixed shared code

**UNREVIEWED.** Round-1 outputs are kept in `data/outputs_round1/` and the round-1 notebook in
`data/model_round1_backup.ipynb` (both gitignored).

## Inputs changed (old -> new)

| Input | Round 1 | Round 2 |
|---|---|---|
| Hard-cost scaling | wage index 1.008 on the 45% labor share | HUD 2024 TDC cost index: walk-up 1.007, elevator 1.009 (wood frame $226.6/gsf) |
| Rent (city new-build) | $1,470 (ACS B25111, built 2020+, gross rent, incl. subsidized) | $1,381 = Zillow ZORI all homes, South Bend, Oct 2026 $1,255 x 1.10 |
| Threshold | 6.0% (default) | 6.9% = Northmarq Midwest cap rate 5.9% + 1 point (no slider set) |
| Opex / other income | 35% / 0 | 27% / 6% (shared code) |
| `assessed_to_cost` | 1.0 (implicit) | **0.43, measured**: median assessed improvement per unit of the 10 recent market-rate projects $129,187 / model cost per unit $298,416 (range 0.07-0.62; 0.45 without the 2025 project) |
| `abatement_share` | 0 | 0, **measured**: only 230 Sycamore St has an abatement deduction (36% of AV), and at that building the uncapped bill on net AV still exceeds the 2% gross-AV cap, so the abatement saves no tax |
| Tax classes | one 2% cap on every parcel | `tax_class` homestead 1% (Std Hmstd Deduct, 24,049 parcels) / rental 2% (12,007) / other 3% (7,835; commercial, industrial, vacant land); exempt 3,030 unclassed. `new_building_class: rental` |
| Class rates | one rate 43.23 | rental 43.23 (net rate x 0.94 SEA 1 deduction); other 45.985 (no deduction); homestead 22.6 = 45.985 x 0.491 measured net/gross AV after homestead deductions |
| Outside-cap levy | 3.25 | 3.25 (school referendum, unchanged) |
| Parcel columns | - | `tax_class`, `is_subsidized` (535 S Main St, Diamond View: IHCDA LIHTC, 60 income-restricted units), `project_id` (= parcel id; no recent project spans parcels), `property_category` now separates Hotel / Motel and Nursing Home |
| Block-group rents | Census Reporter API (workaround) | Census summary file read with shared `parse_summary_file` (identical values; 139 of 237 block groups) |
| Diagnostics cell | used removed `backtest.as_vacant` and wage scaling | rebuilt on `run._price` / `run.hard_cost`, best baseline option per site |

`max_units_per_lot` not added: round 1 found no per-lot unit caps in by-right zones (U2's 4-unit cap is
in a conditional zone).

## Results (old -> new)

| Measure | Round 1 | Round 2 |
|---|---|---|
| Recent market-rate projects / units | 11 / 1,247 | 10 / 1,185 (Diamond View left out as subsidized) |
| Share in by-right zone | 100% | 100% |
| Share fit | 100% | 100% |
| Share feasible, base / low cost | 0% / 0% | 0% / 0% |
| Median model / actual units | 3.0 | 1.9 |
| ROC baseline on recent sites p10 / p50 / p90 | -0.6% / 1.6% / 3.1% | 1.9% / 4.6% / 5.3% (max 5.3%; 6.4% at low cost) |
| Candidates' best baseline ROC | 3.2% (4.1% low cost) | 5.3% (6.4% low cost) |
| Baseline feasible units | 0 | 0 |
| Actual units / yr | 124.7 | 118.5 |
| Implied build-out years | undefined | undefined |
| Reform headline | 0 units/yr | 0 units/yr (range 0-0) |

The gap to the threshold roughly halved (median site 1.6% -> 4.6% vs 6.0% -> 6.9%), mainly from lower
taxes on the new building ($6,900 -> $3,000 per unit per year with `assessed_to_cost` 0.43), lower opex
and other income, and smaller low-rise/walk-up prototypes downtown instead of 12-story concrete. South
Bend has no parking minimums, so parking choices don't matter here.

**Reform still 0.** With class caps, every class is capped before and after the 4:1 split: the rental
cap (20 per $1,000) is below the reform building rate (28.2), and vacant/commercial land at 3% (30) is
below both today's 45.985 and the reform land rate. So the new building's tax and the parcel's tax are
unchanged, ROC before = after on all 1,618 candidates, and the land release channel finds 0 parcels
with a higher tax. Only ~6% of homesteads sit under their cap. This is a real Indiana result for a
split confined to capped levies, not an artefact of the old single cap.

## Three recent projects still missed, and why

- **1145 N Eddy St (NC, 2018, 128 units) and 1015 N Eddy St (115 units), the closest.** Model: walk-up,
  221 / 206 units, rent $2,072 (block-group index 1.5x cap), TDC $299k/unit, tax $3,000/unit, ROC 5.25%
  (6.4% at -15% cost, 6.25% with no tax at all). Break-even rent $2,616. Development cost is the gap:
  the actual buildings are assessed at $136k-172k per unit. These are mixed-use Eddy Street Commons
  buildings in a TIF district (TIF support not visible in the data).
- **1924 Victory March Way, "The 87" (U3, 2023, 372 units).** Purpose-built student housing (4-bed
  units, by-the-bed leases near Notre Dame). Model rent $1,464 per 800 sq ft unit vs listed $1,215-1,825
  per bed; ROC 3.4%. The model's per-unit rent cannot represent by-the-bed student housing.
- **416 S William St (DT, 2018, 45 units).** Block-group rent at the 0.7x floor ($967): the block
  group's existing-stock median is low, but these are new downtown units. ROC 1.9%. Same for 415 S
  Lafayette Blvd (58 units, ROC 1.9%).

## Top reasons projects are still missed
1. **Hard + soft cost**: $299k per 800 sq ft unit ($226.6/gsf x 1.35) vs $72k-184k assessed per unit;
   break-even rent ~$2,615 against a $1,381 city new-build rent. Even with no tax, no site passes at base cost.
2. **Rent level**: ZORI x 1.10 ($1,381) is below round 1's $1,470; the block-group index floors
   downtown at $967 and caps Eddy Street at $2,072.
3. **Unmodeled support**: TIF (most sites sit in TIF areas), one abatement, and student-housing rents.

## Shared-code issues found
- `lvtbuild/proforma.py`: `abatement_share` lowers the building value that also sets the cap base. In
  Indiana the circuit breaker is on gross AV and abatements reduce net AV, so under a binding cap an
  abatement saves nothing; the code would lower the capped bill. (No effect here: abatement_share = 0.)
- `lvtbuild/backtest.py`: the site run calls `run_city(sites, ...)`, which computes revenue-neutral
  reform rates from the recent sites only. Harmless for the baseline backtest, but the sites'
  `roc_policy` is meaningless.
- `lvtbuild/rents.fetch_block_group_rents` caches into repo-level `data/cache/`, which city agents may
  not write; worked around with `parse_summary_file` on a copy in `cities/southbend/data/`.
- `lvtbuild/report.py` summary prints only `cap_pct` ("Cap: 2.0% of value"), not the class caps.

# Round 3 (2026-11-23): Class A cap rate, walk-up cost base

**UNREVIEWED.** Round-2 outputs are kept in `data/outputs_round2/` and the round-2 notebook in
`data/model_round2_backup.ipynb`.

## Changes

| Item | Round 2 | Round 3 |
|---|---|---|
| `market.cap_rate` | 5.9%, Northmarq Q1 2026 Midwest all-class average | **6.0%**, proxy (see below) |
| Threshold (cap rate + 1 point) | 6.9% | 7.0% |
| Walk-up / low-rise hard cost (shared code) | wood frame $225 x 1.007 = $226.6/gsf | wood walk-up $190 x 1.007 = $191.3/gsf |
| Neighborhood rent floor (shared code) | 0.7x city rent | 0.9x ($1,243) |
| Block-group rents | `parse_summary_file` on a file the notebook downloaded | `fetch_block_group_rents('18141', 2024, cache_dir=DATA)`; same 139 block groups |

No `merge_projects` workaround existed here (`project_id` = parcel id; no recent project spans parcels).

**Cap rate.** No free survey gives a Class A / new-construction multifamily cap rate for South Bend, or for
Indianapolis, the nearest Indiana metro covered. Northmarq Q1 2026 (p.4) puts Indianapolis multifamily at
"generally between 6.0% and 6.5%" with no class split; 6.0%, the low end, is used as the Class A proxy, on
the view that new product trades at the bottom of the range and that a smaller market does not trade below
Indianapolis. Checked and not used: CBRE H1 2026 survey (market tables gated); Apartment Loan Store
Indianapolis Class A 4.70-4.75% (auto-dated lender table, no method; below Northmarq's Minneapolis Class A
range, so not credible for Indiana); asking caps on new South Bend listings 6.6-8.1% (asking, not closed).
The proxy is a judgment call and needs review. At 4.75% the threshold would be 5.75% and half the recent
sites would pass at base cost.

## Results (round 2 -> round 3)

| Measure | Round 2 | Round 3 |
|---|---|---|
| Recent market-rate projects / units | 10 / 1,185 | 10 / 1,185 |
| Share feasible, base / low cost | 0% / 0% | 0% / 50% |
| Median model / actual units | 1.9 | 1.9 |
| ROC baseline on recent sites p10 / p50 / p90 | 1.9% / 4.6% / 5.3% | 3.5% / 5.6% / 6.4% (max 6.4%) |
| Candidates' ROC baseline p50 / max | - / 5.3% | 3.5% / 6.4% (7.7% at low cost) |
| Baseline feasible units | 0 | 0 |
| Actual units / yr | 118.5 | 118.5 |
| Implied build-out years | undefined | undefined |
| Reform headline | 0 units/yr (0-0) | 0 units/yr (0-0) |

The walk-up cost base cut TDC from ~$299k to ~$253k per unit and the tax from ~$3,000 to ~$2,530 per unit;
the rent floor lifts downtown sites from $967 to $1,243. Break-even rent fell from ~$2,615 to ~$2,238. The
closest sites (1145 / 1015 N Eddy St, NC) now reach 6.41% at base cost and pass the 7.0% threshold at -15%
cost, as do the NC low-rise sites at 5.9-6.0%. Still no recent site passes at base cost.

**Reform still 0**, for the round-2 reason: every class is capped before and after the 4:1 split, so the
reform changes neither the new building's tax nor any parcel's tax (ROC before = after on all 1,618
candidates; land release raises the tax on 0 parcels).

## Issues
- `assessed_to_cost` (0.43, unchanged as instructed) was measured against the round-2 model cost per unit
  ($298k at $225/gsf). With the walk-up base the model's cost is ~$253k, so the same measurement gives
  129,187 / 252,700 = ~0.51. Should be re-measured; it would raise the tax per unit ~$450/yr.
- Round-2 shared-code issues: the summary now shows the class caps and `fetch_block_group_rents` takes a
  cache folder (both fixed). The `abatement_share` vs gross-AV cap issue remains (no effect here).

# Final run (b28b418) (2026-11-24)

**UNREVIEWED.** Frozen model, no shared-code changes. Round-3 outputs kept in `data/outputs_round3/`.
No input was chosen by looking at backtest results.

## Inputs (and what changed since round 3)

| Input | Value | Change |
|---|---|---|
| `market.cap_rate` | 6.0% (threshold 7.0%) | Same value; source now states SKILL.md rule 1: Northmarq, state fallback (no South Bend report), Q1 2026 Midwest Indianapolis "6.0%-6.5%", no Class A figure, low end. Checked 2026-11-24 that no Q2/Q3 2026 Midwest edition is published. |
| `taxes.assessed_to_cost` | **removed**; measured by the shared code = **0.432** from **10** recent market-rate buildings | Was a hard-coded 0.43. Shared code divides the median assessed improvement per unit ($129,187) by the 5-story wood-frame reference cost ($225 x 1.009 elevator index x 800/0.82 x 1.35 = ~$299k). |
| Rent | $1,381 = ZORI all homes Oct 2026 $1,255.17 x 1.10 | Unchanged; re-checked Oct 2026 is the latest month in Zillow's city file (2026-11-24). |
| Cost indexes | HUD 2024 walk-up 1.007, elevator 1.009 | Unchanged |
| Taxes | rental (new building) 43.23 per $1,000 under a 2% cap + 3.25 outside the cap; homestead 22.6 / 1%; other 45.985 / 3% | Unchanged |
| Abatement | 0 (measured; not routine, and saves nothing under the gross-AV cap) | Unchanged |
| Parcels | `project_id` (= parcel id), `is_subsidized` (Diamond View, LIHTC), `property_category` (hotels, nursing homes separate), `tax_class` | Unchanged. No master/aggregate parcels in Parcel_Civic (multipart polygons are dissolved by PARCELID). |
| Notebook | shared `fetch_block_group_rents(..., cache_dir=DATA)`, `run_city`, `write_outputs`, `backtest` | Diagnostics cell updated to the current `_price` signature and to use the citywide tax system and measured ratio; no monkey-patches. |

## Results

| Measure | Value |
|---|---|
| Recent projects tested | 10 market-rate (1,185 units); left out: 1 subsidized (Diamond View, 62 units), 0 not housing, 0 exempt |
| Share in by-right zone / fit | 100% / 100% |
| Share feasible, base / low cost | 0% / 50% |
| Median model / actual units | 1.94 |
| ROC baseline on recent sites p10 / p50 / p90 | 3.4% / 5.6% / 6.4% (max 6.4%) |
| Threshold | 7.0% |
| Candidates / their ROC baseline p50 / max | 1,618 / 3.5% / 6.4% (7.7% at low cost) |
| Baseline feasible units | 0 |
| Actual units / yr | 118.5 |
| Implied build-out years | undefined (no baseline feasible stock) |
| Reform headline | **0 units/yr** (range 0-0) |
| Evidence cap | 239 units/yr, does not bind |
| Land release | 1,170 vacant or underused parcels in housing zones (721 vacant); the reform raises the tax on 0 of them |

Practically identical to round 3 (measured 0.432 vs the old 0.43 moves ROCs by < 0.01 points).
The reform result is still 0 because every Indiana class is at its circuit-breaker cap both before and
after the 4:1 split, so neither the new building's tax nor any parcel's tax changes.

## Three recent projects missed, and why
- **1924 Victory March Way (U3, 2023, 372 units), ROC 4.2%.** Purpose-built student housing near Notre Dame
  leased by the bed; the model prices an 800 sq ft unit at $1,464 and fits 865 walk-up units.
- **416 S William St / 415 S Lafayette Blvd (DT, 2018, 45 + 58 units), ROC 3.4%.** Block-group rent at the
  0.9x floor ($1,243): the downtown block group's existing-stock rent is low, but these are new units.
- **230 Sycamore St (DT, 2020, 138 units), ROC 5.3% (6.4% at low cost).** Rent $1,772; cost $254k/unit
  vs $184k assessed per unit; in a TIF area with a partial abatement, neither of which the model sees.

## Three found (at -15% hard cost; none at base cost)
- **1145 N Eddy St and 1015 N Eddy St (NC, 2018, 128 / 115 units):** walk-up, 221 / 206 units, rent $2,072
  (1.5x cap), ROC 6.40% base, 7.71% low cost.
- **1028 N Eddy St (NC, 2018, 129 units):** walk-up, 181 units, rent $1,943, ROC 5.95% base, 7.17% low cost.
  (1120 N Eddy St and 1018 South Bend Ave also pass at low cost.)

## Top reasons projects are missed
1. Development cost: ~$253k per unit (walk-up, $191/gsf x 1.35) vs $72k-184k assessed per unit; break-even
   rent ~$2,240 against a $1,381 city new-build rent.
2. Rents: ZORI x 1.10 plus a block-group index that floors new downtown units at $1,243 and cannot
   represent by-the-bed student housing.
3. Unmodeled support: TIF in the Eddy Street and downtown sites, one abatement.

## Shared-code issues
- `run.measure_assessed_to_cost` measures against a 5-story wood-frame reference ($225/gsf), but nearly
  every candidate and recent site is priced as a walk-up/low-rise ($190/gsf). The model's assessed value
  for a new walk-up is then 0.432 x $253k = ~$109k/unit, below the $129k actually measured, so the
  new-building tax is understated ~15% (~$450/unit/yr; ~0.2 ROC points). Measured against the walk-up
  cost the ratio would be ~0.51. Effect here: ROCs are slightly optimistic; no change to the 0 results.
- `proforma` `abatement_share` lowers the capped bill, although Indiana's cap is on gross AV (no effect: 0).
- The 2025 project (618 W Marion St) is likely only partly assessed ($20.6k/unit) and is included in the
  measurement; with 10 buildings the median is barely affected.

# Post-freeze re-run (2026-11-24)

**UNREVIEWED.** Shared code changed after b28b418 (uncommitted on `feat/build-pipeline`); no input in
`config.yaml` changed (no `max_project_units`: the measured largest project, 372 units at 1924 Victory
March Way, is the unit count read from its property record card and used in every earlier round; not re-checked, no sign of a data error). Notebook: only the API changes
(cell 15 prints `result.calibration` instead of calling `measure_assessed_to_cost(parcels, ...)`; the
diagnostics cell passes `calibration=result.calibration` and imports `recent_projects` from
`lvtbuild.history`). Re-executed headless. Final-run outputs kept in `data/outputs_final_b28b418/`.

## Results (final run -> post-freeze)

| Measure | Before | After |
|---|---|---|
| Share feasible, base / low cost | 0% / 50% | 0% / **0%** |
| Median model / actual units | 1.94 | 1.76 |
| Recent-site ROC p10 / p50 / max | 3.4% / 5.6% / 6.4% | 3.4% / 5.1% / 5.1% |
| Candidates / ROC baseline max | 1,618 / 6.4% | 1,613 / 5.1% |
| Feasible today (net units), base | 0 | 0 |
| Newly feasible (net units), low / base / high | 0 / 0 / 0 | 0 / 0 / 0 |
| Increase % | n/a | n/a (nothing feasible today) |
| Built per year (market-rate) | 118.5 | 118.5 |
| Largest recent project (size cap) | none | 372 units (measured) |
| assessed_to_cost | 0.432 (10 buildings) | 0.453 (9 buildings; 2025 618 W Marion St skipped) |
| Headline (range) | 0 (0-0) | 0 (0-0) |
| Method | 10-year spread | 10-year spread (fallback: nothing pencils today) |
| Evidence cap | 239, does not bind | 239, does not bind |
| Left out of recent projects | 0 not housing, 0 exempt, 1 subsidized | 4 not housing, 3 exempt, 1 subsidized (now counted incl. projects with no unit count) |

Screen changes: 1 parcel now `subsidized` (Diamond View), 18 `not_housing` (hotels, nursing homes);
candidates 1,618 -> 1,613.

## What moved
- **Rent ceiling 1.5x -> 1.25x** is the whole change in recall: the Eddy Street / Notre Dame block groups
  were priced at $1,943-2,072 and now cap at $1,726 (1.25 x $1,381). Their base ROC falls from
  5.9-6.4% to 5.1%, and at -15% hard cost they no longer reach 7.0% (the five low-cost passes are gone).
  230 Sycamore St also drops from $1,772 to $1,726.
- **Size cap 372**: 1924 Victory March Way now gets a 372-unit low-rise instead of 865 walk-up units.
- **assessed_to_cost 0.432 -> 0.453**: dropping the partly assessed 2025 building raises the median;
  new-building tax up ~5% (~$5k more assessed value per unit). Still measured against the 5-story
  wood-frame reference while candidates are walk-ups/low-rises (see the final-run note; ~0.51 on a
  walk-up basis).

The reform result is unchanged and for the same reason: every Indiana class sits at its circuit-breaker
cap before and after the 4:1 split.

## Calibration block check
- `left_out` reports 4 not-housing and 3 exempt recent projects where the final run reported 0/0: these
  are parcels built 2016-2025 whose unit count is unknown (hotels, nursing homes, exempt buildings), now
  counted by design. Not checked one by one.
- `max_project_units` 372 is a by-the-bed student complex; as a size cap for ordinary apartments it is
  generous, but it binds on only one recent site and nothing pencils anyway.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| southbend | 0%/0% → 0%/0% | 0 → 0 | 0 → 0 | – → – | $1,381 → $1,308 | 0 → 0 (0–0)  | fallback → fallback |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| southbend | 0%/0% → 50%/60% | 0 → 546 | 0 → 0 | – → +0% | $1,308 → $1,709 | 0 → 0 (0–0)  | fallback → prop |

Rent level: 1.31 x the Zillow-based new-build rent ($1,381 -> $1,805), so that 50% of 10 recent market-rate projects, re-run as vacant lots, pencil today. The factor is far from 1: rents, costs or the cap rate ma
