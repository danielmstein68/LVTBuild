# Charlottesville, VA: baseline backtest notes

**UNREVIEWED.** Agent run on 2026-11-23. Config sources and zoning rules are unreviewed (see
`config.yaml`, `zoning/notes.md`). Numbers come from `model.ipynb` / `outputs/`.

## Why Charlottesville (data check before the run)

Pittsburgh was dropped because apartments (commercial class) had no year built. Charlottesville's
free city GIS was checked first, on real records:

- **Year built on apartments:** the commercial building-detail table (OpenData_2 layer 34) has
  `YearBuilt` on apartment records: 1000 W Main St 2016, 853 W Main St 2018, 1333 and 1339 Carlton
  Ave 2021, 1725 Jefferson Park Ave 2020, 901-05 River Rd 2021. Gap: a few recent buildings have no
  assessor building record yet (1337 Carlton Ave, 54 units, CO 2016) or keep an older building's
  year; the city's building-permit table (C105 "five or more family" permits with CO dates, through
  May 2023) fills these.
- **Units:** the assessor has no unit count, only bands on apartment use codes (1-10, 11-20, over 20).
  City address points (OpenData_1 layer 76) list each unit address with its parcel number; counts
  match the bands (medians 5 / 16 / 32) and the permits (1337 Carlton Ave 54 = permit "54 unit";
  1339 Carlton Ave 48 = permit "48 unit"; 1333 Carlton Ave 44 = permit "44 units"; 1000 W Main St
  162 = the 162-unit approval reported for that project).
- Charlottesville passed, so Greeley and Bellingham were not checked.

## Sanity checks

### Parcels
- 15,816 active parcels (15,317 taxable, 499 exempt) vs. ~15,137 taxable in LVTShift's 2025 notes;
  all have a 2026 assessment (100% of market value, no conversion).
- Coverage: zone 100% (attribute on the parcel record), block group 99.9%, year built 92.2%,
  units 86.1%, lot area 88.7% (missing is almost all condo units, which share a polygon and have
  acreage 0; condos are excluded from the model anyway).
- Units source: address points 13,570 parcels, use-code implied 28, apartment band floor 12 (unit
  addresses fewer than the band's minimum, e.g. 1725 Jefferson Park Ave has one address and band
  11-20, so 11 is used), none 2,206 (mostly vacant land, commercial, condo common areas).

### Recent projects vs. permits
- Backtest found **19 projects, 1,299 units** of 5+ units built 2016-2025 (all 2016-2023), i.e.
  129.9 units/year.
- Census BPS, Charlottesville place, 5+ unit units permitted: 2014-2023 = 892; 2016-2025 = 1,496
  (834 of them in 2025, not built yet). Built 2016-2023 (1,299) exceeds permits 2014-2021 (799).
  Likely reasons: 100 Dalton Ln (225 units) is a multi-phase complex whose whole unit count is
  dated 2017 by the newest CO; 853 W Main St counts 220 unit addresses (student housing; some may
  be non-dwelling addresses); the year-built fallback dates a whole parcel by its newest building
  (418-422 17th St NW: 23 units, one new building in 2018).
- Known recent projects **not** in the list: 1201 Druid Ave (21 units, permit 2022, no CO in the
  data, assessor year 1930); Friendship Court phase 1, 460 Garrett St (106 unit addresses, no year
  built and no CO in the permit table); condo buildings (550 E Water St, 1130 E High St; excluded
  by design); 1500 Carlton Ave (65 unit addresses, improvement value 0, under construction);
  100 Stadium Rd (year built 2026, outside the window).

### Results
- Recall: in by-right zone 100%, fit 100%, **feasible at baseline 0%**, feasible at low cost 15.8%
  (3 of 19). Median model/actual units 2.9.
- Calibration: 3,422 candidates, **0 baseline-feasible parcels / units** (highest baseline ROC on
  any candidate 5.94% vs. the 6% threshold), so the annual conversion and implied build-out are
  undefined. Actual 129.9 units/year.
- Reform (4:1 split, land 21.12 / buildings 5.28 per $1,000): 1,776 newly feasible units at base
  cost (1,451 low cost, 0 high cost), capped at the evidence ceiling of **108 units/year**. The
  newly feasible parcels are in RX-5 (22 parcels, 1,405 units; mostly fraternity houses and small
  lots near UVA where block-group rents hit the 1.5x clip) and one vacant RX-3 parcel (371 units).

