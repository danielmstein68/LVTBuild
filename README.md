# LVTBuild

**LVTBuild** estimates how much new housing gets built when a city shifts property tax off buildings and onto land. It is the companion to [LVTShift](https://github.com/Center-for-Land-Economics/LVTShift): LVTShift answers *who pays more and who pays less*; LVTBuild answers *what gets built as a result*.

> Scope: since December 2026 LVTBuild models only **Minneapolis and St. Paul**, reporting developable capacity, financial feasibility, and how much the tax shift changes building. Shared code may use Minnesota and Twin Cities metro data and tax rules. The other cities in `cities/` are archived from the earlier multi-city phase and not maintained.

---

## How it works

The tax shift raises construction through two channels, reported separately because the evidence behind them differs.

**Cost channel.** A building tax works like a recurring impact fee. For each underbuilt parcel, LVTBuild fits a building prototype within the zoning limits, prices it, and computes return on cost under current taxes and under the reform. The reform enters in two places:

- **Property tax in NOI:** the building is taxed at the lower improvement rate, the land at the higher land rate. Caps on the bill (such as Indiana's 2% circuit breaker) and levies outside them are applied in both runs.
- **Acquisition cost:** the developer pays land plus any existing building, and the price changes by θ times the present value of the change in the parcel's tax: `land + building − θ × Δtax / r`.

Each parcel's margin is its best project's return on cost minus the threshold (the local cap rate plus 1 point). Rents stay at today's market level in both runs, and vary by neighborhood: the city's new-build rent is scaled by each ZIP code's Zillow rent index (ZORI) relative to the city average. The citywide level is then calibrated so that half of the city's recent market-rate projects, re-run as vacant lots, pencil today: they were built, so they penciled. That factor soaks up errors in rent, cost and cap rate together, and the summary prints it next to Zillow's rent. Zoning parking minimums are priced as structured parking.

**Land release channel.** A higher land tax raises the cost of holding vacant or underused land. v1 reports who is squeezed and by how much, with no unit estimate, because there is no empirical anchor for how fast squeezed owners act.

**Headline: units per year.** Feasibility is a gradient, not a line: parcels that pencil by more get built more often. Each candidate gets a yearly chance of being built that rises with its margin (the conversion curve), and is higher for vacant lots and for lots that hold bigger projects. Those site terms matter: without them, the curve mistakes the effect of vacancy and size for the effect of margin. The reform moves only the margin. The curve's level is set so today's chances add up to the city's actual pace of market-rate building over the last decade. Its slope is shared across cities, estimated from backtests over time (run the model on an older assessment roll, see what got built since), and blended with a city's own estimate where one exists. The headline is how much the reform raises those chances, times the units, net of homes replaced; no model project is larger than the city's largest recent project. It is capped at the effect observed in split-rate cities (Banzhaf & Lavery: about 5 points of extra housing growth per decade at a 4:1 ratio, scaled by ratio), with a range from hard costs ±15%. Cities with no record of recent building get no headline.

**Three sliders, maximum:** capitalization share θ, responsiveness (how sharply building responds to margin), and the land release scenario. Everything else is a fixed assumption with a source (`lvtbuild/assumptions.py`).

---

## Commands

| Command | What it does | Status |
|---|---|---|
| `/lvt-zoning <city>` | Builds the city's zoning setup: map joined to parcels plus a sourced rules table, approved by you. | Ready |
| `/lvt-build <city>` | Full pipeline from a city's parcels to units per year, with a summary and charts. Builds zoning first if needed. | Built; backtested in 10 cities, still being calibrated |

---

## Getting started

LVTBuild uses LVTShift for parcel data and tax rates, so clone both side by side:

```bash
git clone https://github.com/Center-for-Land-Economics/LVTShift.git lvtshift
git clone https://github.com/danielmstein68/LVTBuild.git lvtbuild
cd lvtbuild
pip install -r requirements.txt
cp env.template .env
python -m pytest
```

---

## Layout

```
lvtbuild/
  run.py           run_city: screen, price every candidate, count units, describe land release
  assumptions.py   Fixed pro forma inputs, each with its source
  config.py        Per-city config.yaml: taxes, market inputs, sliders, all sourced
  parcels.py       The standard parcel table every city is converted to
  zoning.py        Zoning setup: schema, validation, parcel join, match report
  screen.py        Candidate parcels and the reason each other parcel is out
  capacity.py      Developable capacity: zoned, existing and additional units; funnel to the reform
  prototypes.py    Walk-up, mid-rise, podium, high-rise; fitting them to a zoning envelope
  proforma.py      Hard cost, acquisition, NOI, return on cost; baseline vs reform
  taxes.py         Current and split-rate tax, caps, levies outside caps
  conversion.py    Conversion curve: chance of building by margin; slope fit and blend
  flow.py          The evidence cap on units per year
  timetest.py      Backtest over time: model on an older roll vs what got built since
  history.py       The city's recent building: projects, pace, largest project
  permits.py       Met Council residential permit survey: download, match permits to parcels
  metro.py         Metro-wide conversion-curve fit on the 2021-2025 regional parcel rolls
  land_release.py  Land release facts (descriptive)
  rents.py         Rent by neighborhood from Zillow ZIP-code rents (ACS block groups as fallback)
  inputs.py        National base hard costs
  report.py        results.csv, summary.md, charts
  lvtshift.py      Read-only bridge to an LVTShift checkout

cities/<city>/
  config.yaml      Tax rates, market inputs, sources
  model.ipynb      The reproducible run
  zoning/          rules.csv, zone_codes.csv, notes.md
  outputs/         results.csv, summary.md, charts

data/defaults/     Free default inputs and the research behind them
.claude/skills/    Agent skills (build-city, setup-zoning)
.claude/commands/  Slash-command wrappers
tests/
```

Zoning setups for Denver, Pittsburgh and South Bend come from the November 2026 trial.
