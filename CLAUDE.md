# CLAUDE.md

Guidance for Claude Code when working in this repository.

**Start with [`HANDOFF.md`](HANDOFF.md)** (status, how to run everything, limitations, open work) and check [`docs/decision_log.md`](docs/decision_log.md) before changing any assumption. The previous owner has left; nobody is available to ask.

## Project overview

LVTBuild estimates housing construction caused by a land value tax shift in **Minneapolis and St. Paul** (scope narrowed to the Twin Cities in December 2026). For each city it reports three things: developable capacity, financial feasibility, and how much the tax shift changes building. It is a companion to LVTShift (Center for Land Economics), which models who pays more and less. LVTBuild consumes LVTShift's per-city results (parcels, `land_millage`, `improvement_millage`) and never modifies the LVTShift repo. Expect an LVTShift checkout at `../lvtshift` unless `LVTSHIFT_PATH` in `.env` says otherwise.

Like LVTShift, the repo is driven by an agent through skills in `.claude/skills/` with slash-command wrappers in `.claude/commands/`.

## Commands

```bash
pip install -r requirements.txt
python -m pytest
```

## Design rules (keep these)

- **Twin Cities only, Minnesota-specific is fine.** Shared code in `lvtbuild/` may use Minnesota and metro-specific sources and rules (Met Council regional parcels and permit surveys, Minnesota tax classes and class rates, TIF, Minnesota Housing cost data). The conversion slope may be estimated on the whole seven-county metro even though the headline covers only the two cities. Both cities still run through the same code: fix a problem in shared code or defaults so it applies to both, never by tuning one city's numbers to get a result. The other cities in `cities/` are archived from the multi-city phase and not maintained.

- **Two channels, reported separately:** the cost channel (pro forma feasibility) and the land release channel (holding-cost squeeze). Never combine them into one number.
- **Headline is units per year** from a conversion curve (`lvtbuild/conversion.py`): each candidate parcel's yearly chance of being built rises with how far its best project clears the threshold, and depends on whether the lot is vacant, how big a project it holds, and its land value per square foot, a stand-in for location demand that free rent data misses (fitted per parcel, so margin's effect is measured holding those fixed; the reform moves only the margin, and the land term stays at today's value). Headline = sum of units x (chance under the reform - chance today), net of homes replaced, capped by the effect observed in split-rate cities. It covers zones the model can place projects in; where planned developments hold recent building, the summary adds a second, labeled estimate scaled by their share. The curve's slope and site terms come from a metro-wide fit, one observation per candidate parcel per year on the 2021-2025 regional parcel rolls with city and year terms (`lvtbuild/metro.py`, `cities/metro/fit_slope.py`), blended by precision with a city's own estimate when it has one; its level is set so today's chances add up to the city's actual pace of building over the last ten years (a normal market). Because permits collapsed after 2022, the summary also shows a second, labeled estimate "at today's market": the same curve set to the last two years' pace (`Assumptions.recent_pace_years`). Report both; never blend them. Each city is also calibrated from its own recent building (`run.calibrate_city`): largest project (a size cap), assessed-to-cost ratio, and rent level (the Zillow-based rent is scaled so half of recent market-rate projects, re-run as vacant lots, pencil today).
- **Three sliders, maximum:** capitalization share θ, responsiveness (scales the conversion slope), land release scenario. The feasibility threshold is not a slider: under the curve it only shifts every margin, which the level absorbs. Everything else is a fixed assumption in `lvtbuild/assumptions.py` with its source in the docstring.
- **Capitalization:** the parcel's price changes by `θ × Δannual tax on the parcel as it stands / r`, not by a share of the whole land value. Acquisition is land plus any existing building, plus demolition.
- **Taxes include caps:** use the full effective rate on a new apartment building, including caps and levies outside them. Never copy a rate from LVTShift without checking it covers the whole bill.
- **Rents stay at today's market level** in both runs. Neighborhood variation comes from Zillow ZIP-code rents; the level is calibrated per city, and the calibrated factor is always reported next to Zillow's rent. Pass-through to renters is an outcome, not a feasibility input.
- **Results must be reproducible:** the same inputs give the same numbers.
- **Free data only.** Paid cost data can't ship in the repo; it enters as a user-supplied file with a fixed schema.

## Pipeline

`/lvt-build <city>` (skill `build-city`) writes `cities/<city>/config.yaml` and `model.ipynb`, which loads parcels with the city's LVTShift data steps, then calls `lvtbuild.run.run_city` and `lvtbuild.report.write_outputs`. City-specific data steps stay in `cities/<city>/`; `lvtbuild/` may hold Minnesota and metro-wide logic but no one-city special cases.

## Zoning

Per-city zoning lives in `cities/<city>/zoning/` and is built by the `setup-zoning` skill. `lvtbuild.zoning.load_rules` validates every rules table; numeric columns hold numbers only, with the most restrictive value used when the code gives conditions and the full wording kept in `notes`.

## Testing

Every formula in `proforma.py` and `prototypes.py` has a hand-checked test. Add one when you add or change a formula.
