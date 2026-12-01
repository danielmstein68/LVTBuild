---
name: build-city
description: Runs the full LVTBuild pipeline for a city, from its parcels to extra housing units per year under a land value tax shift. Use when the user says "/lvt-build [city]", "model construction for [city]", "how many units would LVT build in [city]", or asks to run LVTBuild for a city. Reuses the city's LVTShift model for data loading and the reform, and the setup-zoning skill for zoning.
---

# Skill: Build a City

Produces `cities/<city>/` with `config.yaml`, `model.ipynb` and `outputs/` (results.csv, summary.md, charts). Do every step in order. LVTShift is read only: never edit anything in the LVTShift checkout.

---

## Before writing any code: ask these

```
1. Which reform? Default: the split-rate ratio in the city's LVTShift model.
2. Current tax rate on a new market-rate apartment building, per $1,000:
   - the levies the reform would split
   - any levies outside a cap (e.g. Indiana school referendum levies)
   - any cap on the bill as a % of value (e.g. Indiana 2% for rentals)
   (Propose what you found, with sources; the user confirms.)
3. Sliders: theta (capitalization share, default 0.5) and responsiveness
   (scales the conversion slope, default 1). Keep the defaults unless told otherwise.
```

**Check the tax rate; never copy it from LVTShift blindly.** LVTShift notebooks often model one levy or fund. South Bend's uses 3.3 per $1,000, which is one school fund, about 7% of the full bill (see `data/defaults/inputs_research.md`). The pro forma needs the full effective rate on a new apartment building, including caps.

---

## Pipeline

### 1. Zoning
`lvtbuild.zoning.zoning_status(city)`. If it isn't complete, run the `setup-zoning` skill first (`/lvt-zoning`). The user must have approved the rules table.

