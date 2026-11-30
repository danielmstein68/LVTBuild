# Brief: backtest over time for one test city

Goal: run the shared backtest over time (`lvtbuild/timetest.py`) for your city, so its
conversion slope can be pooled into the model's shared slope. This tests the tool, not
the city: don't tune anything about the city to improve the result.

## What exists
- `lvtbuild/timetest.py`:
  - `time_backtest(parcels_then, parcels_now, rules, config, costs, start_year, end_year, zip_rents=...)` runs the model on an earlier roll and compares it with what was built since.
  - `write_time_test(tt, outdir, title)` writes `time_test.md`, `time_test.json` (including `q3.slope_fit`) and CSVs.
  - `roll_from_earlier_values(parcels_now, values_then, start_year)` builds the earlier roll when the county publishes old land/building values but no old building data. Today's standardized, zoned parcels supply everything else.
- Template: `cities/minneapolis/time_test.py`. It executes the city notebook's code cells up to the model run, to get today's `parcels`, `rules`, `config`, `costs` and `zip_rents`, then prepares the earlier roll and calls the shared functions. Copy its approach.
- Read the module docstring of `lvtbuild/timetest.py` first.

## Do
1. Write `cities/<slug>/time_test.py` following the template. Use the source and start year given in your task message.
   - **Full earlier roll** (values plus units and year built): standardize it with the same field mapping as today's roll, join zoning with today's map, and add block groups, as the template does.
   - **Values only:** load the old values as `parcel_id, land_value, improvement_value`, using the same ID format and the same value basis as today's mapping (market value; apply today's ratio conversion if the notebook uses one). Then call `roll_from_earlier_values(parcels, values_then, START)`. Print its report.
2. Cache any download in `cities/<slug>/data/` (gitignored), so re-runs read the same file.
3. Run it with `end_year = config.year - 1`. Outputs go to `cities/<slug>/outputs/time_test/`.
4. Sanity-check before reporting:
   - the earlier roll's parcel count and value totals against today's (same order of magnitude);
   - the share of earlier parcels matched to today;
   - the number of projects built in the window against the city's recent pace (the calibration block in `outputs/summary.md`).

## Rules
- Write only inside `cities/<slug>/`.
- Don't edit shared code (`lvtbuild/`), tests, `.claude/`, `data/`, other cities, `config.yaml`, `zoning/` or `model.ipynb`. If shared code looks wrong, say so in your report instead of changing it.
- Don't commit.
- If the source turns out unusable (missing fields, wrong year, can't download), stop and report why. Don't substitute another source without saying so.

## Final report (under 200 words)
- Source and year used, and whether it was a full roll or values only (plus the `roll_from_earlier_values` report).
- Parcels in the earlier roll, and projects and units built in the window.
- Q1: share of new units on parcels called feasible.
- Q2: build-rate ratio, feasible vs infeasible.
- Q3: barely-feasible vs all feasible.
- The fitted slope with its standard error and number of built parcels.
- Anything that makes this city's test unreliable.
