# Brief: start-year zoning for one test city's backtest over time

Goal: this city's backtest over time (`cities/<slug>/time_test.py`) currently judges its earlier roll with today's zoning, and so either leaves rezoned zones out (`zones_changed`) or is kept out of the shared slope pool (`zoning_changed`). Replace that with the zoning in force at the test's start year, as the tool now supports. This runs the tool's documented step; don't tune anything to change a result.

Read first:
- `.claude/skills/setup-zoning/SKILL.md`, especially "Start-year zoning (for backtests over time)", step 3 and "Downtown and form-based zones".
- `.claude/skills/build-city/SKILL.md` step 7.
- `lvtbuild/timetest.py` (`time_backtest`: `zoning_as_of`, `rules_until`) and `lvtbuild/zoning.py` (`load_rules(city, as_of=)`, `join_zoning`).
- The city's `time_test.py`, `zoning/notes.md` and `outputs/time_test/time_test.md`.

## Do
1. Pin down the change: what rezoning took effect after the start year, its ordinance and effective date (that year is `rules_until`).
2. Find the start-year zoning map (archived layer, snapshot, or dated map) and cache it under `cities/<slug>/data/`. Find the code text in force then (codifier's dated versions, the amending ordinance, archived PDFs).
3. Write `cities/<slug>/zoning/as_of_<start year>/`: `rules.csv` (same schema; cite the dated sources), `zone_codes.csv`, `notes.md` (map source and date, code version, effective date of the next change, coverage). Classify zones holding at least 90% of the market-rate units built in the test window.
4. `load_rules("<slug>", as_of=<year>)` must pass.
5. Edit `time_test.py`: join the earlier roll to the start-year map, use `load_rules(CITY, as_of=START)`, pass `zoning_as_of=START, rules_until=<year>`, and drop `zones_changed`/`zoning_changed`. Run it (`python time_test.py` from the city folder).

## Rules
- Write only inside `cities/<slug>/` (time_test.py, zoning/as_of_*/, data/, outputs/time_test/).
- Don't edit shared code (`lvtbuild/`), tests, `.claude/`, config.yaml, today's `zoning/rules.csv`, or other cities.
- Don't guess values. If the start-year map or code can't be found, say exactly what you searched and stop without changing `time_test.py`.
- Don't commit.

## Final report (under 200 words)
- The change and its effective date; the map and code sources used.
- Coverage of the window's building under start-year zoning.
- Time test before and after: window, projects on candidate parcels, Q1 share on feasible, the slope fit (or why none).
- Anything doubtful.