### Spot checks: missed (all 19 are missed at base cost; three lowest-ROC shown)
| Site | Zone | Lot sq ft | Model | Actual | ROC | Why |
|---|---|---|---|---|---|---|
| 404 Carl Smith St (2021) | R-B | 12,763 | walk-up, 6 | 22 | 1.4% | R-B now caps 6 units/lot (built under the old code); block-group rent $1,315 |
| 1337 Carlton Ave (2016) | CX-3 | 54,886 | walk-up, 135 | 54 | 2.3% | Carlton Views I, affordable (LIHTC-type) project; rent $1,315; built with subsidy |
| 1000 W Main St (2016) | CX-8 | 55,321 | podium, 396 | 162 | 3.6% | student housing leased by the bed; ACS per-unit rent ($2,094) understates; podium costs |

### Spot checks: found (feasible at low cost)
| Site | Zone | Lot sq ft | Model | Actual | ROC | Why |
|---|---|---|---|---|---|---|
| 418-422 17th St NW (2018) | RX-5 | 23,958 | mid-rise, 118 | 23 | 5.87% | near UVA, rent at 1.5x clip ($2,678); low land value |
| 100 Dalton Ln (2017) | RX-5 | 476,546 | mid-rise, 2,424 | 225 | 5.95% | 11-acre garden complex; RX-5 has no coverage cap so the model fills the site |
| 1532-36 Virginia Ave (2022) | RX-5 | 33,106 | mid-rise, 165 | 22 | 5.95% | near UVA, rent at the clip; 22 units actually built (old zoning) |

## Data problems and assumptions
- Units come from address points, not the assessor; they are counts of unit addresses.
- Year built: newest residential-type building record, else the CO year of a 5+ unit permit when
  later or missing. Whole-parcel unit counts are dated by the newest building.
- Projects 2016-2023 were built under the pre-2024 zoning ordinance but are scored against today's
  Development Code; many were smaller than today's code allows (model/actual 2.9).
- Many recent projects are subsidized (Carlton Views I-III, 1050 1st St S is exempt public housing
  included because the backtest clears the exempt flag); a market pro forma will not find them.
- Land values on built sites are post-development assessments.
- Census API key in LVTShift's `.env` is rejected (APIKeyError); block-group rents (B25064) come
  from the ACS table-based summary file instead (38 block groups, 33 with a rent).
- Cap rate is a Richmond proxy (5.25%); Charlottesville may trade higher.
- Not modeled: the 10%-at-60%-AMI inclusionary requirement for 10+ unit projects (Sec. 4.2.2),
  which would lower feasibility further; the $0.50/$100 energy-efficient building rate.
- Zoning code litigation status (voided 2025-06-30, reversed 2025-08-22, later settlement/trial
  reports) not confirmed.

## Final run (b28b418)

**UNREVIEWED.** Agent run on 2026-11-24 on the frozen model (commit b28b418). No input was chosen by
looking at backtest results.

### Inputs (and what changed since round 1)
| Input | Final run | Round 1 |
|---|---|---|
| Tax rate | 9.9 per $1,000 (2026 levy, whole bill, 100% assessment; no caps or classes in Virginia) | same |
| Reform | 4:1 split, land 21.12 / buildings 5.28 | same |
| Cap rate | **5.0%**, SKILL.md rule 1: Northmarq Q1 2026 Richmond (nearest Virginia report), Class A 5.0-5.5%, low end; threshold 6.0% (cap + 1 pt) | 5.25% (Q4 2025 midpoint); threshold 6% |
| Rent | **$2,252** = ZORI all homes Oct 2026 $2,047 x 1.10 | $1,785 (ACS B25111 built 2010-19) |
| Costs | **HUD cost index** walk-up 1.008, elevator 0.986 | BLS wage index 0.90 |
| assessed_to_cost | **measured 0.96** (15 buildings, median $281,600 assessed building value per unit) | not set (1.0) |
| abatement_share | 0 (no routine abatement of new apartments in Virginia) | not set (0) |
| is_subsidized | **new**: HUD LIHTC layer (point in parcel, else nearest within 30 m) + Carlton Views II/III | none |
| property_category | hotels, motels, group care homes renamed so the shared NOT_HOUSING filter catches them | LVTShift categories |
| project_id | not set: units come from each parcel's own unit addresses, no repeated totals | none |
| Notebook | round-1 per-lot cap wrapper removed (shared fit now reads `max_units_per_lot`); custom ACS fallback replaced by `fetch_block_group_rents(..., cache_dir=data/acs)` | patched |

