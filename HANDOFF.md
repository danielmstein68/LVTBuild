# Handoff: LVTBuild (Minneapolis and St. Paul)

Written 2026-12-11 for the agent (or person) who picks this project up. The previous
owner, Daniel, has left the Center for Land Economics (CLE) and isn't available to
answer questions. Everything you need should be here, in `CLAUDE.md`, and in the files
this note points to. **Every decision made on the project, with who made it and why, is
in [`docs/decision_log.md`](docs/decision_log.md).** Read that before changing any
assumption: most "obvious improvements" were already considered and decided.

Contents:

1. [What this is and where it stands](#1-what-this-is-and-where-it-stands)
2. [Current results](#2-current-results)
3. [Repo map](#3-repo-map)
4. [Setup and how to run everything](#4-setup-and-how-to-run-everything)
5. [The model in one page](#5-the-model-in-one-page)
6. [How far to trust it: tests and their status](#6-how-far-to-trust-it)
7. [Known limitations](#7-known-limitations)
8. [Open work, in suggested order](#8-open-work-in-suggested-order)
9. [Rules for working on this repo](#9-rules-for-working-on-this-repo)
10. [Gotchas](#10-gotchas)
11. [Related repos and ownership](#11-related-repos-and-ownership)
12. [Decision log](#12-decision-log)

---

## 1. What this is and where it stands

LVTBuild estimates how much housing a revenue-neutral land value tax shift (land taxed
at 4x the building rate) would build. Since 2026-12-07 it covers **Minneapolis and St.
Paul only**. For each city it reports three things:

1. **Developable capacity**: how much more housing zoning allows than is built.
2. **Financial feasibility**: how much of it pencils at today's rents and costs.
3. **The change from the tax shift**: extra homes a year, from a conversion curve.

It is the companion to **LVTShift** (who pays more and less under the same reform). It
reads LVTShift's city data steps and reform rates and never writes to that repo.

**Status (2026-12-11):** the model is finished for the current round. Everything is
committed and pushed: `main` and `twin-cities` both point to `9caac72` on
`github.com/danielmstein68/LVTBuild` (Daniel's personal GitHub, see section 11). All 176
tests pass. A 20-slide internal results deck is in `deck/`. Nothing is in progress.

History in one paragraph: the repo started on 2026-11-17 as a tool meant to work in
any US city, tested on a dozen cities (Denver, Pittsburgh, South Bend, Minneapolis, Phoenix,
Tulsa, St. Paul, Fort Collins, Cincinnati, Spokane, Charlottesville, College Station).
On 2026-12-07 the scope narrowed to the Twin Cities so shared code could use good
Minnesota and Met Council data. The other cities' folders are archived: they still exist
but aren't maintained, and changes since then may have broken their notebooks.

## 2. Current results

From `cities/<city>/outputs/summary.md` (committed). "Normal market" sets the curve to
each city's ten-year pace of market-rate building; "today's market" to the 2024-25 pace.
They are always reported side by side, never blended.

| | Minneapolis | St. Paul |
|---|---|---|
| Extra homes a year, normal market | **247** (range 117-398) | **33** (range 1-71) |
| Extra homes a year, today's market | **13** (6-20) | **12** (0-26) |
| Pace behind each (market-rate units a year, modeled zones) | 1,760 (ten-year) / 90 (2024-25) | 492 / 180 |
| Of the 247 / 33: more buildings vs bigger buildings | 130 + 117 | 32 + 1 |
| Additional capacity, apartment zones | 460,621 | 287,580 |
| Small-home capacity (up to 3 homes a lot) | 127,255 on 66,839 lots | not separately counted |
| Feasible today / newly feasible under the reform (units) | 145,991 / 45,772 | 54,803 / 30,269 |
| Rent factor (calibrated rent / Zillow-based new-build rent) | 1.25 | 1.39 |
| Tax per $1,000, new apartment: today -> reform land / buildings | 18.99 -> 39.78 / 9.94 | 20.97 -> 51.69 / 12.92 |
| Evidence ceiling (split-rate cities; doesn't bind) | 1,081 | 665 |
| Land release channel (descriptive): squeezed parcels, median added holding cost | 23,256, 0.91% of land value a year | 4,916, 3.07% |

Why the cities differ so much (asked and answered 2026-12-11): Minneapolis builds about
3.6x as much in a normal year; only Minneapolis has tall-building zones where the reform
switches the best project to a bigger one (117 of its 247); and St. Paul's building tax
falls less (38% vs 48%). Newly feasible stock is not very different (45,772 vs 30,269).

The "more vs bigger" split is computed in `deck/make_data.py` from per-parcel results:
bigger = (units under the reform - units today) x today's yearly chance.

## 3. Repo map

```
CLAUDE.md                  design rules (binding; read first)
HANDOFF.md                 this file
README.md                  method overview (partly written for the multi-city phase)
lvtbuild/                  shared code (Minnesota-specific is allowed; no one-city special cases)
  assumptions.py           every fixed assumption, each with its source in the docstring
  config.py                city config schema (cities/<city>/config.yaml); cost_file key
  inputs.py                hard-cost files (load_base_costs, costs_for)
  parcels.py, screen.py    parcel standardization, lot dimensions, candidate screen
  prototypes.py            5 building prototypes fitted to zoning; single-stair rule
  proforma.py              return on cost under current taxes and the reform
  taxes.py                 class rates, revenue-neutral split
  run.py                   run_city: calibration (pace, assessed-to-cost, rent factor), curve, cases
  conversion.py            conversion curve: rate(), site covariates, fit_slope (Poisson)
  metro.py                 metro panel: Met Council rolls, planned land use, permits, pricing, fit
  permits.py               Met Council permit survey download and parcel matching
  history.py               recent projects from permits; market-rate rule; coverage
  capacity.py              capacity funnel and small-home capacity
  land_release.py          land release channel (descriptive)
  report.py                summary.md, charts, capacity_by_zone.csv
  backtest.py, timetest.py backtests (recall; time backtests from the multi-city phase)
  rents.py, flow.py, zoning.py, lvtshift.py
cities/
  minneapolis/, st_paul/   the two live cities: config.yaml, zoning/, model.ipynb, make_notebook.py,
                           data loaders, outputs/ (summary.md, charts, backtest.json; results.csv gitignored)
  metro/                   metro-wide slope: fit_slope.py, oos_test.py, robustness_curve.py,
                           lost_events.py, investigation.md, accuracy_tests.md, outputs/
  rent_holdout.py, robustness.py, attribution_check.py, rent_tif_check.py  (+ .json results)
  <other cities>/          archived multi-city phase
data/
  defaults/                national default costs and research notes (no longer used by the two cities)
  twin_cities/             base_costs.csv (local hard costs) + costs_research.md
docs/
  decision_log.md          every decision, dated, with who and why
  minnesota_development_law.md   state and local development law checked against the Revisor
  tax_split_check.md       LVTBuild vs LVTShift reform rates; the 2025-26 bill's form
  TODO.md                  to-do from the multi-city phase (partly stale; see section 8)
deck/                      internal results deck (PowerPoint) and its build scripts
tests/                     176 tests; every proforma/prototype formula hand-checked
.claude/skills/            build-city, setup-zoning (slash commands /lvt-build, /lvt-zoning)
```

## 4. Setup and how to run everything

**Environment (as used):** Windows 11, Python 3.12, Node 24, Git Bash and PowerShell.
`pip install -r requirements.txt` (the deck also needs `python-pptx`, `lxml`; the
validators need `defusedxml`). An LVTShift checkout at `../lvtshift` or wherever
`LVTSHIFT_PATH` in `.env` points (copy `env.template`). LVTShift is public:
`github.com/Center-for-Land-Economics/LVTShift`.

**Data is not in git.** `cities/*/data/`, `data/cache/`, `cities/*/outputs/**/results.csv`
and `cities/metro/outputs/panel.parquet` are gitignored. They are downloaded or rebuilt
from free public sources (City of Minneapolis and Hennepin/Ramsey ArcGIS services, Met
Council regional parcels and permit survey, Zillow ZORI, ACS). A fresh clone must run the
steps below in order before anything downstream works.

**Order and approximate run times on the previous machine:**

| Step | Command (from repo root unless noted) | Time | Writes |
|---|---|---|---|
| Tests | `python -m pytest` | seconds | |
| Minneapolis zoning rules | `cd cities/minneapolis && python build_zoning.py` (2021 rules: `build_zoning_2021.py`) | minutes | `zoning/rules.csv`, zone maps |
| Metro panel + fit | `cd cities/metro && python fit_slope.py` | ~15 min (5 rolls) | `outputs/panel.parquet`, `slope_fit.json` |
| Refit only (fit change, not pricing) | `python fit_slope.py --refit` | seconds | `slope_fit.json` |
| Copy the fit into the model | edit `conversion_*` values in `lvtbuild/assumptions.py` (by hand, with the docstrings) | | |
| Out-of-sample test | `cd cities/metro && python oos_test.py --train 2021 2022 --test 2023 2024 2025` and `python oos_test.py` | ~2 min each | `outputs/oos_*.json` |
| Slope robustness | `cd cities/metro && python robustness_curve.py` | ~2 min | `outputs/robustness_curve.json` |
| City runs | `cd cities/<city> && jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=3600 model.ipynb` | ~10 min each | `outputs/*` |
| Rent holdout | `cd cities && python rent_holdout.py` | ~10 min | `rent_holdout.json` |
| Headline robustness | `cd cities && python robustness.py [city]` | ~25 min per city | `robustness.json` (merges by city) |
| Deck data + maps | `python deck/make_data.py` | ~2 min | `deck/data.json`, `deck/assets/map_*.png` |
| Deck | `cd deck && npm install` once, then from root `NODE_PATH=deck/node_modules node deck/build_deck.js` | seconds | `deck/twin_cities_lvtbuild.pptx` |

**What depends on what:**
- A change to **pricing** (costs, rents, taxes, zoning rules, screen) changes every
  parcel's margin, so it needs the **full metro rebuild** (`fit_slope.py`, not
  `--refit`), then new curve values in `assumptions.py`, then the out-of-sample test,
  both city runs, the rent holdout and the robustness runs.
- A change only to **the fit** (which terms, which observations) needs `--refit`.
- A change only to **reporting** needs the city runs (or a careful hand-patch of
  `summary.md` and the notebook's saved output, as was done once for a wording fix).
- `deck/make_data.py` needs `results.csv` (from the city runs) and the parcel polygons
  in `cities/*/data/`.

## 5. The model in one page

**Pipeline per city:** parcels (assessor + county polygons, via the city's data steps)
-> zoning join (`cities/<city>/zoning/rules.csv`) -> screen (candidates: underbuilt,
not exempt/condo/subsidized/recent) -> every fitting prototype priced under current
taxes and the reform -> best project per parcel -> margin -> conversion curve -> units
per year; plus capacity, feasibility funnel and the descriptive land release channel.

**Pro forma (cost channel):** return on cost = net operating income / development cost.
- Rent: Zillow ZORI by ZIP, city level x 1.10 new-construction premium, then scaled by
  the calibrated rent factor (half of recent market-rate projects, re-run as vacant lots,
  pencil today). Rents are the same in both runs.
- Operating costs 27% of income, other income 6% of rent, vacancy 5%, efficiency 0.82
  (single-stair buildings: 0.82 + 194 sq ft per floor plate, max 0.90).
- Property tax at the full effective rate on a new class 4a apartment, all taxing bodies;
  new buildings assessed at the measured assessed-to-cost ratio (0.52 Minneapolis, 0.51
  St. Paul). Reform: revenue-neutral, land 4x buildings.
- Development cost: acquisition (land + existing building + demolition, demolition = 0
  placeholder) + hard cost per gross sq ft (`data/twin_cities/base_costs.csv`: walk-up
  $232, 5-story wood $244, 7-story podium $249, 12-story concrete $262; St. Paul x
  0.985 / 0.992) + 35% soft costs + fees per unit (Minneapolis $4,433.50, St. Paul
  $3,685: Met Council SAC + parkland dedication) + parking where required ($33,300
  structured, $10,000 surface; in the current runs no candidate's best project needs parking).
- Capitalization: the parcel's price changes by theta x (change in annual tax on the
  parcel as it stands) / r, theta = 0.5.
- Threshold: cap rate 4.75% (Northmarq Q2 2026, Class A low end) + 1 point = 5.75%.

**Conversion curve:** yearly chance of being built = exp(level + slope x margin +
1.96 x vacant + 0.81 x log(net units) + 0.63 x log(land $/sq ft)), margin in points,
clipped to [-6, +4]. Slope 0.168 (s.e. 0.103), from the metro fit: Poisson, one
observation per candidate parcel per year, 2021-2025 Met Council parcel rolls, built =
a new market-rate 5+ unit permit that year, city and year terms, errors clustered by
parcel; 275,499 parcel-years, 152 built, 47 cities. Between-city spread 0.15 (chosen,
kept on 2026-12-08) widens each city's slope uncertainty to 0.18. The level is set per
city so today's chances add up to its pace. The reform moves only the margin; the land
term stays at today's value. Headline = sum of units x (chance under reform - chance
today), net of homes replaced, capped by the split-rate evidence (Banzhaf & Lavery 2008).

**Range:** hard costs +/-15% and slope +/-1 s.e. (decided 2026-12-08 to keep this
range rather than widen it for the location sensitivity). Note the cost range can move
the boost either way because the curve stops rising at +4 points.

**Sliders (max three):** theta, responsiveness (scales the slope), land release
scenario. The threshold is not a slider.

## 6. How far to trust it

Full write-up: `cities/metro/accuracy_tests.md` (read it; it is the honest record).

| Test | Result |
|---|---|
| Recall of recent projects (Minneapolis 178, St. Paul 54) | 94% / 100% in by-right zones; 90% / 89% fit a model building; model units 91% / 102% of actual |
| Permit counts | Met Council 2,516 units a year (Minneapolis 5+ unit, 2016-25) vs Census 2,476 |
| Reform rates vs LVTShift | St. Paul within 0.2%; Minneapolis 2-7%, from LVTShift's starting rate, not the split; bill's two-base form within 1% for apartments |
| Hard costs | study costs match two Minneapolis project budgets ($188-224/sq ft); permit valuations are a floor |
| Rent holdout | passes: calibrated on one cohort, 40-54% of the other pencils |
| Out of sample (does margin predict later building?) | **mixed** on local costs: 2021-23 -> 2024-25 +0.39 (90%: +0.08 to +0.72); 2021-22 -> 2023-25 -0.63 (-1.03 to -0.22). Both passed on the old national costs; costs were not chosen by this test |
| Top-margin parcels | in both splits got 2-3x the building predicted |
| Slope robustness | positive across years and places (0.08-0.34); 0 to 0.93 depending on how location is measured (block-group rents, no land term, flat rent) |
| Headline robustness | theta, cap rate +/-0.25, underbuilt cutoff barely move it; costs and slope do. At slope ~0, Minneapolis keeps 119 (bigger buildings), St. Paul drops to 2 |

Bottom line agreed for presenting: the inputs check out against local data; whether
profitability predicts building is mixed out of sample; the size of the effect depends
most on how location is measured. Minneapolis's estimate is sturdier than St. Paul's.

## 7. Known limitations

- About 36 built parcels on new plats (no assessed value yet) and about 25 the roll
  already shows under construction are missing from the metro fit.
- The curve is fit on 2021-2025 only; earlier Met Council rolls need a data request.
- The reform is modeled as a within-class 4:1 split. The 2025-26 bills (HF 161 / SF 1422;
  HF 1342 in 2023-24; none enacted; reintroduction reported for January 2027) use uniform
  rates on tax capacity and land value: same for apartments within 1%, but single-family
  land would pay more. Rebuild when the 2027 text appears.
- Hard costs come from a Minneapolis study; no St. Paul project budgets could be read
  (Legistar blocks scripted access).
- Location vs profitability: the slope's size depends on how location is measured.
- The land release channel has no unit estimate (descriptive only).
- Demolition cost is an unsourced placeholder of $0.
- The rent factor (1.25 / 1.39) absorbs whatever is off in rents, costs and the cap rate.
- St. Paul H1/H2 small lots are sized with the apartment prototypes; no separate
  small-home count.
- Assessed-to-cost is measured against the 5-story type and applied to all types; when
  relative costs change, walk-up taxes move with it (this is why the rent factor rose
  with the local costs).
- Planned-development zones (PR1/PR2 in Minneapolis) are outside the modeled zones (6% of
  recent Minneapolis units).

## 8. Open work, in suggested order

None of these is scheduled; Daniel left before deciding them. The first four are the
"proposed next steps" on the deck's last slide.

1. **St. Paul project budgets:** open HRA board reports on `stpaul.legistar.com` by hand
   (845 Grand / Victoria Crossing, others) to check costs there.
2. **Firm up the slope:** impute values for the ~36 new-plat parcels with their own term
   (like public land, `metro.impute_land_values`) and request pre-2021 Met Council rolls.
   Either needs a full metro rebuild.
3. **2027 bill:** model the bill's two-base form when the text is introduced.
4. **External decks:** decide which results, ranges and caveats go to councils or
   legislators (CLE's council decks live in the `landslide` repo; see section 11).
5. **Location measurement:** the biggest uncertainty. Any test that separates location
   demand from profitability (better rent data, hedonic rents) would narrow it.
6. **Land release unit estimate:** needs an empirical anchor (docs/TODO.md).
7. Old to-do items in `docs/TODO.md` that are multi-city (other cities, Phoenix code,
   Tulsa PUDs) no longer apply unless the scope widens again.

Questions Daniel never answered (from the accuracy discussion, 2026-12-07): what the
numbers are for (public report vs internal), and what result would make him stop
trusting the headline. The deck was made for an internal CLE audience.

## 9. Rules for working on this repo

Binding rules are in `CLAUDE.md` (design rules: two channels never combined; three
sliders max; capitalization formula; taxes include caps; rents at today's level; free
data only; reproducible; no one-city tuning; hand-checked tests for every formula).
Working practices the owner set or confirmed (details and dates in the decision log):

- **Never tune one city's numbers to get a result.** Fix shared code or defaults so the
  fix applies to both cities. Never choose an input because a test comes out better
  (the local costs were kept even though they turned the out-of-sample test mixed).
- **Report honestly.** If a test fails, say so; keep it in `accuracy_tests.md`.
- **Every number has a source** in the docstring or config `source:` field. Values marked
  `UNREVIEWED:` in configs were filled by an agent and not human-reviewed.
- **Both paces, labeled, never blended** (normal vs today's market).
- **Ask before** committing, pushing, merging, or anything outward-facing. The owner
  approved each commit explicitly.
- Plain language in summaries and messages; short, concrete answers.
- Minnesota-specific shared code is allowed (since 2026-12-07); one-city special cases in
  `lvtbuild/` are not.

## 10. Gotchas

- **Windows paths:** the pptx skill's validator fails on long paths; copy the skill to a
  short folder first. Use the scratchpad, not `/tmp`.
- **Heredocs in Git Bash** mangle backslashes and quotes inside embedded Python; write
  edit scripts to a file and run them. Notebooks use CRLF line endings inside JSON
  strings; patch them with `json.load`/`json.dump`, not text replacement.
- **Notebook edits:** `make_notebook.py` regenerates each city's notebook; keep the two in
  sync if you change setup cells.
- **Cost changes need a full metro rebuild**, not `--refit` (pricing is baked into the panel).
- **Minneapolis council documents** (`lims.minneapolismn.gov`) sit behind a Cloudflare
  check: curl and WebFetch fail; a direct PDF link opens a save dialog in the browser
  pane. Reading the PDF from inside an already-open LIMS page with pdf.js worked.
- **St. Paul Legistar** returns 403 to every scripted client tried.
- **St. Paul open data** moved from Socrata to ArcGIS Hub.
- **Rendering the deck:** LibreOffice isn't installed; PowerPoint is. Export slides
  through PowerPoint COM from PowerShell (`$p.Slides.Item(i).Export(...)` or
  `$p.SaveAs(path, 32)` for PDF).
- `results.csv` St. Paul `parcel_id` is numeric (leading zero dropped); Ramsey polygons
  use `ParcelID` strings. Minneapolis ids are `'p' + PID`.
- The deck's chart text uses Arial because DM Sans (CLE's brand font) isn't installed on
  the previous machine.

## 11. Related repos and ownership

- **This repo:** `github.com/danielmstein68/LVTBuild`, Daniel's personal account. If CLE
  should keep it, someone with that account must transfer it or grant access; nothing
  was transferred as of 2026-12-11.
- **LVTShift:** `github.com/Center-for-Land-Economics/LVTShift`, CLE's public tax-shift
  model. Read-only from here.
- **landslide:** CLE's internal deck-building repo (council "Land Value Return" decks,
  Slidev, CLE brand in `brand/`). The LVTBuild deck deliberately does **not** live there
  (decided 2026-12-08); its logos were copied into `deck/assets/`. Its house rules
  (`docs/DECK_PRINCIPLES.md`) are worth reading before making an external deck.
- **CivicMapper / GeoVizWiz:** CLE's mapping app; not used by LVTBuild.

## 12. Decision log

Every decision from 2026-11-17 to 2026-12-11, reconstructed from all session transcripts
and checked against the repo: [`docs/decision_log.md`](docs/decision_log.md). Each entry
gives the date, what was decided, who decided (with the owner's words where they
decided), the alternatives, the reason, where it lives in the code, and whether it is
still in force.
