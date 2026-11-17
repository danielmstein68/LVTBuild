# LVTBuild

**LVTBuild** estimates how much new housing gets built when a city shifts property tax off buildings and onto land. It is the companion to [LVTShift](https://github.com/Center-for-Land-Economics/LVTShift): LVTShift answers *who pays more and who pays less*; LVTBuild answers *what gets built as a result*.

> Status: early. The pro forma, prototypes and zoning setup are in place and tested. The full city pipeline (`/lvt-build`) is not built yet.

---

## How it works

The tax shift raises construction through two channels, reported separately because the evidence behind them differs.

**Cost channel.** A building tax works like a recurring impact fee. For each underbuilt parcel, LVTBuild fits a building prototype within the zoning limits, prices it, and computes return on cost under current taxes and under the reform. The reform enters in two places:

- **Property tax in NOI:** the building is taxed at the lower improvement rate, the land at the higher land rate.
- **Land cost:** land prices fall by θ times the present value of the extra land tax: `land − θ × Δland tax / r`.

Projects that cross the feasibility threshold (6% return on cost by default) are newly feasible. Rents stay at today's market level in both runs.

**Land release channel.** A higher land tax raises the cost of holding vacant or underused land. Not modeled yet.

**Headline: units per year.** Newly feasible units are a stock. The model converts them to a yearly flow, capped by the effect observed in split-rate cities.

**Three sliders, maximum:** capitalization share θ, the feasibility threshold, and the land release scenario. Everything else is a fixed assumption with a source (`lvtbuild/assumptions.py`).

---

## Commands

| Command | What it does | Status |
|---|---|---|
| `/lvt-zoning <city>` | Builds the city's zoning setup: map joined to parcels plus a sourced rules table, approved by you. | Ready |
| `/lvt-build <city>` | Full pipeline from an existing LVTShift city model to units per year, with charts. | Planned |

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
  assumptions.py   Fixed pro forma inputs, each with its source
  proforma.py      Hard cost, total development cost, NOI, return on cost; baseline vs reform
  prototypes.py    Walk-up, mid-rise, podium, high-rise; fitting them to a zoning envelope
  zoning.py        Per-city zoning setup: schema, validation, match report

cities/<city>/zoning/
  rules.csv        Rules for housing zones, one row per zone, each with a source
  zone_codes.csv   Every zone code on the map, with parcel counts and match status
  notes.md         Sources, ordinance version and date, gaps

.claude/skills/    Agent skills (setup-zoning)
.claude/commands/  Slash-command wrappers
tests/
```

Zoning setups for Denver, Pittsburgh and South Bend come from the November 2026 trial.