The measured assessed-to-cost (0.96) is above the 0.3-0.7 range in SKILL.md. The sample mixes student
housing leased by the bed (853 W Main St, 1000 W Main St), mixed-use buildings whose commercial space
sits in the improvement value (598-608 W Main St) and one outlier at $873k per unit (1725 Jefferson
Park Ave, 11 units from the band floor; its unit count is probably low). Not overridden.
`max_footprint_sqft` (R-B 3,500 / R-C 4,000 sq ft) is no longer applied: shared code does not read it;
with the unit caps it binds only on R-C two-story options.

### Results
- Recall: 15 market-rate projects (1,091 units) tested; left out 1 exempt (1050 1st St S, public
  housing) and 3 subsidized (Carlton Views I-III). In by-right zone 100%, fit 100%, **feasible at
  baseline 60%** (9 of 15), at low cost 87%. Median model/actual units 2.37. ROC on recent sites
  p10 5.26% / p50 7.56% / p90 9.35% vs threshold 6.0%.
- Calibration: 3,419 candidates; **1,390 baseline-feasible parcels, 67,381 units**; actual 109.1
  units/yr; implied build-out 618 years. The model now finds far more feasible capacity than gets
  built; the feasible stock is about 3x the city's 21,610 housing units.
- Reform: newly feasible 21,235 units at base cost (3,701 low cost, 5,916 high cost), all capped at
  the evidence ceiling: **108 units/year (range 108-108); the cap binds in every case.**
  Newly feasible units spread across NX-10 (4,899), NX-8 (3,639), CX-5, CX-3, NX-5, RX-3; the largest
  sites are large commercial, hotel/motel and vacant parcels at the rent floor ($2,027), with baseline
  ROC 5.7-6.0% tipped just over 6%.
  400-426 Garrett St (Friendship Court, LIHTC, being redeveloped) is newly feasible at 710 units; the
  screen does not exclude subsidized parcels.
- Land release: 1,029 vacant or underused parcels in housing zones (390 vacant); the reform raises the
  tax on all 1,029, by a median 1.05% of land value per year.

### Missed (lowest baseline ROC)
| Site | Zone | Model | Actual | Rent | ROC | Why |
|---|---|---|---|---|---|---|
| 404 Carl Smith St (2021) | R-B | low-rise, 6 | 22 | $2,027 | 3.9% | R-B caps 6 units/lot today; built under the old code; rent at the 0.9x floor |
| 114 Elliott Ave (2016) | R-C | low-rise, 8 | 10 | $2,027 | 5.1% | R-C caps 8 units/lot; small project, land and demolition per unit high |
| 523-529 Ridge St (2019) | CX-3 | walk-up, 39 | 28 | $2,027 | 5.5% | rent at the floor in a low-rent block group; 1212 Cedars Ct, 1725 JPA and 598-608 W Main St miss by under 0.3 pts |

### Found (highest baseline ROC)
| Site | Zone | Model | Actual | Rent | ROC | Why |
|---|---|---|---|---|---|---|
| 1532-36 Virginia Ave (2022) | RX-5 | mid-rise, 165 | 22 | $3,378 | 9.4% | near UVA, rent at the 1.5x clip; model is 7x the actual size |
| 100 Dalton Ln (2017) | RX-5 | mid-rise, 2,424 | 225 | $3,378 | 9.4% | 11-acre site, RX-5 has no coverage cap; model fills it |
| 418-422 17th St NW (2018) | RX-5 | mid-rise, 118 | 23 | $3,378 | 9.3% | near UVA, rent at the clip |

### Reading the change
The swing from 0% to 60% recall and from 0 to 67,381 baseline-feasible units comes mainly from the
rent (+26%, ZORI x 1.10 instead of ACS); the threshold is unchanged at 6%. The HUD cost index (1.008 /
0.986 on all hard costs, vs the 0.90 wage index on the labor share) raises costs and partly offsets it. The model is now on the optimistic side: misses are
the small capped R-B/R-C projects and low-rent block groups; found sites are UVA-area parcels at the
rent clip, sized far above what was built.

## Post-freeze re-run

**UNREVIEWED.** Agent run on 2026-11-24 on the uncommitted post-freeze shared code (proportional
headline, net units, project size cap, subsidized/non-housing screen, assessed-to-cost on merged
projects, 1.25x rent ceiling). **No config input changed.** Notebook change: `make_notebook.py`
section 6 now prints `result.calibration` instead of calling `measure_assessed_to_cost` (its
signature changed); notebook regenerated and re-executed headless.

