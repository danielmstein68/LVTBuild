# Brief: final run on the frozen model

The LVTBuild model is **frozen at git commit b28b418** (branch `feat/build-pipeline`). This run measures how well it does. Your city already has a folder from earlier rounds; bring its inputs up to the current spec, run it, and report. **Do not change the model**, and don't choose any input by looking at backtest results.

Read first: `.claude/skills/build-city/SKILL.md` (sections 3b, 4 and the notebook template), `lvtbuild/run.py`, `lvtbuild/backtest.py`, `lvtbuild/config.py`, `lvtbuild/prototypes.py`, and your city's `backtest_notes.md`.

## Bring the city to the current spec
1. `config.yaml`, per SKILL.md section 4:
   - **Cap rate** by the SKILL.md source rule (Northmarq metro report: Class A figure or low end of range; else another named survey with a stated method; never lender tables or asking cap rates). Say which rule in the source string.
   - **Remove `taxes.assessed_to_cost`** so the model measures it from your city's recent buildings (it needs `year_built`, `existing_units`, `improvement_value`). Keep it only if your city has fewer than 5 recent market-rate buildings with values; then explain why in the source.
   - HUD **cost indexes** (`data/defaults/hud_cost_index.csv`), **rent** = city ZORI (latest month) × 1.10, `abatement_share` if the city routinely abates new apartments, class rates/caps where the state has them, no `sliders.roc_threshold`.
   - Every source string starts `UNREVIEWED: `.
2. Parcels: provide `project_id`, `is_subsidized`, `property_category`, `tax_class` where your data allows. Drop master/aggregate parcels.
3. Notebook: follow the skill's template using shared code only — `fetch_block_group_rents(fips, 2024, cache_dir=<your data folder>)`, `run_city`, `write_outputs`, `backtest`. Remove any old workarounds or monkey-patches for things the shared code now does. Re-execute headless.
4. Append a "Final run (b28b418)" section to `backtest_notes.md`: inputs (with what changed since your last round), results, 3 recent projects missed and why, 3 found.

## Hard rules
Write only inside `cities/<slug>/`. Never edit `lvtbuild/`, `tests/`, `.claude/`, `data/`, other cities, or the LVTShift checkout. Don't commit. Free public sources only. If shared code has a bug, **don't patch around it in a way that changes results** — report it, and say how it affects your numbers.

## Final report (under 250 words)
1. Status.
2. Results: projects tested (and left out: not housing / exempt / subsidized); share in by-right zone; share fit; share feasible base / low cost; median model/actual units; roc_baseline p10/p50/p90 on recent sites; threshold; baseline feasible units; actual units/yr; implied build-out years; reform headline and range; whether the evidence cap binds; land release facts.
3. Inputs: cap rate (rule used), measured assessed_to_cost (and how many buildings), rent (ZORI value, month), cost indexes, tax rate, abatement.
4. Top reasons projects are missed.
5. Bugs in shared code.
