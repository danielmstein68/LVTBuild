# Brief: re-run one city on the fixed LVTBuild code

The shared code in C:\Users\Dell\lvtbuild\lvtbuild changed after the first backtest round (every city found ~0% of recent projects feasible). Your city already has `config.yaml`, `model.ipynb`, `zoning/`, `backtest_notes.md` and `outputs/` from round 1. Your job: update the city's inputs to the new spec, re-run, and report how the backtest moved.

Read first: `.claude/skills/build-city/SKILL.md` section 4 (new config fields), `lvtbuild/run.py`, `lvtbuild/backtest.py`, `lvtbuild/prototypes.py`, `lvtbuild/config.py`, and your city's `backtest_notes.md` (round 1).

## What changed in shared code
- Operating expenses 27% of rent (was 35%) plus 6% other income; threshold = city cap rate + 1 point (unless `sliders.roc_threshold` is set — **remove it if round 1 set it**).
- Every fitting prototype × parking option is priced; the most profitable wins. New 2-story low-rise (25 ft); mid-rise is 55 ft. Density caps shrink the building. `max_units_per_lot` rules column supported.
- Surface parking for ≤3-story buildings when the lot has room ($10,000/space, 330 sq ft); structured otherwise.
- Taxes: `taxes.assessed_to_cost`, `taxes.abatement_share`, `taxes.class_millage`, `taxes.class_cap_pct`, `taxes.new_building_class`, parcel column `tax_class`; revenue neutrality after caps.
- Costs: `market.cost_index` / `market.cost_index_elevator` from `data/defaults/hud_cost_index.csv` (replaces wage scaling).
- Rent: city Zillow ZORI × 1.10.
- Backtest: merges by `project_id`; leaves out hotels/nursing (via `property_category`), exempt, and `is_subsidized` projects; reports `roc_baseline` percentiles; model units now come from `units_baseline`. `fetch_block_group_rents` falls back to the Census summary file (no key).

## Steps
1. Update `config.yaml` per SKILL.md section 4: add cost indexes, ZORI × 1.10 rent, **measured** `assessed_to_cost`, `abatement_share` where the city routinely abates new apartments, class rates/caps where the state has them. Keep every source string starting `UNREVIEWED: `.
2. Add parcel columns where your data allows: `project_id`, `is_subsidized`, `property_category`, `tax_class`. Add `max_units_per_lot` to rules.csv only if round 1 found per-lot unit caps.
3. Remove any workarounds in your notebook that the shared code now handles (density patch, Census fallback, monkey-patches) and use the shared code. Update any references to removed columns.
4. Re-execute `model.ipynb` headless; it must write `outputs/backtest.json`, `outputs/backtest_projects.csv`, `outputs/summary.md`.
5. Append a "Round 2" section to `backtest_notes.md`: inputs changed (old → new), results old → new, and 3 recent projects still missed with why.

## Hard rules
Write only inside `cities/<slug>/`. Never edit `lvtbuild/`, `tests/`, `.claude/`, `data/`, other cities, or the LVTShift checkout. Don't commit. Free public sources only. Don't tune anything to make the backtest look better: only change inputs to what the spec and sources say. If shared code has a bug, work around it in your notebook and report it.

## Final report (under 250 words)
1. Status.
2. Round 1 → round 2: share in by-right zone, share fit, share feasible (base / low cost), median model/actual units, roc_baseline p50/p90 on recent sites, baseline feasible units, actual units/yr, implied build-out years, reform headline.
3. New inputs: assessed_to_cost (how measured), abatement_share, cost indexes, rent (ZORI value and date), threshold.
4. Top reasons projects are still missed.
5. Bugs in shared code.
