# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project overview

LVTBuild estimates housing construction caused by a land value tax shift. It is a companion to LVTShift (Center for Land Economics), which models who pays more and less. LVTBuild consumes LVTShift's per-city results (parcels, `land_millage`, `improvement_millage`) and never modifies the LVTShift repo. Expect an LVTShift checkout at `../lvtshift` unless `LVTSHIFT_PATH` in `.env` says otherwise.

Like LVTShift, the repo is driven by an agent through skills in `.claude/skills/` with slash-command wrappers in `.claude/commands/`.

## Commands

```bash
pip install -r requirements.txt
python -m pytest
```

## Design rules (keep these)

- **Two channels, reported separately:** the cost channel (pro forma feasibility) and the land release channel (holding-cost squeeze). Never combine them into one number.
- **Headline is units per year**, capped by the effect observed in split-rate cities.
- **Three sliders, maximum:** capitalization share θ, feasibility threshold, land release scenario. Everything else is a fixed assumption in `lvtbuild/assumptions.py` with its source in the docstring.
- **Capitalization:** the parcel's price changes by `θ × Δannual tax on the parcel as it stands / r`, not by a share of the whole land value. Acquisition is land plus any existing building, plus demolition.
- **Taxes include caps:** use the full effective rate on a new apartment building, including caps and levies outside them. Never copy a rate from LVTShift without checking it covers the whole bill.
- **Rents stay at today's market level** in both runs. Pass-through to renters is an outcome, not a feasibility input.
- **Results must be reproducible:** the same inputs give the same numbers.
- **Free data only.** Paid cost data can't ship in the repo; it enters as a user-supplied file with a fixed schema.

## Pipeline

`/lvt-build <city>` (skill `build-city`) writes `cities/<city>/config.yaml` and `model.ipynb`, which loads parcels with the city's LVTShift data steps, then calls `lvtbuild.run.run_city` and `lvtbuild.report.write_outputs`. Nothing in `lvtbuild/` may name a city.

## Zoning

Per-city zoning lives in `cities/<city>/zoning/` and is built by the `setup-zoning` skill. `lvtbuild.zoning.load_rules` validates every rules table; numeric columns hold numbers only, with the most restrictive value used when the code gives conditions and the full wording kept in `notes`.

## Testing

Every formula in `proforma.py` and `prototypes.py` has a hand-checked test. Add one when you add or change a formula.
