# LVTBuild decision log

Every decision made on LVTBuild from 2026-11-17 to 2026-12-11, reconstructed on
2026-12-11 from all nine Claude Code session transcripts (208 messages from the owner,
deduplicated across compacted sessions) and checked against the repo at `9caac72`.
Companion to [`HANDOFF.md`](../HANDOFF.md).

**How to read an entry:** *Decided* is what was chosen; *By* says whether the owner
(Daniel) decided it (his words quoted), approved an agent's proposal, or let an agent's
default stand without objection; *Alternatives* and *Why* come from the conversation
("not stated" where it wasn't); *Where it lives* points into the code; *Status now* says
whether it still holds at `9caac72`. Later entries override earlier ones; when an early
decision was superseded, the entry says by what.

Caveats: the log was written by agents reading the transcripts, so wording is a
paraphrase except for quoted words. A few Dec 7 entries rest only on a session summary
(the transcript was compacted) and their timing is approximate. "Design doc" in the
November entries is the owner's design document kept as a private claude.ai artifact,
not in this repo; CLAUDE.md and README.md carry what survived from it.

## Decisions that most constrain future work (all in force)

| Since | Decision | Where |
|---|---|---|
| 11-17 | LVTBuild never modifies LVTShift; it reads LVTShift's data steps and reform | `lvtbuild/lvtshift.py`, CLAUDE.md |
| 11-17 | Capitalization: price changes by theta x annual tax change / r; acquisition = land + building + demolition | `proforma.py`, CLAUDE.md |
| 11-17 | Rents at today's market level in both runs; pass-through is an outcome | CLAUDE.md |
| 11-17/20 | Headline is units per year, capped by split-rate evidence (Banzhaf & Lavery) | `run.py`, `assumptions.py` |
| 11-17 | Two channels (cost, land release) reported separately, never combined (from the design doc) | CLAUDE.md |
| 11-24 | Rent: Zillow ZIP rents, level calibrated so half of recent projects pencil | `rents.py`, `run.py` |
| 11-30 | Conversion curve, fit per parcel with site terms; level set to the city's pace | `conversion.py`, `run.py` |
| 11-30 | Three sliders max: theta, responsiveness, land release scenario; threshold is not a slider | `config.py` |
| 11-30 | Build the tool, not city results: never tune one city's numbers | CLAUDE.md |
| 11-30 | No pull requests; commit to the branch and merge straight to main, with the owner's OK | working practice |
| 12-07 | Scope: Minneapolis and St. Paul only; Minnesota-specific shared code allowed | CLAUDE.md |
| 12-07 | Met Council permit survey is the project list; TIF and partly-4d count as market-rate; >=50% 4d or public funds = subsidized | `permits.py`, `history.py` |
| 12-07 | Metro-wide slope (2021-2025 rolls) with a land-value site term | `metro.py`, `cities/metro/fit_slope.py` |
| 12-07 | Normal-market headline plus a labeled today's-market estimate, never blended | `report.py` |
| 12-07 | Underbuilt cutoff 1.5x land value; vacant public land in the fit | `assumptions.py`, `metro.py` |
| 12-08 | Local hard costs (Street Level Advisors 2024 study) via `cost_file`; St. Paul by HUD ratio | `data/twin_cities/` |
| 12-08 | Minneapolis lot-of-record rule (545.990) and three-home lots | `cities/minneapolis/build_zoning.py` |
| 12-08 | Between-city spread kept at 0.15; headline range kept (costs +/-15%, slope +/-1 s.e.) | `assumptions.py` |
| 12-08 | Out-of-sample result reported as mixed; inputs never chosen by test outcome | `cities/metro/accuracy_tests.md` |
| 12-08 | Results deck: PowerPoint, internal CLE audience, ~20 slides, in this repo (not landslide) | `deck/` |

## Period 1: 2026-11-17 to 2026-11-24 (multi-city design and first build)

Source: chunk1_nov17-26.md (entries #1-#48; the digest's last entry is 2026-11-24). Status checked against the repo at C:\Users\Dell\lvtbuild (branch twin-cities, HEAD 9caac72) on 2026-12-11. "Design doc" means the user's claude.ai design doc artifact (https://claude.ai/artifact/STBuDSBWVxSXLrnDKqrJQz). It is not in the repo.

### 2026-11-17 — Zoning drives the method; look for a full zoning database first
- **Decided:** The user's starting assumption was that the method rests on zoning, with the National Zoning Atlas as the source for a full zoning database. The user also asked whether a downloadable nationwide zoning database exists and whether every city has one.
- **By:** user ("I think the plan is to use the zoning atlas right which let's us have a full zoning database?")
- **Alternatives considered:** Atlas only; paid national vendors (Zoneomics, Land Use Labs, Regrid); per-city GIS map plus rules extracted by an agent; bottom-up vs top-down vs hybrid design; prototype parcel types vs every parcel.
- **Why:** The design doc's RAND-style method uses zoning to pick candidates and to size projects.
- **Where it lives:** .claude/skills/setup-zoning/SKILL.md; lvtbuild/zoning.py
- **Status now:** Superseded. The Atlas proved unusable (no downloadable data for any trial city). Zoning now comes from per-city GIS maps plus rules extracted by an agent (see the 7-step flow below).

### 2026-11-17 — LVTBuild does not model the tax shift; LVTShift already does
- **Decided:** Computing the tax shift is not LVTBuild's job. It takes the tax side from LVTShift (`land_millage`, `improvement_millage`). The new work is everything that decides whether a project gets built.
- **By:** user ("The tax shift isnt useful lol thats what LVT shift has haha")
- **Alternatives considered:** The agent had pitched "the tax shift itself doesn't need zoning" as a point in favor of zoning-light options A and B.
- **Why:** LVTShift already models the shift.
- **Where it lives:** CLAUDE.md project overview; lvtbuild/lvtshift.py; lvtbuild/taxes.py (revenue-neutral rates are still solved in LVTBuild after caps)
- **Status now:** In force. LVTBuild still re-solves revenue-neutral rates after caps (taxes.revenue_neutral_factor), and CLAUDE.md requires checking that any copied rate covers the whole bill.

### 2026-11-17 — Zoning acquisition flow (user's 7-step design)
- **Decided:** The user's flow: (1) check whether zoning is already entered; (2) find the zoning map online; (3) find the zoning code online; (4) if both are found, good; (5) if one is missing, ask the user to upload it; (6) if the code is missing, sort zones by name (option B); (7) if the map is missing, stop as too inaccurate.
- **By:** user ("Agent checks if it has the zoning already entered ... If its missing map, its prob just too inacurate to work")
- **Alternatives considered:** Option A (copy what was built nearby), option B (sort zones by name), option C (full zoning lookup); the agent had recommended A+B as the standard path with C for pilots.
- **Why:** not stated beyond the flow itself.
- **Where it lives:** .claude/skills/setup-zoning/SKILL.md ("The flow")
- **Status now:** In force, as revised in the next entry (the skill now has 8 steps, adding "where building happens").

### 2026-11-17 — Revised zoning flow approved and written into the design doc
- **Decided:** The agent's refinement of the user's flow was accepted:
  - Check `cities/<city>/zoning/` and the Atlas first.
  - For the map, look for a zoning field in the parcel data before a GIS layer.
  - Extract rules for housing zones only, citing each rule.
  - When both map and code are found, report the unmatched share, and the user approves the rules table.
  - If one piece is missing, ask the user to upload it.
  - If the code is still missing, use B+A: sort zones by name, size projects from recent construction, and note lower confidence.
  - If the map is still missing, stop and explain.
  - Flag PUDs and unmatched parcels and report their share.
  - This replaced "Step 1: Zoning" in section 5 of the design doc.
- **By:** user approved agent proposal ("I like this yes")
- **Alternatives considered:** The user's original 7 steps.
- **Why:** A zoning code in the parcel data is free. B alone can't size buildings. The user check catches extraction errors. A wrong number is worse than none.
- **Where it lives:** .claude/skills/setup-zoning/SKILL.md; lvtbuild/zoning.py (`zoning_status`, match report); cities/<city>/zoning/
- **Status now:** In force (with later additions: the zones holding 90% of recent units must be classified, start-year zoning).

### 2026-11-17 — Don't settle the prototype-sizing inconsistency now
- **Decided:** Declined the agent's proposed next step: settling whether the cost channel tests several prototypes and picks the best, and updating doc Step 2 ("smaller of density cap and envelope cap, as RAND does"). The user asked what to do next instead.
- **By:** user ("No. what should we do next?")
- **Alternatives considered:** Fix Step 2 now.
- **Why:** not stated.
- **Where it lives:** not located (design doc)
- **Status now:** Superseded. The issue was resolved later by `best_option` (most valuable feasible option) in lvtbuild/run.py.

### 2026-11-17 — Headline is units per year
- **Decided:** The headline number is extra housing units per year, not a stock of newly feasible units.
- **By:** user ("1. Units per year")
- **Alternatives considered:** Newly feasible units (a one-time stock).
- **Why:** A raw stock can exceed what the market can absorb, and people ask "how many homes a year?" (agent's framing).
- **Where it lives:** CLAUDE.md ("Headline is units per year"); lvtbuild/flow.py; lvtbuild/conversion.py
- **Status now:** In force. The method for getting the yearly number changed twice (see later entries).

### 2026-11-17 — Trial the zoning flow by hand on three cities
- **Decided:** Run zoning steps 1-7 on Denver, Pittsburgh and a smaller LVTShift city (South Bend was chosen) before writing model code. Outputs went to `zoning_trial/<city>/` (rules.csv, zone_codes.csv, notes.md).
- **By:** user approved agent proposal ("2. Let's do it")
- **Alternatives considered:** Go straight to building.
- **Why:** Zoning was the riskiest part, so find problems before writing code.
- **Where it lives:** cities/denver/zoning, cities/pittsburgh/zoning, cities/southbend/zoning; lessons in setup-zoning SKILL.md ("Lessons from the November 2026 trial")
- **Status now:** Done. These cities are now archived. The lessons still stand: the Atlas is unusable, code sites block bots, and table-aware PDF extraction is required.

### 2026-11-17 — Capitalization formula fixed
- **Decided:** The land price changes by θ × Δannual tax / r, not by θ × land value. This was fixed in the design doc's section 10.
- **By:** user ("meanwhile fix the capitalization formula in the doc")
- **Alternatives considered:** The doc's original form, under which θ = 0.5 halves every land price.
- **Why:** The original form greatly inflates the cost channel.
- **Where it lives:** CLAUDE.md "Capitalization"; lvtbuild/proforma.py `acquisition_cost`; assumptions.theta (0.5), cap_rate
- **Status now:** In force. It was later refined to "Δannual tax on the parcel as it stands".

### 2026-11-17 — Rents held at today's market level; pass-through is an outcome
- **Decided:** Rents in the pro forma stay at today's market level. Pass-through to renters happens after supply arrives and belongs in renter gains, not in feasibility. This was fixed in the design doc's section 4.
- **By:** user ("Fix pass-through")
- **Alternatives considered:** Rents that respond to the shift (the doc's original), which double counts.
- **Why:** Avoids counting the same effect twice.
- **Where it lives:** CLAUDE.md "Rents stay at today's market level"; lvtbuild/proforma.py
- **Status now:** In force.

### 2026-11-17 — Set up the LVTBuild repo (separate from LVTShift)
- **Decided:** Create LVTBuild at C:\Users\Dell\lvtbuild, laid out like LVTShift, with LVTShift as a read-only dependency. The user stopped the agent mid-setup ("wait wait wait") to confirm LVTShift was not being changed, then said to go ahead.
- **By:** user ("Yes, set it up"; "Are you changing the LVTShift repo?"; "ok go ahead with LVTBuild")
- **Alternatives considered:** Not stated.
- **Why:** LVTShift must not be modified.
- **Where it lives:** CLAUDE.md ("never modifies the LVTShift repo"); lvtbuild/lvtshift.py (`LVTSHIFT_PATH`, default ../lvtshift)
- **Status now:** In force.

### 2026-11-17 — Never modify LVTShift (standing rule)
- **Decided:** LVTShift is read-only. Its pre-existing uncommitted changes (Oct 30: cross_city.ipynb, cloud_utils.py, cities/hempstead/) are not the agent's and must not be touched.
- **By:** user ("Are you changing the LVTShift repo?") — the rule was confirmed, and the user approved proceeding on that basis
- **Alternatives considered:** Not stated.
- **Why:** Evident from the user's alarm.
- **Where it lives:** CLAUDE.md project overview
- **Status now:** In force.

### 2026-11-17 — Scaffold design: sliders, prototypes, fixed assumptions with sources
- **Decided:** The scaffold set these defaults:
  - The pro forma runs under current taxes and under the reform.
  - Four building types from doc section 10, each fitted to height, FAR, coverage, setback and density limits.
  - θ and the feasibility threshold are the sliders.
  - Every other input is a fixed assumption with its source in `assumptions.py`.
  - The cap rate r = 0.055 is a placeholder.
- **By:** agent default, not objected to
- **Alternatives considered:** Not stated.
- **Why:** Follows the design doc.
- **Where it lives:** lvtbuild/proforma.py, lvtbuild/prototypes.py, lvtbuild/assumptions.py
- **Status now:** Partly superseded:
  - The threshold is no longer a slider. The sliders are now θ, responsiveness and the land release scenario (CLAUDE.md "Three sliders").
  - There are now 5 prototypes (low-rise 2-story, walk-up 3-story, mid-rise 5-story, podium 7-story, high-rise 12-story).
  - Cities now set sourced Class A cap rates; 0.055 stays only as the default.

### 2026-11-17 — Rules-table numeric cells hold numbers only (most restrictive value)
- **Decided:** When the code gives conditional values (e.g. "10 (alley) / 20 (no alley)"), the numeric cell takes the most restrictive number and the full wording goes to `notes`. This was applied to 14 Denver rows.
- **By:** agent default, not objected to
- **Alternatives considered:** Text in numeric cells (Denver's table had failed validation that way).
- **Why:** `load_rules` validation needs numbers.
- **Where it lives:** CLAUDE.md "Zoning"; lvtbuild/zoning.py `load_rules`
- **Status now:** In force.

### 2026-11-17 — Git identity for this repo: GitHub username + account email, repo-local
- **Decided:** Set user.name `danielmstein68` and the user's Claude account email in this repo only, not globally.
- **By:** user ("Use my account email")
- **Alternatives considered:** A GitHub noreply address; global config set by the user.
- **Why:** Needed to commit. The agent warned that the email shows publicly if the repo goes public.
- **Where it lives:** .git/config (local)
- **Status now:** In force (unknown if changed since).

### 2026-11-17 — Commit and push the scaffold; create main as default branch
- **Decided:**
  - Commit the scaffold on `scaffold/initial` (5f30b67, "Scaffold LVTBuild: pro forma, prototypes, zoning setup").
  - Push to the private repo danielmstein68/LVTBuild.
  - Create `main` from the same commit and make it the GitHub default branch; future work branches off `main`.
- **By:** user ("Commit the working tree changes with a sensible message."; "Push it"; "Yes, create main")
- **Alternatives considered:** Leave `scaffold/initial` as default.
- **Why:** The usual branch/PR workflow.
- **Where it lives:** GitHub repo settings; git history
- **Status now:** In force (current work is on branch twin-cities; main is the main branch).

### 2026-11-20 — Start building the pipeline
- **Decided:** Begin building the `/lvt-build` pipeline. The agent created `feat/build-pipeline` and a research agent for sourced inputs. The user then paused it to ask what was happening.
- **By:** user ("ok lets build"; "wait what are you doing?")
- **Alternatives considered:** Settle units per year first; a different first city.
- **Why:** not stated
- **Where it lives:** git history (b28b418 "Build pipeline...")
- **Status now:** Done.

### 2026-11-20 — The tool is general, not built for one city (reiterated 2026-11-23)
- **Decided:**
  - LVTBuild must work across cities: a user picks a city and the agent sets it up, like LVTShift's `/lvt-city`.
  - Nothing in `lvtbuild/` names a city. Per-city data lives in `cities/<city>/` (config.yaml, notebook, zoning).
  - South Bend was only a first test city.
- **By:** user ("We're not building for south bend in particular?"; 11-23: "the goal isn't to set up for cities its to make a tool that works ACROSS cities so a user can select")
- **Alternatives considered:** The agent asked whether "select" meant (a) type any city and the agent builds it, or (b) pick from a pre-run list in a front end. The user did not answer.
- **Why:** Same model as LVTShift.
- **Where it lives:** CLAUDE.md "Pipeline"; .claude/skills/build-city/SKILL.md; lvtbuild/config.py
- **Status now:** Partly superseded by the 2026-12-07 Twin Cities scope. Only Minneapolis and St. Paul are maintained, and shared code may be Minnesota-specific. The rule "no one-city special cases or tuning in shared code" remains in force.

### 2026-11-20 — Plan and build the whole pipeline
- **Decided:** Make and execute a plan for the full pipeline: parcel loading, zoning join, underbuilt screen, pro forma on every candidate, units per year, outputs and charts, and the `/lvt-build` skill.
- **By:** user ("Let's make a plan to build the whole thing")
- **Alternatives considered:** Continue with piecemeal parts.
- **Why:** At that point only the pieces existed, and nothing could produce a city number.
- **Where it lives:** lvtbuild/run.py, screen.py, parcels.py, report.py; .claude/skills/build-city/SKILL.md
- **Status now:** In force (much revised since).

### 2026-11-20 — Units/year conversion: spread over build-out + evidence cap
- **Decided:** Newly feasible stock is spread over a 10-year build-out period, then capped by the largest effect seen in Pennsylvania split-rate cities, scaled to the city's housing stock.
- **By:** user approved agent proposal (chose "Spread + evidence cap (Recommended)")
- **Alternatives considered:** Spread with no cap; evidence only (scale the PA effect by the tax shift, with the pro forma only choosing where).
- **Why:** Without a cap, large cities show implausible numbers.
- **Where it lives:** lvtbuild/flow.py
- **Status now:** Superseded. The 10-year spread was replaced by the proportional method on 2026-11-24, then by the conversion curve (commit 7fb8852, lvtbuild/conversion.py). The evidence cap remains in force.

### 2026-11-20 — Acquisition cost = land + existing building + demolition
- **Decided:** A developer pays assessed land value plus the existing building's value plus demolition, not land only as RAND did.
- **By:** user approved agent proposal (chose "Land + existing building (Recommended)")
- **Alternatives considered:** Land only (RAND).
- **Why:** Avoids counting projects that need a working building bought for the price of its dirt. More conservative.
- **Where it lives:** lvtbuild/proforma.py `acquisition_cost`; CLAUDE.md "Capitalization"
- **Status now:** In force.

### 2026-11-20 — Parcel data re-fetched inside LVTBuild
- **Decided:**
  - Each city notebook reuses LVTShift's data-loading steps and lvt functions to pull parcels itself, adding lot area, year built and zoning.
  - LVTShift's export is not extended.
- **By:** user approved agent proposal (chose "Re-fetch in LVTBuild (Recommended)")
- **Alternatives considered:** Extend LVTShift's `save_standard_export` (needs a change to the other repo).
- **Why:** LVTShift stays untouched.
- **Where it lives:** cities/<city>/model.ipynb; lvtbuild/parcels.py; lvtbuild/lvtshift.py; CLAUDE.md "Pipeline"
- **Status now:** In force. Twin Cities now also use Met Council regional parcels.

### 2026-11-20 — Test cities: decide after coding
- **Decided:** Defer choosing test cities until the code is written.
- **By:** user ("After we code we can talk about testing")
- **Alternatives considered:** All three trial cities from the start (recommended); South Bend first.
- **Why:** not stated
- **Where it lives:** not located
- **Status now:** Superseded by the 10-city backtest (11-23) and later the Twin Cities scope.

### 2026-11-20 — Re-ask questions that went unanswered (working style)
- **Decided:** When the user's multiple-choice answers leave something open, or the agent stops with "no response requested", re-ask the open questions rather than stall.
- **By:** user ("REASK THE QUESTION?")
- **Alternatives considered:** —
- **Why:** The agent had ended its turn without asking the follow-up questions.
- **Where it lives:** not located (working style)
- **Status now:** In force as a working preference (unknown).

### 2026-11-20 — Evidence cap: 5 points per decade at 4:1, scaled by (ratio−1)/3
- **Decided:**
  - Cap extra unit growth at the average split-rate city's effect (Banzhaf & Lavery 2008 WP, about 5 pp per decade at about 4:1), scaled by (ratio−1)/3.
  - cap = effect/100 × existing units / 10 per year.
- **By:** user approved agent proposal (chose "5 pts at 4:1, ratio-scaled (Recommended)")
- **Alternatives considered:** The ratio-model point estimate, 0.63 × (ratio−1) (about 1.9 at 4:1), which would bind almost everywhere; 10 pp flat.
- **Why:** A real ceiling, well above the best estimate, so the pro forma still matters.
- **Where it lives:** lvtbuild/assumptions.py `split_rate_effect_pp_per_decade = 5.0`, `split_rate_reference_ratio = 4.0`; lvtbuild/flow.py
- **Status now:** In force.

### 2026-11-20 — Base hard costs: don't adopt RLB high/low mapping; find better first
- **Decided:** Rejected the RLB Q2 2026 mapping ($225 wood / $320 podium / $420 concrete) as the free default until a source pricing each type separately was sought.
- **By:** user (chose "Find better first")
- **Alternatives considered:** Use the RLB mapping as is.
- **Why:** Mapping RLB's low and high ends to building types was a judgment call.
- **Where it lives:** data/defaults/base_costs_research.md
- **Status now:** Superseded by the next entry.

### 2026-11-20 — Base hard costs $225 / $260 / $325 per gross sq ft
- **Decided:**
  - Wood frame $225 (RLB national median, low end).
  - Podium $260 (= 225 × 1.15).
  - Concrete $325 (= 225 × 1.44).
  - The ratios are medians from same-estimator coastal city studies (SF, Portland, Boston, Alameda, San Diego).
- **By:** user ("Use these")
- **Alternatives considered:** RLB $225/$320/$420.
- **Why:** The RLB high end likely includes luxury finishes, which would make tall buildings look 25-30% too costly. No free Midwest study was found.
- **Where it lives:** data/defaults/base_costs.csv; data/defaults/base_costs_research.md
- **Status now:** Still the national default file. For the Twin Cities it is superseded by local hard costs (cities/minneapolis/config.yaml `cost_file: data/twin_cities/base_costs.csv`, 2024 Minneapolis study, adopted 2026-12-08).

### 2026-11-20 — Pipeline defaults built in on purpose (simplifications)
- **Decided:** The first full pipeline shipped with these choices:
  - Taxes include state caps and levies outside caps (Indiana-style).
  - Headline range is ±15% on hard costs.
  - The land release channel reports descriptive facts only, with no unit count.
  - Demolition cost is $0 until sourced.
  - Parking is not deducted from the footprint.
  - Lots without dimensions are treated as squares.
  - Only by-right zones get projects; conditional zones are skipped.
- **By:** agent default, not objected to
- **Alternatives considered:** The agent said a switch to include conditional zones would be easy.
- **Why:** Earlier design talk (land release has little evidence; caps were noticed in South Bend's 10× tax rate issue).
- **Where it lives:** lvtbuild/taxes.py; assumptions `cost_band = 0.15`, `demolition_cost = 0.0`; lvtbuild/land_release.py; lvtbuild/screen.py
- **Status now:**
  - Caps and levies: in force (CLAUDE.md "Taxes include caps").
  - Cost band 0.15: in force.
  - Demolition $0: in force (still an unsourced placeholder).
  - Square lots: superseded by real lot shapes (commit d116d27).
  - Land release: still reported separately as its own channel (CLAUDE.md "Two channels"); unit-model status unknown.
  - Conditional zones: unknown.

### 2026-11-20 — Check each city's full effective tax rate, including caps
- **Decided:** The pipeline must verify each city's effective tax rate, including caps like Indiana's 1/2/3%, and not copy LVTShift's number. This was triggered by South Bend's LVTShift rate looking 10× too low.
- **By:** agent default, not objected to
- **Alternatives considered:** —
- **Why:** The tax line is how the shift changes feasibility.
- **Where it lives:** CLAUDE.md "Taxes include caps"; lvtbuild/taxes.py
- **Status now:** In force.

### 2026-11-23 — Add parking minimums and neighborhood rents before the first real run
- **Decided:**
  - Parking: spaces = zone minimum × units, rounded up, at $33,300 per structured space (WGI 2026), added to total development cost in both runs.
  - Neighborhood rents: city new-build rent × (block-group ACS median / city median), clipped to 0.7-1.5×, falling back to the city rent, with a `rent_source` column.
  - This needs a Census API key in .env.
- **By:** user approved agent proposal ("do parking and neighborhood rents")
- **Alternatives considered:** Run a real city first. Demolition, conditional zones and "best project" were deferred.
- **Why:** The design doc named parking as a top driver, and rent decides where projects pencil.
- **Where it lives:** assumptions `parking_cost_per_space = 33_300`; lvtbuild/prototypes.py `with_parking`; lvtbuild/rents.py `parcel_rents`, `fetch_block_group_rents`
- **Status now:** Parking is in force (surface parking added 11-23). Block-group rents are superseded by ZIP ZORI rents (11-24) and kept only as a fallback; their bounds changed to 0.9-1.25.

### 2026-11-23 — Validate by backtesting against recent building (validation option 1)
- **Decided:**
  - Start validation with option 1: check whether the model finds as feasible the parcels that actually got apartments, and compare feasible stock with actual building pace (Census BPS / year built).
  - Run it on about 10 sensible cities ("do it on a few (10) cities that make sense", per the session summary).
- **By:** user ("let's start with 1")
- **Alternatives considered:**
  - 2. Sensitivity of the answer to each input.
  - 3. Repeal scenario in PA split-rate cities.
  - 4. Ask local developers.
  - 5. Cross-city consistency.
- **Why:** The agent recommended starting with 1 and 2.
- **Where it lives:** lvtbuild/backtest.py; lvtbuild/history.py; cities/<city>/backtest_notes.md
- **Status now:** The backtest machinery is in force. The 10-city set is archived except Minneapolis and St. Paul.

### 2026-11-23 — Replace Pittsburgh in the backtest set
- **Decided:** Swap a replacement city in for Pittsburgh right away. The context suggests St. Paul, which appears in results from then on.
- **By:** user ("swap in a replacement for Pittsburgh now")
- **Alternatives considered:** not stated
- **Why:** Not stated; Pittsburgh's run was evidently stuck or failing.
- **Where it lives:** cities/st_paul
- **Status now:** St. Paul is one of the two maintained cities; Pittsburgh is archived.

### 2026-11-23 — Start the round-1 fix list; tuning/held-out split
- **Decided:** Approved the 10-item fix list from the first backtest:
  1. Check opex.
  2. Assess new buildings at a fraction of cost, and model abatements and exemptions.
  3. Pick the most profitable building type, not the tallest, and add a 2-3 story type under 30 ft.
  4. Fix the density-cap bug.
  5. Price surface parking for low-rise buildings.
  6. Use market-rate new-build rents, with no scaling below the city level.
  7. Make costs vary by region beyond wages.
  8. Make tax caps and rates depend on property type.
  9. Backtest fixes: merge multi-parcel projects; exclude hotels, nursing homes and public housing; handle $0-land sites; flag subsidized projects.
  10. Small fixes.
  
  Fixes were to be made on 5 tuning cities (Denver, Minneapolis, Phoenix, Tulsa, South Bend) and checked on 5 held-out cities.
- **By:** user approved agent proposal ("Start fixes")
- **Alternatives considered:** not stated
- **Why:** The pro forma was too pessimistic everywhere and buildings were 1.2-4.9× too big. The split guards against tuning.
- **Where it lives:** lvtbuild/run.py (`best_option`, calibrate), lvtbuild/prototypes.py, lvtbuild/taxes.py (class caps), lvtbuild/history.py (merge_projects, exclusions)
- **Status now:** Mostly in force. Regional cost via the HUD index is superseded for the Twin Cities by local costs.

### 2026-11-23 — Apply all fix-round research values
- **Decided:** Adopted every recommendation in data/defaults/fix_round_research.md:
  - opex_share 0.27 of rent-only EGI, excluding property tax (NAA), replacing RAND's 35%.
  - other_income_share 0.06 of GPR (NAA, low end).
  - Regional cost index: HUD 2024 TDC/HCC limits (walk-up index for walk-ups, elevator index for elevator buildings), replacing wage scaling.
  - Surface parking $10,000 per space and 330 sq ft per space (VTPI).
  - New-build rent = city ZORI × 1.10 (Census SOMA / ZORI).
  - Threshold = local cap rate + 1.0 pp (`roc_spread`).
- **By:** user ("Apply all")
- **Alternatives considered:** Deciding each value separately.
- **Why:** Sourced values to fix the 2-4 pp pessimism.
- **Where it lives:** lvtbuild/assumptions.py (opex_share, other_income_share, surface_parking_*, roc_spread); data/defaults/hud_cost_index.csv; city config `rent_per_unit_month`, `cost_index`, `cost_index_elevator`
- **Status now:** In force, except the HUD cost index, which the Twin Cities no longer use (local cost_file; the Minneapolis config notes "Was the HUD 2024 ratio 1.171"). The ZORI × 1.10 rent is now further scaled by per-city rent calibration.

### 2026-11-23 — Walk-up base cost ≈ $190 (HUD walk-up/elevator ratio)
- **Decided:** Walk-ups (2-3 stories, no elevator) cost $225 × 0.846 ≈ $190 per gross sq ft.
- **By:** user approved agent proposal (chose "HUD ratio: ~$190 (Recommended)")
- **Alternatives considered:** HUD's absolute level, about $145; keep $225.
- **Why:** Sourced, keeps the base level, and adds only the structural difference. Conservative.
- **Where it lives:** data/defaults/base_costs.csv ("wood walk-up,190")
- **Status now:** In force as the national default. The Twin Cities use the local cost file.

### 2026-11-23 — Neighborhood rent floor raised from 0.7× to 0.9×
- **Decided:** The lower bound on block-group rent scaling is 0.9×.
- **By:** user approved agent proposal (chose "0.9× (Recommended)")
- **Alternatives considered:** 1.0× (scale up only); keep 0.7×.
- **Why:** New buildings in cheaper areas still rent near new-build levels. 4 of 5 tuning cities flagged this.
- **Where it lives:** assumptions `rent_index_bounds = (0.9, 1.25)`
- **Status now:** In force, but only for the block-group fallback. ZIP rents use `zip_rent_index_bounds = (0.75, 1.5)`.

### 2026-11-23 — Use Class A / new-construction cap rates
- **Decided:** Each city uses its metro's Class A or new-construction multifamily cap rate, not the all-class average. The threshold is this rate + 1 pp.
- **By:** user approved agent proposal (chose "Class A / new construction (Recommended)")
- **Alternatives considered:** Keep the all-class average (6-6.75%).
- **Why:** This matches what a new building is worth. It lowered thresholds 0.5-1 pp in Sunbelt and Midwest cities.
- **Where it lives:** assumptions `cap_rate` docstring; cities/<city>/config.yaml `cap_rate` (Minneapolis 0.0475, Northmarq Q2 2026, low end of Class A); build-city SKILL.md cap-rate rule
- **Status now:** In force (the Minneapolis value is still marked UNREVIEWED).

### 2026-11-24 — Freeze the model and run all cities (held-out test)
- **Decided:** Freeze the code after the tuning round and run all ten cities, including the five held-out ones.
- **By:** user ("Freeze and run all")
- **Alternatives considered:** Keep tuning.
- **Why:** Test out of sample, against tuning.
- **Where it lives:** git commit b28b418 ("frozen model"); .claude/agent-briefs/final-run-city.md
- **Status now:** Done (historical). The project-merge limit, where equal splits across parcels count once, was recorded as a known limit (agent default).

### 2026-11-24 — Post-freeze fix round (proportional headline, size cap, bug fixes)
- **Decided:** Approved the ranked post-freeze list:
  1. Headline = city's actual building pace × (newly feasible net ÷ feasible-today net), keeping the evidence cap as a ceiling. This replaced the 10-year build-out guess.
  2. Limit project size to the largest real recent project in the city (225-784 units).
  3. Bug fixes:
     - Assessed-to-cost ratio measured per merged project.
     - Units reported net of demolished homes.
     - Subsidized sites, hotels and nursing homes kept out of candidates.
  4. Rent bounds.
  5. Fill zoning gaps (PUDs, downtown codes).
- **By:** user approved agent proposal ("Start fixes")
- **Alternatives considered:** Keep the stock/10-year spread.
- **Why:** Feasible stock swung from 2 years to 1,200 years of building. The proportional ratio cancels stock inflation.
- **Where it lives:** lvtbuild/flow.py; lvtbuild/run.py `calibrate` (max_project_units = size cap, assessed_to_cost); lvtbuild/history.py; run.py net of existing_units
- **Status now:**
  - Proportional method: superseded by the conversion curve (lvtbuild/conversion.py, commit 7fb8852).
  - Size cap, net units and screening exclusions: in force (CLAUDE.md "largest project (a size cap)", "net of homes replaced").
  - Zoning-gap work: in force as the planned-development estimate (commit 35ea97d).

### 2026-11-24 — Neighborhood rent ceiling lowered from 1.5× to 1.25×
- **Decided:** The upper bound on block-group rent scaling is 1.25×.
- **By:** user approved agent proposal (chose "1.25× (Recommended)")
- **Alternatives considered:** Keep 1.5×; 1.0× (no premium).
- **Why:** The city figure is already a new-build rent (ZORI × 1.10). At 1.5×, 68% of St. Paul's newly feasible parcels sat at the ceiling, and UVA student rents drove Charlottesville.
- **Where it lives:** assumptions `rent_index_bounds = (0.9, 1.25)`
- **Status now:** In force for the block-group fallback only; superseded as the main rent method by ZIP ZORI.

### 2026-11-24 — Replace Census block-group rent scaling with Zillow ZIP ZORI
- **Decided:**
  - Neighborhood rent = city new-build rent × (ZIP ZORI ÷ city average ZORI), clipped to 0.75-1.5 (bounds were an agent default).
  - Block-group rents stay as a fallback.
  - Follow-ups listed: one conversion rate at base cost for all cases, a stability floor for small stocks, assessed ratio by building type, small fixes, then validate on new cities.
- **By:** user approved agent proposal ("Yes, fix rents")
- **Alternatives considered:** Adjusting the block-group ceiling further (the agent judged that no ceiling fixes it).
- **Why:** Census medians of existing rents are the wrong signal for new-building rents. ZORI uses asking rents on listed units.
- **Where it lives:** lvtbuild/rents.py (`fetch_zip_rents`, `ZipRents`, `parse_zori`); assumptions `zip_rent_index_bounds = (0.75, 1.5)`; run_city / backtest `zip_rents=`
- **Status now:** In force (CLAUDE.md "Neighborhood variation comes from Zillow ZIP-code rents").

### 2026-11-24 — Calibrate each city's rent level from its own recent building
- **Decided:**
  - Scale each city's new-build rent so its recent market-rate projects, re-run as vacant lots at base cost under today's taxes, reach the threshold.
  - Agent defaults:
    - The calibration share is 0.5, so the median project is at the margin.
    - At least 5 projects are needed.
    - The factor is bounded at 0.5-2.0, with a flag when a bound is hit.
  - The calibrated factor is printed next to Zillow's rent.
  - The reform's effect still comes from the tax change alone.
- **By:** user approved agent proposal ("Yes, calibrate rents")
- **Alternatives considered:** Leave rents at ZORI × 1.10, under which four cities (St. Paul, Tulsa, Cincinnati, South Bend) found nothing feasible though they build every year.
- **Why:** The rent level, not its spread across neighborhoods, was off: 0.89-1.68× needed. Calibration makes errors in rent, cost and cap rate cancel at today's margin. The trade-off is that subsidy-dependent cities get rents set too high, so the calibrated rent is shown next to Zillow's.
- **Where it lives:** lvtbuild/run.py `calibrate_city`; assumptions `rent_calibration_share = 0.5`, `rent_calibration_min_projects = 5`, `rent_factor_bounds = (0.5, 2.0)`
- **Status now:** In force (CLAUDE.md: "rent level ... scaled so half of recent market-rate projects, re-run as vacant lots, pencil today"; "the calibrated factor is always reported next to Zillow's rent").

## Period 2: 2026-11-30 to 2026-12-01 (conversion curve, backtests, coverage)

Source: chunk2_nov27-dec4.md (84 user messages, 2026-11-30 to 2026-12-01; no user messages in the digest fall on Nov 27-29 or Dec 2-4).
Status checked against C:\Users\Dell\lvtbuild on branch `twin-cities` (HEAD 9caac72), 2026-12-11. Cities other than minneapolis, st_paul and metro are archived since the 2026-12-07 Twin Cities pivot.

---

### 2026-11-30 — Calibrate rent level exactly so half of recent projects pencil
- **Decided:** `run.calibrate_city` / `measure_rent_factor` solve directly for the smallest rent factor at which 50% of recent market-rate projects (re-run as vacant lots) pencil (return is linear in rent). New assumptions: target share 0.5, at least 5 projects (`rent_calibration_min_projects`), factor bounds (0.5, 2.0) (`rent_factor_bounds`). Optional sourced `market.rent_factor` config override. Summary prints factor next to Zillow rent and warns when far from 1; `backtest.json` records it. The old "share of recent sites feasible" backtest metric is no longer treated as a real test (it is ~50% by construction).
- **By:** agent default, not objected to (continuation of the user's earlier "fix rents, then calibrate rents" request; user moved straight on to "Fix Spokane zoning").
- **Alternatives considered:** not shown in this chunk.
- **Why:** Zillow's all-rentals ZORI sits below new-build rents in cheaper markets; calibration makes today's margin match revealed building.
- **Where it lives:** `lvtbuild/run.py` (`calibrate_city`, `measure_rent_factor`), `lvtbuild/assumptions.py` (`rent_calibration_min_projects`, `rent_factor_bounds`), `lvtbuild/config.py` (`rent_factor`), `lvtbuild/report.py`.
- **Status now:** in force (also stated in CLAUDE.md design rules).

### 2026-11-30 — Fix Spokane zoning: density limit applying only above a lot size
- **Decided:** New optional zoning column `density_applies_above_sqft` (density limits apply only on lots larger than the given size). Spokane R1 set to 10/acre and R2 to 20/acre above 87,120 sq ft (2 acres), per SMC 17C.111.205/.210 as amended by Ord. C36810. Zoning skill documents the column. Three smaller Spokane limits (critical-area exclusion, 2,450 sq ft footprint on small lots, 250 sq ft outdoor space per unit) left unmodeled.
- **By:** user: "Fix Spokane zoning" (picked from an agent-offered option).
- **Alternatives considered:** other open items listed (Fort Collins limits, Phoenix/Cincinnati cap rates, assessed ratio by type, new cities).
- **Why:** 275 large R1 lots were being counted at up to 420 units each (~65,000 units).
- **Where it lives:** `lvtbuild/prototypes.py` (`_num(rules, "density_applies_above_sqft")`), `lvtbuild/zoning.py`, setup-zoning skill; `cities/spokane/zoning/`.
- **Status now:** column in force in shared code; Spokane rules archived. The user afterwards objected to the city-specific focus of this work (see below).

### 2026-11-30 — Keep a to-do list doc of things to consider after the build
- **Decided:** Create `docs/TODO.md`; first item: land release channel has no unit number and is never added to the cost channel.
- **By:** user: "make a todo list doc for things to consider after we build. This is one of them."
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** `docs/TODO.md`.
- **Status now:** in force (file exists and is maintained).

### 2026-11-30 — Spokane "recent upzoning vs. pre-upzoning pace" issue: accept, don't change method now
- **Decided:** Accept the explanation (pace from 2016-2025 predates 2024 R1 upzoning); record it in Spokane's `backtest_notes.md` rather than change the method; the question of which reading is right is to be answered by accuracy testing.
- **By:** user: "Ok" (after quoting both readings: "21 is about right" / "21 is too low").
- **Alternatives considered:** (1) the slow real pace is right; (2) pace too low, headline grows proportionally; agent suggestion to flag recently upzoned cities.
- **Why:** cannot know the future pace.
- **Where it lives:** `cities/spokane/backtest_notes.md`; general flag later built as idle-capacity warning (`report.idle_capacity_share`).
- **Status now:** superseded (proportional headline replaced by conversion curve; Spokane archived).

### 2026-11-30 — Add accuracy testing as a topic once the baseline is done
- **Decided:** After the baseline model is finished, discuss how to test accuracy (e.g., the Spokane question). Added to `docs/TODO.md` and saved as a memory note.
- **By:** user: "Once we finish writing the baseline model we need to talk about how we can test for acuracy... Add to to do list"
- **Alternatives considered:** agent seeded four ideas: untuned cities, before/after zoning or tax changes, Pennsylvania split-rate history, calibrate on older years and predict recent ones.
- **Why:** to answer questions like Spokane's.
- **Where it lives:** `docs/TODO.md` ("Testing accuracy"); memory `accuracy-testing-discussion.md`.
- **Status now:** timing superseded the same day (accuracy testing moved ahead of baseline completion, see below); TODO section still exists.

### 2026-11-30 — Rule: build the tool, not city results
- **Decided:** Stop focusing on individual city results. Test cities are only evidence about the tool; problems are fixed in shared code, skills or defaults, never by tuning or patching one city; report patterns across cities, not per-city tables. TODO rewritten so every item is a change to the tool. Agent saved a memory note to this effect.
- **By:** user: "Wait stoppp" then "I literally keep trying to tell you we are not looking at building results for specific cities"; follow-up "Why do you keep getting this wrong?"
- **Alternatives considered:** none; Spokane-only edits offered for reversion (user didn't answer; they were kept).
- **Why:** LVTBuild must work for any city a user picks.
- **Where it lives:** was CLAUDE.md design rule; memory note.
- **Status now:** partly superseded by the 2026-12-07 Twin Cities scope: the headline is now about Minneapolis and St. Paul specifically. The core "fix in shared code/defaults so it applies to both, never by tuning one city's numbers" survives in CLAUDE.md's "Twin Cities only" rule.

### 2026-11-30 — Put the "build the tool" rule in CLAUDE.md as the first design rule
- **Decided:** Add to CLAUDE.md: "Build the tool, not city results. LVTBuild must work for any city a user picks. Test cities are evidence about the tool: fix problems in shared code, skills or defaults, never by tuning or patching one city, and report patterns across cities rather than per-city results."
- **By:** user: "Yes add it"
- **Alternatives considered:** memory note only.
- **Why:** CLAUDE.md loads every session; the instruction had weakened after context compression.
- **Where it lives:** CLAUDE.md (no longer present verbatim).
- **Status now:** superseded by the "Twin Cities only, Minnesota-specific is fine" rule in CLAUDE.md (2026-12-07), which keeps the no-one-city-tuning part.

### 2026-11-30 — To-do item: unit estimate for the land release channel (verbatim)
- **Decided:** Add the user's text verbatim: land release is descriptive only (no empirical anchor for how fast squeezed owners sell or build); never added to the cost channel; open question whether split-rate evidence exists; any estimate must stay a separate number with its own range, not folded into units per year.
- **By:** user: "Add this to to do list"
- **Alternatives considered:** none.
- **Why:** stated in the item: no empirical anchor yet.
- **Where it lives:** `docs/TODO.md` line 13 ("Finish the baseline model"); `lvtbuild/land_release.py`.
- **Status now:** in force; still open (unchecked).

### 2026-11-30 — Move accuracy testing ahead; reject "false alarms" scoring
- **Decided:** Run a real accuracy test now instead of after the baseline. For the time backtest, feasible does not mean built, so a feasible parcel left unbuilt is not a miss. Score with three questions: Q1 share of 2020/21-2025 projects on parcels called feasible at start; Q2 build rate on feasible vs. infeasible parcels; Q3 whether feasible parcels convert at the same rate across kinds (recently allowed zones vs. long-allowed, house vs. vacant, barely vs. comfortably penciling).
- **By:** user: "Wait I don't think this makes much sense? Bc feasible=/=units built?" then "ok sure I like this test"
- **Alternatives considered:** before/after upzoning test (agent's first pick), pro forma vs. real project budgets, Pennsylvania history, new frozen-model cities, sensitivity.
- **Why:** headline swung ~2x with each reasonable modeling choice; without a test every fix is a judgment call.
- **Where it lives:** `lvtbuild/timetest.py` (q1/q2/q3), `docs/TODO.md` "Testing accuracy".
- **Status now:** time test code in force; its role as the source of the slope is superseded by the metro-wide panel fit (`lvtbuild/metro.py`).

### 2026-11-30 — Build the time backtest
- **Decided:** Build it. Implemented as `lvtbuild/timetest.py` with hand-checked tests, step 7 in the build-city skill, a city loader script (first Minneapolis, 2021 roll vs. 2021-2025 building).
- **By:** user: "Yes, build it"
- **Alternatives considered:** none.
- **Why:** see above.
- **Where it lives:** `lvtbuild/timetest.py`; `.claude/skills/build-city/SKILL.md` (time test section); `cities/*/time_test.py`.
- **Status now:** in force as a tool; slope now from metro fit.

### 2026-11-30 — Time test must be general, not a Minneapolis exercise
- **Decided:** The backtest is a shared tool usable in any city; Minneapolis is only the first data case.
- **By:** user: "why minneapolis? this is supposed to work for any city"
- **Alternatives considered:** not shown.
- **Why:** tool generality.
- **Where it lives:** `lvtbuild/timetest.py` (shared), per-city `time_test.py` scripts.
- **Status now:** superseded in emphasis by Twin Cities scope; shared code remains.

### 2026-11-30 — Event tests (abatement changes, upzonings) deferred; treated as method tests
- **Decided:** Tests that only exist where a city had an abatement change or upzoning are to be done later, run once on whatever cities have the data, as tests of the shared method. Per-city checks are calibration diagnostics, coverage and sensitivity.
- **By:** user: "This we can test later but wont exist for every city? Same with 2." (agent's reframing not objected to)
- **Alternatives considered:** Philadelphia 2022 abatement cut; upzonings; Pennsylvania history.
- **Why:** not every city has such events; mechanism is the same code everywhere.
- **Where it lives:** `docs/TODO.md` line 34 ("Event tests of the size of the effect").
- **Status now:** still open on TODO.

### 2026-11-30 — Replace feasible yes/no with a conversion curve
- **Decided:** Each parcel gets a yearly chance of being built that rises with its margin over the threshold; level set so chances sum to the city's actual pace; headline = sum of units x (chance under reform - chance today), capped by the evidence cap; flow.py keeps only the cap.
- **By:** user: "Ok let's talk about how to do this" then "Ok sounds good. Build this out"
- **Alternatives considered:** the old proportional headline (pace x newly feasible / feasible today).
- **Why:** Minneapolis backtest: feasibility is a gradient; barely-feasible parcels converted at 0.70x; proportional headline overstated.
- **Where it lives:** `lvtbuild/conversion.py`, `run_city` in `lvtbuild/run.py`, `lvtbuild/flow.py`.
- **Status now:** in force (CLAUDE.md "Headline is units per year from a conversion curve").

### 2026-11-30 — Threshold slider replaced by a responsiveness slider
- **Decided:** Drop the feasibility-threshold slider (it only shifts every margin, which the level absorbs); add "responsiveness" that multiplies the slope. Keeps the three-slider limit.
- **By:** user: "1. Ok sounds good"
- **Alternatives considered:** drop it outright.
- **Why:** threshold slider would do nothing under the curve.
- **Where it lives:** `lvtbuild/assumptions.py` (`responsiveness`), `lvtbuild/config.py` (`ALLOWED_SLIDERS = {"theta", "responsiveness"}`), `run.py` line ~447.
- **Status now:** in force.

### 2026-11-30 — Weight the curve fit by units
- **Decided:** Fit the curve weighting by units, not parcels.
- **By:** user: "3. by units"
- **Alternatives considered:** weight by parcels (steadier with few big projects).
- **Why:** matches the headline being in units.
- **Where it lives:** earlier `conversion.py` fit.
- **Status now:** superseded the same day by the per-parcel fit (see "Switch the curve...").

### 2026-11-30 — Blend a city's own slope with the shared slope by precision
- **Decided:** Shared slope pooled across cities' time backtests; where a city has its own estimate (optional config `conversion_slope` + `conversion_slope_se`), use a precision-weighted blend; summary reports weight on the city's own data.
- **By:** user asked "Expound? Is there any case where the cities own is available", then "Ok sounds good. Build this out"
- **Alternatives considered:** shared only; city's own only.
- **Why:** own slopes exist for a minority of cities and are noisy; standard partial pooling.
- **Where it lives:** `conversion.blend_slope`, `conversion.blended_se`; `config.py` lines 79-80, 137-141; `run.py` 442-446.
- **Status now:** in force; the shared value now comes from the metro-wide fit rather than a pool of city backtests.

### 2026-11-30 — Include slope uncertainty in the headline range
- **Decided:** Range covers hard costs +/-15% plus the slope +/-1 standard error (floored at 0); curve line shows slope with s.e.
- **By:** user: "Yes, add it"
- **Alternatives considered:** cost range only.
- **Why:** slope s.e. (~2/3 of its value) was the biggest uncertainty, larger than the cost range.
- **Where it lives:** `lvtbuild/run.py` (~line 490, `max(0.0, slope + sign * slope_se)`), `lvtbuild/report.py`.
- **Status now:** in force.

### 2026-11-30 — Find more older rolls; pool slopes across cities
- **Decided:** Run time tests in more cities with older rolls (seven `time_test.py` scripts); pool slopes with random effects (DerSimonian-Laird); time test sets aside projects already under construction at start (>=50% of today's building value), counts each project once, requires >=10 projects to fit a slope; helper builds an earlier roll from older values only. Result: 4-city pool 0.26 +/- 0.42 (margin-only).
- **By:** user: "Yes, find more rolls"
- **Alternatives considered:** none shown.
- **Why:** narrow the slope's uncertainty; check whether a common slope exists.
- **Where it lives:** `conversion.pool_slopes`, `conversion.pool_from_time_tests`; `timetest.UNDER_CONSTRUCTION_SHARE = 0.5`; `cities/*/time_test.py`.
- **Status now:** pooling code still present; superseded as the source of shared values by the metro fit.

### 2026-11-30 — Limit pytest collection to tests/
- **Decided:** Add `pytest.ini` with `testpaths = tests`.
- **By:** agent default, not objected to.
- **Alternatives considered:** none.
- **Why:** not stated (city scripts were being collected).
- **Where it lives:** `pytest.ini`.
- **Status now:** in force.

### 2026-11-30 — Investigate why city slopes disagree
- **Decided:** Investigate (data artifact from unmodeled zones vs. real market differences).
- **By:** user: "Yes, investigate"
- **Alternatives considered:** fix zoning coverage first.
- **Why:** Denver flat slope vs. St. Paul strong slope.
- **Where it lives:** finding led to next decision.
- **Status now:** done.

### 2026-11-30 — Briefing and visuals for the boss check-in
- **Decided:** Prepare check-in notes; make a visual of the current process, then "a bit more in depth"; visualize current accuracy (done in a fork).
- **By:** user: "I wanna prepare for my check in with da boss" / "Make a visual of the current process" / "make it a bit more in depth" / "Visualize something about our current acuracy"
- **Alternatives considered:** agent offered shareable page or one-page doc.
- **Why:** meeting prep.
- **Where it lives:** inline widgets / fork session; not in repo.
- **Status now:** superseded by later decks.

### 2026-11-30 — Switch the curve to a per-parcel fit with vacant-lot and size terms
- **Decided:** chance = exp(level + slope x margin + vacant_coef x vacant + size_coef x log(units)), fitted per parcel (chance per parcel, errors clustered by project), replacing the unit-weighted margin-only fit; headline still in units. The reform moves only the margin.
- **By:** user: "Yes, switch it"
- **Alternatives considered:** margin only weighted by units (0.26), margin only per parcel (0.65), margin + vacant (0.41), margin + vacant + size (0.10, spread down ~40%).
- **Why:** vacancy and lot size strongly predict building and are correlated with margin; margin-only curve confounded them; unit weighting let a few big lots drive the result.
- **Where it lives:** `lvtbuild/conversion.py`; `assumptions.conversion_vacant`, `conversion_log_size`.
- **Status now:** in force, extended later with a land value per sq ft term (`conversion_log_land_psf`) and refit on the metro panel.

### 2026-11-30 — Exclude time tests whose zoning changed after the start year (rule-based)
- **Decided:** Leave out any time test where the city's zoning changed substantially after the start year and the test used today's map; rule lives in the tool; build-city skill tells the agent to record zoning changes. Pool exclusions listed with reasons.
- **By:** user picked "Rule-based exclusion (Recommended)"
- **Alternatives considered:** keep all four cities (0.06 +/- 0.20, headlines ~1/5).
- **Why:** Spokane's test applied today's zoning to a 2021 roll after a 2022-24 upzoning, biasing slope down.
- **Where it lives:** `TimeTest.zoning_changed`; `conversion.pool_from_time_tests` left_out reasons.
- **Status now:** code in force; pool superseded by metro fit.

### 2026-11-30 — Apply the rezoning exclusion by zone, not whole city
- **Decided:** Time tests leave out only parcels in zones whose rules changed after the start year (`zones_changed`, shell-style patterns); whole-city flag when rezoning touched most of it. Pool also skips cities with <10 built projects.
- **By:** user: "Yes, by zone"
- **Alternatives considered:** city-level exclusion (only Denver would remain).
- **Why:** three of four cities rezoned broadly after 2021; one city can't measure between-city spread.
- **Where it lives:** `lvtbuild/timetest.py` (`zones_changed`).
- **Status now:** in force in code; superseded in practice by start-year zoning tables (Dec 1) and then metro fit.

### 2026-11-30 — Shared curve values 0.17 and a 0.15 floor on between-city spread
- **Decided:** Shared slope 0.17 +/- 0.13 (Denver + St. Paul), vacant 0.76, size 0.28; between-city spread floored at 0.15 because two cities can't measure it; each value records source cities and exclusions.
- **By:** agent default, not objected to (implementation of the user's choices).
- **Alternatives considered:** none shown.
- **Why:** too few cities to estimate tau.
- **Where it lives:** `assumptions.conversion_slope_between_city_sd = 0.15`.
- **Status now:** slope/terms superseded (metro fit: 0.168 +/- 0.103, vacant 1.96, size 0.81, land 0.63); the 0.15 floor is still in force.

### 2026-11-30 — Exclude per-parcel results.csv from git
- **Decided:** `cities/*/outputs/**/results.csv` added to `.gitignore` (~1 GB total, some over GitHub's 100 MB limit); notebooks rebuild them.
- **By:** agent default, not objected to (done while carrying out "commit it").
- **Alternatives considered:** none.
- **Why:** file size limit.
- **Where it lives:** `.gitignore`.
- **Status now:** in force.

### 2026-11-30 — Commit and push the curve work (7fb8852)
- **Decided:** Commit all work (261 files) on `feat/build-pipeline` and push.
- **By:** user: "commit it" / "Push it"
- **Alternatives considered:** none.
- **Why:** large uncommitted backlog.
- **Where it lives:** commit 7fb8852.
- **Status now:** done.

### 2026-11-30 — No pull requests; merge straight to main
- **Decided:** User is the sole maintainer and doesn't need pull requests; merge `feat/build-pipeline` into `main` (fast-forward) and push.
- **By:** user: "No dude Im the guy making this why do we need a 'request'" / "yes merge it into main"
- **Alternatives considered:** open a PR for review.
- **Why:** no reviewer.
- **Where it lives:** git workflow.
- **Status now:** unknown for the current period (work now on branch `twin-cities`, also pushed to origin); no-PR preference not contradicted.

### 2026-11-30 — Delete old branches
- **Decided:** Delete `feat/build-pipeline` and `scaffold/initial` locally and on GitHub (work already in main).
- **By:** user: "delete the old branch" / "delete that one too"
- **Alternatives considered:** keep them.
- **Why:** tidiness; identical to main.
- **Where it lives:** git.
- **Status now:** done.

### 2026-11-30 — Work on zoning coverage next
- **Decided:** Summary reports share of recent building in zones the model covers; the curve's level is calibrated to building in covered (modeled) zones only; warning below 80% coverage that the headline understates the citywide effect; new `site-specific` value of `multifamily_allowed` for planned developments; setup-zoning skill must classify zones holding 90% of recent units (incl. downtown/form-based); build-city skill sends agent back to fix coverage before reporting.
- **By:** user: "Yes, coverage"
- **Alternatives considered:** other TODO items (size-limit checks, pace by modeled zone, assessed-to-cost by type, upzoning flag, left_out fix, rent factor policy, land release).
- **Why:** biggest single weakness; unseen building inflated headlines ~2x and starved the slope tests.
- **Where it lives:** `report.COVERAGE_WARN = 0.8`, `report.coverage_share`, `history.py` coverage, `zoning.MULTIFAMILY_VALUES`, setup-zoning SKILL step 3.
- **Status now:** in force.

### 2026-11-30 — Fill missing downtown / mixed-use zones in four test cities
- **Decided:** Run agents to fill zones in the four low-coverage cities; shared slope updated to 0.19 +/- 0.11. Accepted that the Cincinnati agent split its downtown district into subareas by editing a notebook cell.
- **By:** user: "Yes, fill their zones"; Cincinnati notebook edit: agent default, not objected to.
- **Alternatives considered:** none.
- **Why:** raise coverage.
- **Where it lives:** `cities/*/zoning/`; commit 7825edc.
- **Status now:** archived (those cities); Twin Cities zoning is current.

### 2026-11-30 — Commit and push coverage work (7825edc)
- **Decided:** Commit and push to main.
- **By:** user: "commit it" / "Push it"
- **Alternatives considered:** none.
- **Why:** routine.
- **Where it lives:** commit 7825edc.
- **Status now:** done.

### 2026-11-30 — Do the "quick batch" of to-do fixes
- **Decided:** (1) `left_out` counts only projects with a known unit count; projects with no unit count listed separately. (2) Rent factor far from 1: warn in summary (and flag when a bound is hit). (3) Idle-capacity warning when >50% of today's feasible units sit in zones with no recent apartment building. (4) Size-limit check flagging by-right zones missing height/FAR/coverage/density limits. (5) Overlay join so projects under PUD overlays get the overlay code.
- **By:** user: "Yes, quick batch"
- **Alternatives considered:** start bigger evidence work first.
- **Why:** short loose ends.
- **Where it lives:** `report.idle_capacity_share`, `report.py` left_out lines, `zoning.SIZE_LIMIT_COLUMNS` check, `zoning.apply_overlay`, `history.city_history`.
- **Status now:** in force.

### 2026-11-30 — Planned developments: report both numbers
- **Decided:** Keep the headline for modeled zones and add a second, clearly labeled citywide estimate scaled up by the planned-development share (assumes PUD building responds like the rest). Never replaces the headline.
- **By:** user picked "Report both numbers (Recommended)"
- **Alternatives considered:** scale the headline up; keep as is (modeled zones only with warning).
- **Why:** PUDs hold 25-56% of recent building in some cities; can't size negotiated projects.
- **Where it lives:** `report.with_planned_developments`; CLAUDE.md headline rule ("adds a second, labeled estimate scaled by their share").
- **Status now:** in force.

### 2026-11-30 — Softer idle-capacity check deferred, not tuned
- **Decided:** Idle-capacity warning misses upzoned zones with a few projects (Spokane); add a softer share-of-capacity vs. share-of-building version to the to-do list rather than tune it now.
- **By:** agent default, not objected to.
- **Alternatives considered:** tune threshold now.
- **Why:** avoid tuning to one city.
- **Where it lives:** `docs/TODO.md`.
- **Status now:** unknown (TODO marks the upzoning flag done via `idle_capacity_share`).

### 2026-12-01 — Commit and push quick-fix batch (35ea97d)
- **Decided:** Commit and push to main.
- **By:** user: "Commit and push"
- **Alternatives considered:** none.
- **Why:** routine.
- **Where it lives:** commit 35ea97d.
- **Status now:** done.

### 2026-12-01 — Build start-year zoning tables for backtests
- **Decided:** Time tests in rezoned cities judge the earlier roll by the zoning in force in the start year (`zoning_as_of`); 2021 tables built for Minneapolis, St. Paul and Spokane (Minneapolis using the built form overlay and no parking minimums; Spokane map rebuilt).
- **By:** user: "Let's do start-year zoning tables"
- **Alternatives considered:** more qualifying cities; re-platted lots; event tests.
- **Why:** let rezoned cities count toward the slope (only 2 qualified).
- **Where it lives:** `lvtbuild/timetest.py` (`zoning_as_of`), `cities/{minneapolis,st_paul,spokane}/zoning/` 2021 tables; setup-zoning SKILL lines ~69-72.
- **Status now:** code in force; slope source superseded by metro fit.

### 2026-12-01 — Three shared fixes for start-year zoning
- **Decided:** (1) Any rule change affecting whether an apartment pencils (incl. parking minimums, heights), not just zone maps, counts: a change in the start year goes into the start-year table; a later change ends the window two years after it (`rules_until`, `CONSTRUCTION_LAG_YEARS = 2`). (2) Zones whose start-year rules can't be found are left out, parcels and projects alike (`zones_unknown`), and reported. (3) Optional `confidence` column (confirmed / inferred) in rules tables; time test reports share of building in inferred rows. Agent caution adopted: don't adjust anything to push a weaker result back up.
- **By:** user: "Yes, do all three"
- **Alternatives considered:** not shown.
- **Why:** St. Paul repealed parking minimums Oct 2021 mid-window; Ford-site rules missing; some 2021 rules unconfirmed.
- **Where it lives:** `timetest.py` (`rules_until`, `zones_unknown`, inferred share), `zoning.py` (`CONFIDENCE_VALUES`), setup-zoning SKILL.
- **Status now:** in force.

### 2026-12-01 — Adopt the 4-city pooled curve and re-run
- **Decided:** Shared slope 0.19 -> 0.12 (+/- 0.09), vacant 0.66 -> 0.80, size 0.32 -> 0.48 (Denver, Minneapolis, St. Paul, Spokane on start-year zoning); re-run all test cities (headlines down 30-40%).
- **By:** user: "Adopt and re-run"
- **Alternatives considered:** keep 0.19 (2-city).
- **Why:** more qualifying backtests under the shared pooling rules; today's zoning had inflated the slope.
- **Where it lives:** `lvtbuild/assumptions.py` (docstring keeps "Earlier four-city pool... 0.12 (0.086)").
- **Status now:** superseded by the metro-wide fit (slope 0.168, vacant 1.96, size 0.81, land 0.63).

### 2026-12-01 — Commit and push start-year zoning (59e5ce3)
- **Decided:** Commit and push to main.
- **By:** user: "Commit and push"
- **Alternatives considered:** none.
- **Why:** routine.
- **Where it lives:** commit 59e5ce3.
- **Status now:** done.

### 2026-12-01 — Reaffirm city-agnostic shared code
- **Decided:** No city names in shared-code logic; defaults change only because of shared rules, not to reach a headline.
- **By:** user: "We're still being city agnostic yes?"
- **Alternatives considered:** none.
- **Why:** tool generality.
- **Where it lives:** `lvtbuild/`.
- **Status now:** superseded by Twin Cities scope (shared code may now hold Minnesota/metro-specific logic, but still no one-city special cases).

### 2026-12-01 — New test city: College Station, not Hempstead or Dallas
- **Decided:** Test on a new city. Hempstead NY rejected as too long (2-4 hours, ~22 village codes); Dallas impossible (no LVTShift model); College Station TX chosen (Texas tax system, student housing, single code).
- **By:** user: "Oh shit that's like very long wow?" / "Can we do Dallas?" / "Ok let's do College Station."
- **Alternatives considered:** Hempstead full, Hempstead town-only, Hempstead with parallel agents, Salt Lake City, Cleveland/Baltimore/Rochester/Syracuse, Bellingham/Greeley/etc.
- **Why:** time; LVTShift dependency.
- **Where it lives:** `cities/college_station/`; commit 8c3bd62.
- **Status now:** archived.

### 2026-12-01 — To-do: run LVTBuild where there's no LVTShift model
- **Decided:** Let `/lvt-build` run in cities without an LVTShift model (e.g. Dallas) by using LVTShift's logic (its `lvt` functions and model-city skill steps) inside LVTBuild, without writing to the LVTShift repo.
- **By:** user: "Add to the to do list though that we want to be able to use the LVT Shift LOGIC when there's no LVT model ok?"
- **Alternatives considered:** build a model in LVTShift first.
- **Why:** not stated beyond enabling cities like Dallas.
- **Where it lives:** `docs/TODO.md` line 16.
- **Status now:** still open; less relevant under Twin Cities scope (both have LVTShift models).

### 2026-12-01 — College Station setup values
- **Decided:** LVTShift's 2:1 split-rate; full rate 19.07 per $1,000 on a new apartment building (City 5.12 + Brazos County 4.20 + CSISD 9.75, 2025 adopted), no cap (Texas 20% non-homestead cap only under ~$5M); default sliders theta 0.5, responsiveness 1. Try a backtest if an older appraisal roll exists.
- **By:** user picked "Yes, use these (Recommended)"
- **Alternatives considered:** "Change something".
- **Why:** full effective rate per design rules.
- **Where it lives:** `cities/college_station/config.yaml`.
- **Status now:** archived.

### 2026-12-01 — Boss presentation as a slide deck
- **Decided:** Make a quick deck covering: what it is/how it works; in-depth how it works (multiple slides); how it functions now; accuracy tests run and results; accuracy now; where it may be less accurate. Agent framing advice (lead with the range, one cross-city chart, Minneapolis as worked example) not objected to.
- **By:** user: "let's make a quick presentation with three slides 1. Basic what it is... 6. Places where it might be less acurate"
- **Alternatives considered:** conversation or short memo.
- **Why:** status update to boss.
- **Where it lives:** claude.ai artifact (AmX33TpJg5jukiiCeLo5bL); not in repo.
- **Status now:** superseded by the Twin Cities results deck (`deck/`, commit 9caac72); memory "Deliverable is a slideshow".

### 2026-12-01 — Deck style: detailed, visual, for a technical audience
- **Decided:** Make how-it-works slides more detailed and visual (audience "a nerd who needs to really understand how this works"); make accuracy slides more detailed; add a slide explaining how costs are estimated; present weak spots as cards, not a table; add choice-and-reason tables; deck grew to 17 slides. Download via the deck page's Share > Export (agent can't export).
- **By:** user: "make 3, 4 more detailed and visual. THis is going to a nerd..." / "make the accuracy slides more detailed too." / "make it much more clear how we estimate costs. Maybe make a slide for it" / "Make the weakspot slide better presented instead of an ugly table." / "Let me download this slideshow"
- **Alternatives considered:** none.
- **Why:** technical reviewer.
- **Where it lives:** artifact; `deck/` for current deck.
- **Status now:** preferences likely still relevant for decks; content superseded.

### 2026-12-01 — Flag estimated unit counts in the shared tool
- **Decided:** Optional `units_estimated` parcel flag; shared helper `units_from_floor_area` (gross floor area / (800/0.82) = 975.6 sq ft); summary reports share of recent units estimated and warns pace, largest project and rent calibration are approximate and by-the-bed buildings overcounted; build skill says when to use it, compare with Census 5+ permits, and note (not shift) a county year-built that runs ahead of completion. Student housing per-bed pricing left as a known limit.
- **By:** user: "Fix it now"
- **Alternatives considered:** leave student housing as known limit (adopted for that part).
- **Why:** College Station's county publishes no unit counts.
- **Where it lives:** `lvtbuild/parcels.py` (`units_from_floor_area`, `FLAGS`), `lvtbuild/history.py`, build-city SKILL line 38.
- **Status now:** in force.

### 2026-12-01 — Commit and push College Station work
- **Decided:** Commit and push.
- **By:** user: "Commit and push"
- **Alternatives considered:** none.
- **Why:** routine.
- **Where it lives:** commit 8c3bd62 ("College Station test city; estimated unit counts flagged").
- **Status now:** done.

### 2026-11-30 to 2026-12-01 — Working-style preferences
- **Decided:** Short, direct answers; commit and push only when asked; no pull requests (sole maintainer); when asked to "show me the results when it's done", report once runs finish; report patterns across cities rather than per-city tables (multi-city era).
- **By:** user (recorded in the context summary at #56; repeated "show me the results when it's done", "commit it")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** session summary; memory notes.
- **Status now:** in force except the cross-city reporting rule, superseded by the Twin Cities scope.

## Period 3: 2026-12-07 to 2026-12-11 (Twin Cities model, accuracy, deck, handoff)

Source: session digest chunk3_dec7-11.md (entries #1-#76). Status checked against the repo at `9caac72` (main and twin-cities, pushed). Entry numbers in brackets refer to the digest.

### 2026-12-07 — Narrow the project to Minneapolis and St. Paul [#1]
- **Decided:** Model only the Twin Cities (Minneapolis and St. Paul), reporting three outputs: developable capacity, financial feasibility, and how much the tax shift changes building. Review and improve the whole process with that scope.
- **By:** user ("We're gonna pivot to modelling only the twin cities.")
- **Alternatives considered:** continuing the multi-city tool (11 cities in `cities/`).
- **Why:** not stated.
- **Where it lives:** CLAUDE.md "Project overview"; README.md; memory note `twin-cities-scope.md`.
- **Status now:** in force.

### 2026-12-07 — Ran /autocompact with "keep all" [#3]
- **Decided:** The user ran `/autocompact keep all` partway through the review (a session setting, not a model choice).
- **By:** user (command `/autocompact keep all`)
- **Alternatives considered:** not shown.
- **Why:** not stated (the session was long).
- **Where it lives:** not located (session setting).
- **Status now:** unknown.

### 2026-12-07 — Shared code may be Minnesota-specific [#4]
- **Decided:** Relax the old rule "build the tool, not city results / `lvtbuild/` never names a city". Shared code in `lvtbuild/` may use Minnesota and metro-specific sources and rules (Met Council parcels and permit surveys, Minnesota class rates, TIF, Minnesota Housing costs) and the slope may be fitted on the seven-county metro. Still forbidden: tuning one city's numbers to get a result and one-city special cases in `lvtbuild/`.
- **By:** user ("Yes, go Minnesota-specific")
- **Alternatives considered:** keep LVTBuild general and put all Minnesota work in the city folders (slower, tool stays reusable).
- **Why:** the improvement steps (Met Council data, MN class rates, TIF, metro slope) are Minnesota-specific; Twin Cities is now the only target.
- **Where it lives:** CLAUDE.md "Design rules" first bullet; memory `twin-cities-scope.md`.
- **Status now:** in force.

### 2026-12-07 — Archive, not delete, the other cities; rewrite CLAUDE.md, README and memory [#5]
- **Decided:** The other ten cities stay in `cities/` marked archived and unmaintained. CLAUDE.md and README rewritten for the Twin Cities scope; the old "tool, not city results" memory note deleted and replaced with a Twin Cities scope note holding the five-step plan.
- **By:** agent default, not objected to (user replied "Yes, start step 1")
- **Alternatives considered:** deleting the archived cities (not chosen).
- **Why:** not stated beyond keeping them in place.
- **Where it lives:** CLAUDE.md ("The other cities in `cities/` are archived..."); README.md; memory `twin-cities-scope.md`.
- **Status now:** in force.

### 2026-12-07 — Adopt the five-step improvement plan, in order [#3-#5]
- **Decided:** Order of work: (1) Met Council permit survey as the project list; (2) fit the slope on the metro over several years; (3) report capacity on its own, plex prototype, real lot dimensions; (4) Minnesota Housing costs and better new-building rents; (5) explicit pace choice and tax-split check against LVTShift.
- **By:** user approved agent proposal ("Yes, start step 1")
- **Alternatives considered:** not shown.
- **Why:** step 1 first because the city's past pace scales the headline almost one-for-one and St. Paul's pace was undercounted.
- **Where it lives:** memory `twin-cities-scope.md`.
- **Status now:** completed (steps 1-3 and 5 done; step 4 done via local costs on 12-08; plex prototype not added, see below).

### 2026-12-07 — Met Council permit survey is the list of recent projects (step 1) [#5-#6]
- **Decided:** Use the Met Council annual residential permit survey as the project list for both cities. Permits are matched spatially to parcels (inside parcel, prefer non-condo, then largest; points in the street go to the nearest parcel within 25 m). When parcels carry permit tags, all calibration pieces use the permit list: pace, largest project, assessed-to-cost ratio, rent calibration, zoning coverage and the backtest.
- **By:** user approved agent proposal ("Yes, start step 1")
- **Alternatives considered:** the assessor-based project list used before.
- **Why:** fixes the pace and recall in both cities; permit counts then match Census totals (Minneapolis 2,516 vs Census 2,476 units/yr).
- **Where it lives:** `lvtbuild/permits.py` (`fetch_permits`, `tag_parcels`, `NEAREST_MAX_M = 25.0`); `lvtbuild/history.py`; `tests/test_permits.py`; `outputs/permit_match.json` per city.
- **Status now:** in force.

### 2026-12-07 — Permit-based exclusions: public funds = subsidized, care housing = not housing [#6]
- **Decided:** Projects whose permit reports public funds count as subsidized; permits that are mostly assisted living or memory care count as not housing.
- **By:** agent default, not objected to
- **Alternatives considered:** not shown.
- **Why:** not stated beyond separating market-rate building.
- **Where it lives:** `lvtbuild/permits.py` (`permit_public_funds`, `permit_care_units`); `lvtbuild/history.py`.
- **Status now:** in force.

### 2026-12-07 — Assessed-to-cost uses only buildings finished since their permit [#6]
- **Decided:** The assessed-to-cost ratio is measured only on buildings the assessor shows as finished since the permit, so a permitted lot still carrying its old building isn't read as the new one.
- **By:** agent default, not objected to
- **Alternatives considered:** not shown.
- **Why:** avoid misreading old buildings as new.
- **Where it lives:** `lvtbuild/history.py`; `tests/test_permits.py` (finished-building check).
- **Status now:** in force.

### 2026-12-07 — Edit the Minneapolis notebook directly, not via make_notebook.py [#6]
- **Decided:** Because `cities/minneapolis/make_notebook.py` was already out of date with its notebook, the notebook was edited directly rather than regenerated.
- **By:** agent default, not objected to
- **Alternatives considered:** regenerating from make_notebook.py.
- **Why:** the generator was stale.
- **Where it lives:** `cities/minneapolis/model.ipynb`, `cities/minneapolis/make_notebook.py`.
- **Status now:** unknown (generator may still be stale).

### 2026-12-07 — Count TIF and partly-4d buildings as market-rate [#6-#8]
- **Decided:** TIF buildings count toward the city's market-rate pace, and so do buildings with only a few 4d affordable units. A recent project counts as subsidized only if at least half its value is on the 4d class (bill-rate share) or its permit reports public funds.
- **By:** user ("Count TIF and 4d"); the 50% split is agent implementation, not objected to
- **Alternatives considered:** excluding all TIF and all 4d buildings (St. Paul pace 375/yr vs nearer 800).
- **Why:** many partly-4d buildings are mostly market-rate; 4d buildings are nearly all-or-nothing (LIHTC vs market-rate with set-asides), so 0.5 cleanly splits them; TIF was the only exclusion reason for about 1,164 St. Paul units.
- **Where it lives:** `lvtbuild/assumptions.py` `subsidized_affordable_share = 0.5`; `lvtbuild/history.py` (`affordable_share_from_rate`, `exclusions`).
- **Status now:** in force.

### 2026-12-07 — Scope of "state laws": laws affecting development, not tax mechanics [#8, summary]
- **Decided:** When asked about state laws, the user corrected the agent: they meant laws that affect development (zoning, building code, fees, rent rules), not tax mechanics.
- **By:** user ("No that may affect developementt" — per the compaction summary)
- **Alternatives considered:** reviewing tax-mechanics law.
- **Why:** not stated.
- **Where it lives:** `docs/minnesota_development_law.md`.
- **Status now:** in force (the law review covers development law).

### 2026-12-07 — Verify the state laws against primary sources [#9-#10]
- **Decided:** Check every candidate law against the Revisor's statutes and session laws before building anything on it. Outcome: statewide zoning reform not enacted; 2024 law ending 2040-plan lawsuits stands (today's zoning); state prevailing wage applies to LIHTC, not TIF; St. Paul rent stabilization exempts buildings first occupied after 2004 (in force since June 13, 2025); construction sales-tax refund not enacted. Only fees and the single-stair rule needed modeling.
- **By:** user ("Yes, verify them")
- **Alternatives considered:** relying on bill pages and secondary sources.
- **Why:** the first pass rested on bill pages and news reports.
- **Where it lives:** `docs/minnesota_development_law.md`.
- **Status now:** in force.

### 2026-12-07 — Add per-unit development fees to development cost [#10-#11]
- **Decided:** New sourced config input `market.fees_per_unit`, default 0, added to development cost times units in both runs. Minneapolis $4,433.50 (Met Council SAC $2,485 + parkland $1,948.50); St. Paul $3,685 (SAC + $1,200 parkland from 2015, flagged as likely outdated). Left out: the 20% SAC apartment discount, SAC credits for demolished units, city sewer/water charges (not found).
- **By:** user ("Yes, add the fees"); the inclusions/exclusions are agent defaults, not objected to
- **Alternatives considered:** leaving fees at 0.
- **Why:** about $3,200-4,400 per unit, ~1% of cost; weighs more on small projects.
- **Where it lives:** `cities/minneapolis/config.yaml` and `cities/st_paul/config.yaml` `market.fees_per_unit`; `lvtbuild/config.py`; tests (30 units x $4,000 = $120,000; fee without source rejected).
- **Status now:** in force.

### 2026-12-07 — Model the single-stair rule (Minn. R. 1305) [#12-#13]
- **Decided:** A prototype may have one stair if 3 stories or fewer and at most 4 units per story. The freed stair area (~194 sq ft a floor, from the London study's 18 m²) becomes rentable: efficiency = 0.82 + 194 / floor plate, capped at 0.90; never pushes past 4 units a story; density caps that bring a building to the limit make it eligible; surface-parking projects keep their own efficiency; the 125 ft travel-distance limit is not modeled. Summary reports how many best projects are single-stair.
- **By:** user ("let's model this"); parameters are agent defaults, not objected to
- **Alternatives considered:** ignoring stairs (prior state).
- **Why:** matters for small buildings, especially St. Paul's 4-5 unit lots.
- **Where it lives:** `lvtbuild/prototypes.py`; `lvtbuild/assumptions.py` `single_stair_max_stories = 3`, `single_stair_max_units_per_story = 4`, `single_stair_max_efficiency = 0.90`; `lvtbuild/report.py`.
- **Status now:** in force.

### 2026-12-07 — Commit step 1 work and start step 2 [#13]
- **Decided:** Commit the Twin Cities scope, permit project list, TIF/4d rule, law write-up, fees and single-stair rule; then begin the metro slope.
- **By:** user ("commit this and start step 2")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** commit `d9a7db8` "Twin Cities scope; Met Council permits as project list; fees and single-stair rule".
- **Status now:** in force (on main).

### 2026-12-07 — Fit the conversion slope on the whole seven-county metro (step 2) [#14]
- **Decided:** One observation per candidate parcel per year on the Met Council 2021-2025 parcel rolls; outcome = a new 5+ unit permit that year (permit year, not completion); city and year fixed effects; Minneapolis/St. Paul use their own zoning (start-year and current versions), suburbs use Met Council planned land use maximum density as the unit limit; Zillow ZIP rents, HUD cost indexes, measured apartment tax rates from the rolls; vacancy and project size as covariates. Headline still covers only the two cities.
- **By:** user ("Yes, whole metro")
- **Alternatives considered:** the four-city pooled slope; waiting for pre-2021 rolls (not online; suggested as a separate data request by the user).
- **Why:** about 9 times the building events, cutting the slope's standard error.
- **Where it lives:** `lvtbuild/metro.py`; `cities/metro/fit_slope.py`.
- **Status now:** in force (cost inputs later changed to local costs).

### 2026-12-07 — Suburban apartment zoning proxy restricted to high/very high/urban density classes [#15]
- **Decided:** In suburbs, apartments are allowed only in the planned high, very high and urban density classes, capped at planned maximum density, rather than any area with max ≥ 12 units/acre.
- **By:** agent default, not objected to
- **Alternatives considered:** a plain "max ≥ 12 units an acre" rule.
- **Why:** the plain rule would count Bloomington's single-family land as apartment land.
- **Where it lives:** `lvtbuild/metro.py` (planned land use).
- **Status now:** in force.

### 2026-12-07 — Halve Newton steps in the shared fitter [#15]
- **Decided:** Newton steps are halved until the fit improves.
- **By:** agent default, not objected to
- **Alternatives considered:** none.
- **Why:** larger models were overflowing.
- **Where it lives:** shared fitting code (`lvtbuild/conversion.py` / `lvtbuild/metro.py`).
- **Status now:** in force.

### 2026-12-07 — Investigate before adopting a near-zero metro slope [#15-#16]
- **Decided:** Do not plug the full-model slope (−0.05 ± 0.15) into the headline; investigate measurement error in margins and lost building events first.
- **By:** user ("Investigate first")
- **Alternatives considered:** adopting −0.05 (both headlines to about zero).
- **Why:** noisy margins and lost building events could bias the slope down.
- **Where it lives:** `cities/metro/investigation.md`.
- **Status now:** in force (record of diagnosis).

### 2026-12-07 — Add log land value per square foot as a curve site term; adopt metro-fit terms [#16-#17]
- **Decided:** The conversion curve gets a third site term, log land value per sq ft (location demand), held at today's value in both runs like vacancy and size. Use the ZIP-rent margin + land-value version (slope +0.20 at the time), not the flat-rent cost-side version (+1.00). Replace shared slope and site terms with the metro fit (refit with net units): slope 0.186 ± 0.117, vacant 1.95, log net units 0.87, land 0.73.
- **By:** user approved agent proposal ("Yes, adopt it")
- **Alternatives considered:** no land term (slope −0.02); flat-rent margin + land (+1.00, called a probable floor-raising alternative); keeping the four-city pool (0.12).
- **Why:** ZIP rents are mostly noise within a city (correlation 0.09 with block-group rents); expensive land marks demand that the margin otherwise counts only as a cost.
- **Where it lives:** `lvtbuild/conversion.py`, `lvtbuild/run.py`, `lvtbuild/timetest.py`; `lvtbuild/assumptions.py` `conversion_slope`, `conversion_vacant`, `conversion_log_size`, `conversion_log_land_psf`; CLAUDE.md headline bullet; `cities/metro/investigation.md`.
- **Status now:** in force; values superseded by later refits (now slope 0.168 ± 0.103, vacant 1.96, size 0.81, land 0.63).

### 2026-12-07 — Metro panel file git-ignored; `--refit` option [#17-#18]
- **Decided:** The 10 MB panel is git-ignored because `fit_slope.py` rebuilds it; `fit_slope.py --refit` refits the saved panel without re-pricing.
- **By:** agent default, not objected to
- **Alternatives considered:** committing the panel.
- **Why:** size; reproducible from the driver.
- **Where it lives:** `.gitignore` (`cities/metro/outputs/panel.parquet`); `cities/metro/fit_slope.py`.
- **Status now:** in force (note: cost changes need a full rebuild, not `--refit`).

### 2026-12-07 — Commit the metro slope work [#17-#18]
- **Decided:** Commit the working tree with a sensible message.
- **By:** user ("Commit the working tree changes with a sensible message.")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** commit `046adc1` "Metro-wide conversion slope with a land-value site term".
- **Status now:** in force (on main).

### 2026-12-07 — Next order: tax split + pace first, then capacity, then inputs [#19]
- **Decided:** Do step 5 (tax-split check and pace choice) first, then step 3 (capacity, small buildings), then step 4 (cost and rent inputs); loose ends (between-city spread, lost events, pre-2021 rolls) later.
- **By:** user approved agent proposal ("Yes, start there")
- **Alternatives considered:** the original numeric order.
- **Why:** ordered by how much each could change the answer.
- **Where it lives:** not located.
- **Status now:** completed.

### 2026-12-07 — Keep LVTBuild's own tax rates after the split check [#20]
- **Decided:** No model change: LVTBuild's reform rates are kept. Both models spread the whole bill (school referendum levies included) in proportion to class rate × (4 × land + building). St. Paul matches LVTShift within 0.2%; Minneapolis differs because LVTShift's starting rate includes commercial-only state levies; LVTBuild uses what new apartments actually pay.
- **By:** agent default, not objected to (user moved on to "Show both, labeled")
- **Alternatives considered:** adopting LVTShift's city-wide average rate.
- **Why:** LVTBuild's rates fit new apartments better.
- **Where it lives:** `docs/tax_split_check.md`; `lvtbuild/taxes.py`.
- **Status now:** in force.

### 2026-12-07 — Show both paces, labeled, never blended [#20-#21]
- **Decided:** Keep the 10-year pace as the "normal market" headline and add a second labeled line "at today's market" using the last two years' pace (`recent_pace_years = 2`); it equals headline × recent pace / 10-year pace, capped by the same evidence ceiling, and is described as a low-market floor resting on few projects, not a forecast. The two are never combined.
- **By:** user ("Show both, labeled")
- **Alternatives considered:** 10-year pace only; 2024-25 pace only; 2016-22 average.
- **Why:** the headline scales one-for-one with the pace and permits collapsed after 2022 (Minneapolis 1,760 vs 90/yr).
- **Where it lives:** `lvtbuild/assumptions.py` `recent_pace_years = 2`; `lvtbuild/run.py` calibration; `lvtbuild/report.py` (line ~105); CLAUDE.md headline bullet.
- **Status now:** in force.

### 2026-12-07 — Capacity report, real lot shapes; no small-building prototype (step 3) [#21-#22]
- **Decided:** (a) New `lvtbuild/capacity.py`: developable-capacity section in every summary plus `capacity_by_zone.csv`; commercial buildings with unknown units reported separately, not counted as room to build. (b) Lot width/depth from the polygon's minimum rotated rectangle scaled to lot area; square fallback for point geometry. (c) No separate small-building prototype: the only itemized free source (Terner 2024) shows ~6% lower cost per sq ft, other differences unsourced, and the small-building penalty is already in the curve's size term.
- **By:** user ("Yes, capacity next"); (b) and (c) are agent defaults, not objected to
- **Alternatives considered:** adding a plex prototype with its own costs (planned in step 3, dropped).
- **Why:** capacity is one of the three requested outputs; St. Paul lots are 40-50 ft wide, not square.
- **Where it lives:** `lvtbuild/capacity.py`; `lvtbuild/parcels.py` `lot_dimensions`; per-city `outputs/capacity_by_zone.csv`.
- **Status now:** in force.

### 2026-12-07 — Commit capacity, lot shapes, today's-market estimate, tax check [#22-#23]
- **Decided:** Commit step 3 plus the tax-split check and two-pace headline.
- **By:** user ("Yes, commit")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** commit `d116d27`.
- **Status now:** in force (on main).

### 2026-12-07 — Keep working through the open items [#23]
- **Decided:** Continue to step 4 and the remaining items without pausing.
- **By:** user ("Yes keep working")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** not located.
- **Status now:** completed.

### 2026-12-07 — Stop and take stock before step 4 [#24-#25, summary]
- **Decided:** The user interrupted the cost check to get an overview of status and remaining work (the summary records "let's actually zoom out and take stock first").
- **By:** user ("Where are we, what needs to be done?")
- **Alternatives considered:** continuing step 4 directly.
- **Why:** not stated.
- **Where it lives:** not located.
- **Status now:** completed.

### 2026-12-07 — Hold the accuracy-testing discussion now [#25-#26]
- **Decided:** Take up the accuracy-testing discussion before fixing inputs. Agent-proposed bars: margin must beat the no-margin curve out of sample; held-out rent-calibration pencil share should land in 35-65%; reform effect triangulated against outside split-rate evidence plus a sensitivity table.
- **By:** user ("Accuracy testing talk"); the bars are an agent proposal, not objected to
- **Alternatives considered:** fixing inputs (step 4) first.
- **Why:** the user had earlier asked to discuss accuracy once the baseline was done; it sets the bar for later items.
- **Where it lives:** `cities/metro/accuracy_tests.md`; memory `accuracy-testing-discussion.md`.
- **Status now:** in force.

### 2026-12-07 — Run the out-of-sample curve test [#26-#27]
- **Decided:** Fit on early years, predict later permits parcel by parcel, compare against a curve without margin.
- **By:** user ("Yes, run it")
- **Alternatives considered:** other tests in the discussion (rent holdout, natural experiments, sensitivity).
- **Why:** answers whether the reform effect rests on anything in Twin Cities data.
- **Where it lives:** `cities/metro/oos_test.py`; `cities/metro/accuracy_tests.md`; `cities/metro/outputs/oos_*.json`.
- **Status now:** in force (later results: mixed after the cost change).

### 2026-12-07 — Run the rent-calibration holdout; split calibration helpers [#27-#28]
- **Decided:** Calibrate rent on 2016-20 projects and check 2021-25 (and vice versa). Calibration pricing refactored into reusable `rent_lines`, `pencil_share`, `factor_for_share` with no behavior change.
- **By:** user ("Yes, run it"); refactor is agent default, not objected to
- **Alternatives considered:** none.
- **Why:** removes the circularity in "feasible today".
- **Where it lives:** `cities/rent_holdout.py`, `cities/rent_holdout.json`; `lvtbuild/run.py`.
- **Status now:** in force (passes on local costs too).

### 2026-12-07 — Fix inputs (step 4): attribution check, no input changed without evidence [#28-#30]
- **Decided:** Pursue step 4. The agent ran an attribution check (hard costs as is, −15%, −25%, rent recalibrated) and a TIF check, and changed no input because nothing verifiable identified the wrong one; fallback proposed was to show the cost range labeled.
- **By:** user ("Yes, fix inputs"); not changing inputs is agent default, not objected to
- **Alternatives considered:** lowering costs on unverified developer quotes or permit values.
- **Why:** rents looked right against Class A trades; cost evidence unconfirmable; TIF ruled out.
- **Where it lives:** `cities/attribution_check.py`/`.json`; `cities/rent_tif_check.py`/`.json`; `cities/metro/accuracy_tests.md`.
- **Status now:** superseded by adoption of local hard costs (12-08); attribution check noted as moot.

### 2026-12-07 — User will look for a local cost source [#30-#31]
- **Decided:** Step 4 put on hold while the user looks for a citable local hard-cost source; it would enter via the user-supplied cost file.
- **By:** user ("Yes, I'll look")
- **Alternatives considered:** showing the cost range labeled if nothing turned up.
- **Why:** free sources couldn't settle the cost level.
- **Where it lives:** memory `local-cost-source-pending.md`.
- **Status now:** superseded (agent searched and source adopted 12-08).

### 2026-12-07 — Commit the accuracy-test work [#31-#32]
- **Decided:** Commit the four test scripts, results, write-up and rent-calibration helpers.
- **By:** user ("Yes, commit")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** commit `35d4494`.
- **Status now:** in force (on main).

### 2026-12-07 — Work the other open items (lost events, legal form, small lots) [#32]
- **Decided:** While costs wait, continue on the other open items: recover lost building events, check the reform's legal form, size Minneapolis's small lots.
- **By:** user ("keep working on the other open items")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** see entries below.
- **Status now:** completed.

### 2026-12-07 — Underbuilt cutoff raised to 1.5× land value [#33-#36]
- **Decided:** Where units are unknown, a parcel is underbuilt if improvement value < 1.5× land value (was 1×).
- **By:** agent default, not objected to (committed with user approval)
- **Alternatives considered:** keeping 1.0× (robustness variant later showed it barely matters: 245 vs 247).
- **Why:** buildings worth 1-1.5× their land were built at 0.84 per 1,000 a year, above the candidate average; above 1.5× building becomes rare.
- **Where it lives:** `lvtbuild/assumptions.py` `max_improvement_to_land = 1.5`.
- **Status now:** in force.

### 2026-12-07 — Impute land values for public land in the metro fit [#34-#36]
- **Decided:** Vacant public (exempt) land enters the metro fit with its own term; missing land values are imputed from the 10 nearest taxable parcels. City runs still leave exempt land out (the public-land term, −0.78, isn't used).
- **By:** user ("impute land values for the public land parcels")
- **Alternatives considered:** dropping public land (counties don't value exempt land).
- **Why:** 29 built parcels were public land sold to developers, lost as "exempt"/"no land value".
- **Where it lives:** `lvtbuild/metro.py` `impute_land_values`, `IMPUTE_NEIGHBORS = 10`; `assumptions.py` `conversion_log_land_psf` docstring.
- **Status now:** in force.

### 2026-12-07 — Keep the 4:1 market-value split; revisit with the 2027 bill [#36]
- **Decided:** The Minnesota bills (HF 1342; HF 161 / SF 1422) don't allow a literal 4:1 split but, built in their form, give new-apartment rates within 1% of the model's. Keep the model's form; rebuild in the bill's form when 2027 text appears (single-family lots would see a bigger land-tax rise).
- **By:** agent default, not objected to
- **Alternatives considered:** rebuilding the reform in the bills' multi-base form now.
- **Why:** apartments (what drives the headline) barely change.
- **Where it lives:** `docs/tax_split_check.md`.
- **Status now:** in force; open follow-up.

### 2026-12-07 — Small-home capacity column `homes_per_lot_by_right` [#36]
- **Decided:** New optional rules column `homes_per_lot_by_right`, set to 3 for UN1, sourced from the use table; the capacity section reports small-home capacity separately. Initially not set for UN2/UN3 because the limit wasn't confirmed.
- **By:** agent default, not objected to
- **Alternatives considered:** leaving UN1 3-unit lots uncounted.
- **Why:** 40,294 Interior 1 lots were counted but not sized.
- **Where it lives:** `cities/minneapolis/zoning/rules.csv`; `lvtbuild/zoning.py`; `lvtbuild/capacity.py`.
- **Status now:** in force, extended: now 3 for UN1, UN2, UN3, RM1-RM3 in the rules table.

### 2026-12-07 — Commit recovered events, refit, small-home capacity, bill-form check [#37-#38]
- **Decided:** Commit this round (slope 0.208 ± 0.102; Minneapolis 165, St. Paul 37).
- **By:** user ("Yes, commit")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** commit `f1a0148`.
- **Status now:** in force (on main); numbers superseded by the local-cost refit.

### 2026-12-08 — Search free sources for local hard costs [#39-#40]
- **Decided:** The agent should search TIF applications, Minnesota Housing cost data, city permit valuations and Census permit valuations for a citable local cost.
- **By:** user ("Yes, search them", after "Have you searched for this?")
- **Alternatives considered:** waiting for the user to find one.
- **Why:** the earlier search was brief and came up empty.
- **Where it lives:** `data/twin_cities/costs_research.md`.
- **Status now:** completed.

### 2026-12-08 — Adopt the 2024 Minneapolis city study (Street Level Advisors) hard costs [#41-#44]
- **Decided:** Hard costs per gross sq ft from Street Level Advisors' Dec 2024 Inclusionary Zoning review for Minneapolis CPED (Appendix C Table 1): 3-story $214, 6-story $225, 8-story $230, 12+ story $242, escalated ×1.0834 to Q2 2026 by the RLB index → walk-up 232, wood frame 244, podium 249, concrete 262. Entered via a new optional `cost_file` config setting (city cost index dropped); St. Paul scaled to 98.5% (walk-ups) and 99.2% (elevator) of Minneapolis by HUD ratios.
- **By:** user ("Yes, adopt them"); escalation and St. Paul scaling are agent defaults, not objected to
- **Alternatives considered:** national RLB × HUD index (old costs); 2018 city study (points higher); Minnesota Housing (affordable only); permit valuations (floor only); showing a cost range.
- **Why:** city-commissioned, recent, by building height; agrees with two developer budgets ($188-224/sq ft). Note: the rent factor rose (Minneapolis 1.19 → ~1.25) rather than falling toward 1 as predicted.
- **Where it lives:** `data/twin_cities/base_costs.csv`; `data/twin_cities/costs_research.md`; `cost_file:` in both city `config.yaml`; `lvtbuild/inputs.py`; memory `local-cost-source-pending.md`.
- **Status now:** in force (a cost change needs a full metro rebuild, not `--refit`).

### 2026-12-08 — Cost study PDF saved locally (not a decision) [#42]
- **Decided:** nothing about the model. While checking the Street Level Advisors study, the agent's browser pane triggered a save-file dialog for the PDF; the user replied "i saved it dw" (they saved the PDF on their machine). The agent then read the table in-page instead.
- **By:** user ("i saved it dw")
- **Where it lives:** the study's URL and table are recorded in data/twin_cities/costs_research.md.
- **Status now:** n/a.

### 2026-12-08 — Goal: finish the model today [#45-#46]
- **Decided:** Target finishing the model on 2026-12-08: cost switch, two quick decisions, UN2/UN3 small-lot rule, merge to main. Not today: pre-2021 rolls, 2027 bill text. New plats optional.
- **By:** user ("My goal is to finish this model today btw.")
- **Alternatives considered:** not shown.
- **Why:** not stated.
- **Where it lives:** not located.
- **Status now:** completed (model finished and merged 12-08).

### 2026-12-08 — Deliverable is a slideshow [#46]
- **Decided:** The write-up will be a slideshow, made after the model is finished.
- **By:** user ("A slideshow is what we're gonna make")
- **Alternatives considered:** methods note or results memo.
- **Why:** not stated.
- **Where it lives:** memory `deliverable-slideshow.md`.
- **Status now:** in force (deck delivered).

### 2026-12-08 — Defer slideshow audience and length; finish the model first [#47]
- **Decided:** Don't settle audience/length yet; focus on finishing the model.
- **By:** user ("gang we do that later" / "Rn let's focus on finishing the model")
- **Alternatives considered:** legislators, city officials, funders/board, researchers; 10, 20 or ≤5 slides.
- **Why:** priority on finishing the model.
- **Where it lives:** memory `deliverable-slideshow.md`.
- **Status now:** superseded by the 15:21 choice (internal CLE, ~20 slides).

### 2026-12-08 — Minneapolis lot-of-record rule [#48]
- **Decided:** Apply Minneapolis 545.990: 4+ units allowed on any existing lot of record in UN3, RM, CM and DT, so no minimum lot area there (Table 540-16 minimums apply only to new lots). Affects the 2024-2025 rolls in the metro fit and the city run.
- **By:** agent default, not objected to (committed under user's conditional approval)
- **Alternatives considered:** applying Table 540-16 minimum lot areas to existing lots (prior state).
- **Why:** the code allows it; many interior lots were below the 7,500 sq ft minimum.
- **Where it lives:** `cities/minneapolis/build_zoning.py`; `cities/minneapolis/zoning/rules.csv` notes; `cities/metro/accuracy_tests.md`.
- **Status now:** in force.

### 2026-12-08 — Keep the between-city slope spread at 0.15 [#49-#50]
- **Decided:** `conversion_slope_between_city_sd` stays 0.15; ranges stay as wide as before.
- **By:** user ("Keep 0.15")
- **Alternatives considered:** 0 (would narrow both ranges by about a third, since both cities are inside the fitted sample).
- **Why:** conservative; the core-city vs suburb test (−0.04 ± 0.22) can't rule out a difference.
- **Where it lives:** `lvtbuild/assumptions.py` `conversion_slope_between_city_sd = 0.15`.
- **Status now:** in force.

### 2026-12-08 — Keep local costs despite the mixed out-of-sample result [#52]
- **Decided:** Keep the local costs and report the out-of-sample test honestly as mixed (passes 2021-23 → 2024-25, fails 2021-22 → 2023-25), rather than reverting to national costs. Note the old attribution check as superseded.
- **By:** agent default, not objected to (user responded by adding item 6)
- **Alternatives considered:** reverting to national costs because the test looked better.
- **Why:** switching back would mean picking inputs by result; costs rest on better evidence; parcels clearing the threshold by >1 pt got about 3x the predicted building.
- **Where it lives:** `cities/metro/accuracy_tests.md`; `lvtbuild/assumptions.py` `conversion_slope` docstring.
- **Status now:** in force.

### 2026-12-08 — Add robustness tests to the finish list [#52-#53]
- **Decided:** Add robustness tests as item 6: 12 slope-refit variants (leave one year out, suburbs/core only, location measures) and 10 headline variants per city (old costs, θ 0/1, cap rate ±0.25, underbuilt 1.0×, alternative slopes).
- **By:** user ("Add robustness tests as item 6")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** `cities/robustness.py`, `cities/robustness.json`; `cities/metro/robustness_curve.py`; `cities/metro/accuracy_tests.md`.
- **Status now:** in force.

### 2026-12-08 — Keep the current headline range [#54]
- **Decided:** The headline range keeps covering hard costs ±15% and slope ±1 SE; the location-measurement sensitivity (slope ~0 to 0.93) is reported as the main caveat on a robustness slide, not folded into the range.
- **By:** user ("Keep the current range")
- **Alternatives considered:** widen to include the block-group-rent result (low end near zero); report variants as separate scenarios.
- **Why:** the current specification is the one the out-of-sample test supports in the later split.
- **Where it lives:** `lvtbuild/report.py`; `cities/metro/accuracy_tests.md`; deck slide 18.
- **Status now:** in force.

### 2026-12-08 — Pre-approved commit and merge if checks pass [#56-#58]
- **Decided:** If the rent holdout and St. Paul's variants pass, write up, commit on `twin-cities` and merge into `main` without asking again; stop and show if either fails. Both passed.
- **By:** user ("Yes, if they pass")
- **Alternatives considered:** reviewing results first.
- **Why:** finish the model today.
- **Where it lives:** commit `1e24fd7` "Local hard costs, lot-of-record rule, refit curve, robustness tests", merged to main.
- **Status now:** in force.

### 2026-12-08 — Push main and twin-cities to GitHub [#58-#59]
- **Decided:** Push both branches to `danielmstein68/LVTBuild` (main 8c3bd62 → 1e24fd7; twin-cities created).
- **By:** user ("Yes, push")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** GitHub remote.
- **Status now:** superseded by later push at 9caac72.

### 2026-12-08 — Slideshow audience: internal CLE team; about 20 slides [#61]
- **Decided:** Audience is the internal Center for Land Economics team (walk through model, results, limits); length about 20 slides. This also answers the accuracy discussion's "what are the numbers for?" as an internal walkthrough.
- **By:** user (chose "Internal / CLE team" and "About 20 slides")
- **Alternatives considered:** legislators/staff, city officials, researchers; 10 or ≤5 slides.
- **Why:** not stated.
- **Where it lives:** `deck/`; memory `deliverable-slideshow.md`.
- **Status now:** in force (delivered).

### 2026-12-08 — Deck not in Landslide; a PowerPoint file instead [#61-#63]
- **Decided:** First picked "Landslide, new deck type", then reversed: the deck must not live in the landslide repo. Format: a .pptx built directly. The agent placed it in `deck/` inside lvtbuild with build scripts.
- **By:** user ("Wait no it shouldn't live in Landslide"; chose "A PowerPoint file")
- **Alternatives considered:** Landslide deck type; Slidev deck inside lvtbuild; Claude artifact deck.
- **Why:** not stated (landslide is a CLE repo).
- **Where it lives:** `deck/twin_cities_lvtbuild.pptx`, `deck/make_data.py`, `deck/build_deck.js`, `deck/data.json`.
- **Status now:** in force.

### 2026-12-08 — Deck build choices: CLE colors, Arial, sourced numbers, proposed next steps [#64]
- **Decided:** 20 slides in CLE purple/gray with the CLE logo; Arial because DM Sans isn't installed (one-line change); every number from model outputs via `make_data.py` with sources in speaker notes; slide 20 next steps labeled "Proposed"; new more-buildings/bigger-buildings split (Minneapolis 130 + 117, St. Paul 32 + 1) computed from per-parcel results.
- **By:** agent default, not objected to
- **Alternatives considered:** DM Sans brand font.
- **Why:** font availability; traceability.
- **Where it lives:** `deck/build_deck.js` (`headFontFace: "Arial"`); `deck/make_data.py`.
- **Status now:** in force.

### 2026-12-08 — Correct the cost-range sentence in city reports [#64]
- **Decided:** Fix the stale report sentence: cheaper costs can move the reform boost either way (in Minneapolis they give a smaller boost because the curve stops rising 4 points above the threshold).
- **By:** agent default, not objected to (committed with user approval)
- **Alternatives considered:** none.
- **Why:** the report said the opposite of what the model does.
- **Where it lives:** `lvtbuild/report.py` (~line 325); both city summaries.
- **Status now:** in force.

### 2026-12-08 — Commit the deck and report fix [#64-#65]
- **Decided:** Commit the deck and report fix on twin-cities.
- **By:** user ("Yes, commit")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** commit `9caac72` "Twin Cities results deck; fix cost-range wording in reports".
- **Status now:** in force.

### 2026-12-08 — Merge and push the deck commit [#65-#66]
- **Decided:** Merge twin-cities into main and push both; both at `9caac72`.
- **By:** user ("Yes, merge and push")
- **Alternatives considered:** none.
- **Why:** not stated.
- **Where it lives:** GitHub `danielmstein68/LVTBuild` main and twin-cities.
- **Status now:** in force.

### 2026-12-08 — Deck PDF left uncommitted [#67]
- **Decided:** The PDF export (`deck/twin_cities_lvtbuild.pdf`) was not committed; the agent offered to add it and the user did not answer.
- **By:** agent default, not objected to
- **Alternatives considered:** committing the PDF.
- **Why:** regenerable from the .pptx.
- **Where it lives:** `deck/twin_cities_lvtbuild.pdf` (untracked).
- **Status now:** in force (still untracked).

### 2026-12-11 — Metro-fit explainer graphic made in chat, not added to the deck [#71-#72]
- **Decided:** The user asked for a graphic of how the metro fit was made; the agent rendered an inline diagram and offered to add it as a slide near slide 10. No answer given.
- **By:** user ("Give me a graphic for how we made the metro fit"); slide addition not decided
- **Alternatives considered:** adding it to the deck.
- **Why:** explaining the method.
- **Where it lives:** not located (chat widget only).
- **Status now:** unknown (not in the deck).

### 2026-12-11 — User has left CLE; handoff mode [#74-#75]
- **Decided:** The user ended their time at CLE. Agent should not assume CLE work continues, should not touch CLE repos (landslide, lvtshift) without asking; the repo stays on the user's personal GitHub unless they transfer it.
- **By:** user ("Ok Ive ended my time at CLE")
- **Alternatives considered:** transferring the repo to CLE (offered; user's action).
- **Why:** user departure.
- **Where it lives:** memory `user-left-cle.md`.
- **Status now:** in force.

### 2026-12-11 — Write extensive handoff notes for an agent [#75]
- **Decided:** Produce extensive handoff notes aimed at an agent inheriting the project (instead of the short human HANDOFF.md offered).
- **By:** user ("make extensive handoff notes for an agent.")
- **Alternatives considered:** a short HANDOFF.md.
- **Why:** project owner leaving.
- **Where it lives:** not located (no HANDOFF file in the repo yet; this decision log is part of that work).
- **Status now:** in progress.

### Open questions left unanswered in this period
- "What result would make you stop trusting the headline?" (accuracy discussion) — never answered.
- Pre-2021 Met Council parcel rolls — a data request only the user could make; not made.
- ~36 built parcels on new plats and ~25 already under construction — not recovered (known limitations).
- 2027 land value tax bill text — rebuild the reform in its form when published.
- Whether to commit the deck PDF and add the metro-fit graphic as a slide — no answer.
- Repo transfer to CLE — offered, no answer.
