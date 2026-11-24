# Brief: round 3 re-run (tuning cities)

Your city was re-run in round 2 (see the "Round 2" section of `cities/<slug>/backtest_notes.md`). Since then the shared code changed:
- 2–3 story walk-ups (no elevator) now have their own base cost ($190/sq ft, construction type `wood walk-up`) and use the HUD **walk-up** index; every elevator building, including the 5-story mid-rise, uses the HUD **elevator** index.
- Neighborhood rent scaling now floors at 0.9× the city new-build rent (was 0.7×).
- `merge_projects` counts a project's units once if every parcel repeats the same total, and sums them otherwise. Remove any notebook workaround for this.
- `fetch_block_group_rents(..., cache_dir=...)` accepts a cache folder: pass your city's `data/` folder instead of calling `parse_summary_file` yourself.
- The summary shows class tax rates/caps, the cost indexes, assessed ratio and abatement.

## Do
1. Change `market.cap_rate` to the **Class A / new-construction multifamily** cap rate for your metro from a free survey (fraction), not an all-class average. Source string starts `UNREVIEWED: `. Change nothing else in `config.yaml`.
2. Remove the now-unneeded workarounds above; re-execute `model.ipynb` headless.
3. Append a "Round 3" section to `backtest_notes.md` with the cap rate change and results round 2 → round 3.

## Rules
Write only inside `cities/<slug>/`. Don't edit shared code, tests, `.claude/`, `data/`, other cities, or LVTShift. Don't commit. Don't change any other input.

## Final report (under 150 words)
Round 2 → round 3: cap rate and threshold; share feasible (base / low cost); median model/actual units; roc_baseline p50/p90 on recent sites; baseline feasible units; actual units/yr; implied build-out years; reform headline (range). Any bugs.
