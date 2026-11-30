# Brief: re-run after the post-freeze fixes

Your city ran in the "Final run (b28b418)" round (see that section of `cities/<slug>/backtest_notes.md`). The shared code has since changed (uncommitted, on `feat/build-pipeline`):

- **Headline method:** units per year = market-rate units built per year × (newly feasible units ÷ units feasible today), still capped by the split-rate evidence. Falls back to the old 10-year spread only when nothing pencils today or there's no record of recent building.
- **Units are net** of homes already on the parcel (`existing_units`).
- **Project size cap:** no model project is larger than the city's largest recent market-rate project (measured; a sourced `max_project_units` in config overrides).
- **Screen** now excludes `is_subsidized` parcels and non-housing (`property_category` matching hotels, nursing homes, etc.).
- **Assessed-to-cost** is measured on merged projects and skips buildings finished in the last year.
- **Rent ceiling** for neighborhood scaling is now 1.25× (was 1.5×).
- `run_city(...)` takes `calibration=` instead of `assessed_to_cost=`; `result.calibration` holds the measured values. `history.py` holds `recent_projects`, `merge_projects`, `city_history`.

## Do
1. Change **no inputs** in `config.yaml` (don't add `max_project_units` unless the measured largest project is clearly a data error; if so, explain).
2. Update the notebook only where the API changed. Re-execute headless.
3. Append a "Post-freeze re-run" section to `backtest_notes.md` with results before → after.

## Rules
Write only inside `cities/<slug>/`. Don't edit shared code, tests, `.claude/`, `data/`, other cities, or LVTShift. Don't commit.

## Final report (under 200 words)
Before → after: share feasible (base / low cost); median model/actual units; feasible today (net units); newly feasible (net); increase %; built per year; largest recent project (the size cap); assessed_to_cost; headline and range; method used; whether the cap binds. Any bugs, and anything in the calibration block that looks wrong.
