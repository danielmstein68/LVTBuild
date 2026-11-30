# Brief: raise zoning coverage for one test city

Goal: apply the updated setup-zoning skill (`.claude/skills/setup-zoning/SKILL.md`; read it first, especially step 3 "Where building happens", the `site-specific` category and "Downtown and form-based zones"). Your city's rules table must classify the zones that hold at least 90% of recent market-rate units. Today the model can see only part of where the city builds (the coverage line in `cities/<slug>/outputs/summary.md`).

This is running the tool's zoning step as documented. Don't tune anything to change the headline.

## Do
1. Read `outputs/summary.md` (the coverage line and "Most units outside covered zones"), `zoning/rules.csv` and `zoning/notes.md`.
2. Rank zones by recent market-rate units, as step 3 of the skill says. Use the notebook's setup cells to get `parcels` (see `cities/minneapolis/time_test.py`, `notebook_setup`, for how to execute them without the model run).
3. Add rows for the unclassified zones, from the zoning code with sections cited:
   - Downtown, mixed-use and corridor zones get full rules: height or stories, FAR or coverage where the code sets them, setbacks, parking. Blank means no limit.
   - Planned developments (PUD, PD, PDD, specific-plan districts) get `multifamily_allowed = site-specific`, with no numbers.
   - Fix any planned-development rows wrongly marked `conditional` or `no`.
   - Work down the ranking until zones with rows (any status) hold at least 90% of recent units.
4. `lvtbuild.zoning.load_rules("<slug>")` must pass. Update `zoning/notes.md`: coverage before and after, what was added, sources.
5. Re-execute the notebook headless (`python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 model.ipynb`, from the city folder). If `time_test.py` exists, re-run it too (`python time_test.py`).

## Rules
- Write only inside `cities/<slug>/` (zoning files, notes, notebook outputs).
- Don't edit `config.yaml`, shared code (`lvtbuild/`), tests, `.claude/`, `data/` or other cities.
- If the code is blocked or a zone can't be sourced, say so and leave it out. Don't guess values.
- Don't commit.

## Final report (under 200 words)
- Coverage before and after: the share of recent units in zones with rows, and the share in by-right zones.
- Rows added, by type, and the remaining largest unseen zones.
- Headline before and after.
- If a time test was re-run: projects on candidate parcels, and the slope fit.
- Anything doubtful.