### 2. Parcel data
- Read the LVTShift notebook (`lvtbuild.lvtshift.lvtshift_city_notebook(city)`). Copy its data-loading cells: the ArcGIS endpoints, filters, joins and property categories. Do not copy its tax modeling.
- Keep the geometry where possible (`get_feature_data_with_geometry`), so lot area and the zoning join work.
- Map the city's columns onto the standard table (`lvtbuild.parcels`): `parcel_id`, `land_value`, `improvement_value`, plus whatever exists of `lot_area_sqft`, `land_use`, `property_category`, `year_built`, `existing_units`, `is_exempt`, `is_condo`, `zone_code`, `block_group`.
- If the assessor publishes no unit counts for apartment buildings, estimate them from gross floor area with `lvtbuild.parcels.units_from_floor_area` (the model's own area per unit) and set `units_estimated` True on those parcels; the summary then reports the estimated share. Say so in the notes, and compare the pace with Census permits for 5+ unit buildings (estimates overcount buildings rented by the bed).
- Check what `year_built` means: some assessors date a building from when they start valuing partly built work, 1–2 years before completion. Note it; don't shift years by hand.
- Cache to `cities/<city>/data/` (gitignored).

### 3. Zoning join
`join_zoning(parcels, zoning_layer, zone_field)`: the attribute zone where the parcel data has one, otherwise a spatial join. Then `match_report`. Stop and tell the user if under 80% of residential and commercial parcels get a zone with rules.

### 3b. Block groups and rents
- Give each parcel its 12-digit block-group GEOID (`block_group`) with LVTShift's `lvt.census_utils.match_to_census_blockgroups`.
- Fetch rents with `zip_rents = lvtbuild.rents.fetch_zip_rents()` (Zillow ZORI by ZIP plus the Census tract-to-ZIP file; no key, cached in `data/cache/`). Pass them to `run_city(..., zip_rents=zip_rents)` and `backtest(..., zip_rents=zip_rents)`. If the parcel data has a situs ZIP, map it to `zip_code`; otherwise each parcel gets the ZIP covering most of its tract (from `block_group`).
- Each parcel's rent is the city new-build rent scaled by its ZIP's ZORI relative to the city's home-weighted average ZORI, clipped to 0.75–1.5×. Parcels with no ZIP estimate get the city rent. Only if Zillow has no ZIP rents for the city, fall back to ACS block-group rents (`fetch_block_group_rents`, `bg_rents=`) and say so in the notes.

### 4. Config
Write `cities/<city>/config.yaml` (schema in `lvtbuild/config.py`). **Every value needs a source.**
- `taxes.current_millage`: the full rate per $1,000 of **market** value on a new market-rate apartment building (question 2). Check it against what recent non-subsidized apartments actually pay (median bill ÷ market value).
- `taxes.class_millage` / `taxes.class_cap_pct` / `taxes.new_building_class`: only where the state taxes property classes differently or caps bills by class (Colorado, Indiana, Minnesota class rates). Give parcels a `tax_class` column that matches.
- `taxes.assessed_to_cost`: **measure it**: for recent market-rate apartment buildings, median assessed building value per unit ÷ the model's development cost per unit (unit size 800 / 0.82 × base cost × cost index × 1.35). Typical results are 0.3–0.7.
- `taxes.abatement_share`: the average share of a new building's tax that is abated, if the city routinely abates new apartments (Cincinnati CRA, Spokane MFTE). Measure it from recent buildings' bills where possible; otherwise 0.
- `taxes.reform_ratio`: from LVTShift.
- `market.rent_per_unit_month`: **city Zillow ZORI (all homes, latest month) × 1.10**, the new-construction premium (Census SOMA ÷ US ZORI, Q4 2025; see `data/defaults/fix_round_research.md`). Use × 1.20 if only ZORI multifamily is available. Block-group rents scale it by neighborhood.
- `market.cost_index` / `market.cost_index_elevator`: HUD public-housing cost limits, walk-up and elevator indexes (`data/defaults/hud_cost_index.csv`; for other cities, the nearest HUD locality in the same state from HUD's 2024 TDC limits file, locality 2-BR HCC ÷ the 388-locality median). These replace the wage index.
- `market.wage_index`: BLS OEWS mean wage for SOC 47-0000 in the metro ÷ national (fallback when no cost index).
- `market.cap_rate`: the **Class A / new-construction multifamily** cap rate for the metro (fraction). The feasibility threshold is this plus 1 point, so this one input moves results a lot. Use the same rule in every city:
  1. Northmarq's latest free multifamily market report for the metro (or, if none, the state): its Class A figure if stated, otherwise the **low end** of its stated cap-rate range.
  2. If Northmarq has nothing, another named brokerage or appraisal survey with a stated method (Marcus & Millichap, CBRE public summaries, Integra Realty), same Class A / low-end rule.
  3. Never lender rate tables or listing asking cap rates, which have no stated method.
  The source string says which rule was used.
- `market.union_factor`: 1.0 unless prevailing wage applies to market-rate housing.
- `housing_units`: ACS total housing units in the city.

Drop "master" or condo-declaration parcels that only aggregate other parcels (e.g. Denver schedule numbers ending 998/999) before anything else, or land and units get counted twice.

Parcel columns that improve the backtest: `project_id` (one id per building when a building spans parcels or the assessor repeats its unit count), `is_subsidized` (tax credit, public housing, TIF), and `property_category` (so hotels and nursing homes are left out).

### 5. Notebook
Write `cities/<city>/model.ipynb` from the template below. Execute it headless:

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1200 --ExecutePreprocessor.kernel_name=python3 cities/<city>/model.ipynb
```

### 6. Check before reporting
- The screen counts make sense: most parcels are excluded as single-family zones or not underbuilt. A huge `no_lot_area` or `zone_not_in_rules` count means a data problem.
- Spot-check 3 newly feasible parcels: zone, lot size, prototype, units, ROC before and after.
- Check the coverage line in `summary.md`. If under 80% of recent units are in zones the model covers, the headline understates the citywide effect. Go back to the setup-zoning skill and add rules for the zones it lists ("most units outside covered zones") before reporting. If that isn't possible, report the coverage share next to the headline.
- Check the calibration block in `summary.md`: units built per year should be close to Census permits for 5+ unit buildings; the largest recent project should be a real building, not a data error (it caps every model project).
- Check the rent level line: a factor far from 1 (below 0.8 or above 1.25), or one at its bound, means costs, the cap rate or the project data are off, or recent projects had abatements or subsidies the data doesn't show. Investigate before reporting; set a sourced `market.rent_factor` in config only with a reason.
- If the headline wasn't computed (no record of recent building), say so prominently and check `year_built` and `existing_units`.
- If the units per year look out of line with the city's recent permits, say so.
- Report the headline, its range, whether the cap binds, and the land release facts, with every caveat from `summary.md`.

### 7. Backtest over time (when an earlier roll exists)
Tests the model rather than the city: run it as of an earlier year and see what got built afterwards (`lvtbuild.timetest`).
- Find the assessment roll as of a start year 5–7 years back (e.g. 2019): county assessor or GIS archives, state geospatial portals with yearly parcel snapshots, or the same ArcGIS service with a historical layer. Best is a full roll with the same fields as today's, including `year_built` and `existing_units`. Most counties publish only older land and building values; then build the earlier roll with `roll_from_earlier_values(parcels, values_then, start_year)`, which takes building data from today's roll and blanks it for buildings finished since. Print its report: earlier parcel IDs that no longer exist (merged or split lots) are dropped. If no older values can be found, say so and skip.
- Check the city's zoning history from the start year to today. If a citywide or broad rezoning took effect since then that changed where apartment buildings (5+ units) are allowed by right or how big they can be, including parking minimums (ADU-only, fee or small site rezonings don't count), use the zoning in force at the start year:
  - Run the setup-zoning skill's "Start-year zoning" section: it writes `zoning/as_of_<year>/` (rules, zone codes, notes naming the earlier map).
  - Standardize the earlier roll with the same mapping, join it to the start-year map, add block groups, and load `rules_then = load_rules(CITY, as_of=<year>)`.
  - `tt = time_backtest(parcels_then, parcels, rules_then, config, costs, start_year=..., end_year=config.year - 1, zip_rents=zip_rents, zoning_as_of=<year>, rules_until=<year the change took effect>)`. `rules_until` cuts the window two years after the change (permit to finished building), so pick a start year at least 3–4 years before it. Pass `zones_unknown=[...]` for zones whose start-year rules couldn't be found.
  - Only if the start-year map or code can't be found: use today's map and rules, and pass `zones_changed=["H1", "RMF*"]` when the change touched some zones (those parcels and projects are left out) or `zoning_changed="<change, ordinance, effective date>"` when it touched most of the city (the slope is then left out of the shared pool). Say why in the notes.
- With no rezoning since the start year: join today's map, add block groups, and call `tt = time_backtest(parcels_then, parcels, rules, config, costs, start_year=..., end_year=config.year - 1, zip_rents=zip_rents)`.
- Then `write_time_test(tt, OUT / "time_test", title=config.name)`.
- If the time test fits the city's own slope, add `conversion_slope` and `conversion_slope_se` (top level of `config.yaml`, each `{value, source}`) as `time_test.md` shows; the model blends it with the shared slope by precision. Then re-run.
- Report the three answers from `time_test.md`: share of new building on parcels called feasible, how much more often feasible parcels were built, and the barely-feasible rate relative to all feasible parcels (the headline assumes about 1).

---

## Notebook template

Sections, one markdown cell each, explaining in plain words:

1. **Setup**
   ```python
   import sys; sys.path.insert(0, '../..')
   from pathlib import Path
   from lvtbuild.lvtshift import use_lvtshift; use_lvtshift()
   from lvtbuild.config import load_config
   from lvtbuild.zoning import load_rules, join_zoning, match_report
   from lvtbuild.parcels import standardize, coverage
   from lvtbuild.inputs import load_base_costs
   from lvtbuild.rents import fetch_zip_rents
   from lvtbuild.run import run_city
   from lvtbuild.report import write_outputs, headline
   CITY = '<city>'
   config, rules, costs = load_config(CITY), load_rules(CITY), load_base_costs()
   ```
2. **Load parcels**: the LVTShift data cells, with a cache in `data/`.
3. **Standardize**: `parcels = standardize(raw, FIELDS)`; print `coverage(parcels)`.
4. **Zoning**: `join_zoning`, then print `match_report`.
5. **Block groups and rents**: `match_to_census_blockgroups`, then `zip_rents = fetch_zip_rents()`.
6. **Run**: `result = run_city(parcels, rules, config, costs, zip_rents=zip_rents)`; show `result.screen_counts`, `result.stock`, `result.units_per_year`.
7. **Outputs**: `write_outputs(result, config, Path('outputs'))`; display `summary.md` and the charts.