### Before -> after
| Measure | Final run (b28b418) | Post-freeze |
|---|---|---|
| Recall: feasible at base / low cost | 60% / 87% | 60% / 87% (same 15 projects, 1,091 units) |
| Median model/actual units | 2.37 | **1.39** (size cap 225 + 1.25x rent clip) |
| Recent-site ROC p10 / p50 / p90 | 5.26 / 7.56 / 9.35% | 5.26 / 7.42 / 7.95% |
| Candidates | 3,419 | 3,401 (12 subsidized, 37 not housing now screened out) |
| Feasible today | 67,381 units (gross), 1,390 parcels | **42,620 net units**, 1,315 parcels |
| Newly feasible, base (low / high cost) | 21,235 (3,701 / 5,916) gross | **16,271 (3,156 / 3,632) net** |
| Increase over today, base (low / high) | n/a | +38% (+4% / +14%) |
| Market-rate units built per year | 109.1 | 109.1 |
| Largest recent project (size cap) | none | **225 units, measured** (100 Dalton Ln, 2017; 220 at 310170000 is next) |
| assessed_to_cost | 0.96 measured (15) | 0.96 measured (15), unchanged |
| Headline (range) | 108 units/yr (108-108) | **42 units/yr (4-42)** |
| Method | 10-year spread of stock, capped | proportional (built/yr x increase) |
| Evidence ceiling (108/yr) binds? | yes, every case | **no** |
| Implied build-out of today's stock | 618 years | 391 years |

### Reading the change
- The headline drops from the cap (108) to 42 because it now scales the city's real pace (109/yr) by
  the 38% rise in feasible units instead of spreading a huge stock over 10 years.
- The 225-unit size cap binds hard: every one of the 15 largest newly feasible parcels is a 225-unit
  model project (large commercial and vacant sites in NX-10, CX-3, NX-3, RX-3, NX-8 at the rent floor
  $2,027, baseline ROC 5.7-6.0% tipped just over 6%). The measured 225 is a real project (100 Dalton
  Ln, also the largest actual site in the recall test), so `max_project_units` is not set.
- Friendship Court (400-426 Garrett St, LIHTC) and the hotel/motel sites are no longer newly feasible:
  the screen drops subsidized and non-housing parcels.
- Range is wide and not ordered by cost (low 4.5, base 41.7, high 15.1/yr): at -15% costs 77,231 units
  already pencil, so the reform adds only 4%. The base case sits on a knife edge around the 6% threshold.
- Calibration `left_out` reads 4 not housing / 5 exempt / 3 subsidized, more than the backtest's own
  list (1 exempt, 3 subsidized): it also counts recent exempt or non-housing parcels with no unit
  count, by design in `history.city_history`. Not a bug, but the two counts differ (not itemized).
- assessed_to_cost 0.96 is still above the SKILL.md 0.3-0.7 range (reasons in the final-run section:
  per-bed student housing, mixed-use, one $873k/unit outlier); no project was finished in 2025, so the
  new last-year skip changed nothing.

## ZIP-rent re-run (2026-11-24)

Neighborhood rent now scales the city new-build rent by Zillow ZIP ZORI (Oct 2026) / the city's home-weighted average ZORI, clipped 0.75-1.5x, replacing ACS block-group medians. No config changes. Before -> after:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| charlottesville | 60%/87% → 60%/93% | 42,620 → 39,318 | 16,271 → 8,532 | +38% → +22% | $2,252 → $2,111 | 42 → 24 (10–64)  | prop → prop |

## Rent-level calibration re-run (2026-11-24)

The Zillow-based city rent is now scaled so that 50% of recent market-rate projects that fit the zoning rules, re-run as vacant lots at base cost, pencil today. No config changes. ZIP-rent run -> calibrated:

| City | Sites feasible base/low | Feasible today | Newly feasible | Increase | Median rent | Headline (range) | Method |
|---|---|---|---|---|---|---|---|
| charlottesville | 60%/93% → 53%/67% | 39,318 → 17,154 | 8,532 → 8,145 | +22% → +47% | $2,111 → $1,906 | 24 → 52 (16–108)  | prop → prop |

Rent level: 0.90 x the Zillow-based new-build rent ($2,252 -> $2,034), so that 50% of 15 recent market-rate projects, re-run as vacant lots, pencil today
