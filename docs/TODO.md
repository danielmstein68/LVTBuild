# LVTBuild to-do

The goal is a tool that works in any city a user picks. Test cities are only for checking the tool; fixes go into the shared code, the skills or the defaults, not into one city's results.

## Finish the baseline model

- [x] **Rent factor far from 1:** warn only. The summary flags it, and the build-city skill says to check costs and cap rate before reporting; a config override needs a stated reason.
- [ ] **Assessed-to-cost by building type.** Measure it against the building type each recent project actually is, not always a wood mid-rise.
- [x] **Flag recent upzonings:** the summary warns when over half of today's feasible units are in zones with no recent market-rate building (`report.idle_capacity_share`).
- [x] **Zoning setup checks:** `load_rules` warns about by-right zones with no size limit at all (`zoning.zones_without_size_limit`); the skill says to confirm each against the code.
- [ ] **Zones flagged by that check in the test cities:** Cincinnati RM-0.7/RM-1.2 (B, T) (names suggest a missing lot-area-per-unit limit), Tulsa CBD, CH, IMX and MX zones, Spokane DTC, South Bend U. Confirm against each code.
- [x] **`left_out` counts:** known-unit projects only, matching the backtest; those with no unit count are reported separately.
- [ ] **Put a unit estimate on the land release channel.** Today the land release channel is descriptive only: it reports which vacant or underused parcels face a higher holding cost and by how much, with no unit number. That's because there is no empirical anchor for how fast squeezed owners sell or build. It is never added to the cost channel headline.
  Open questions: is there evidence (for example from split-rate cities) on how quickly vacant land turns over or gets developed when holding costs rise? If we add an estimate, it should stay a separate number with its own range, not folded into units per year.

- [ ] **Cities with no LVTShift model.** Let `/lvt-build` run where LVTShift has no city model (e.g. Dallas): load parcels and compute the current tax and the revenue-neutral split rates with LVTShift's own logic (its `lvt` functions and the model-city skill's steps), inside LVTBuild, without writing to the LVTShift repo.

## Testing accuracy

Done:
- Backtest over time (`lvtbuild/timetest.py`): model on an older roll vs what got built since; earlier rolls from old values only; projects under construction at the start and rezoned zones set aside.
- Conversion curve built on it: chance of building by margin, vacant lot and project size, fitted per parcel. Why cities' slopes disagreed: mostly vacancy and lot size, not margin.
- Pooling with exclusions: 7 test cities run; 2 qualify (Denver; St. Paul without its rezoned H1/H2 zones). Shared slope 0.19 ± 0.11.
- Coverage: measured in every run; the curve is set to building in modeled zones; zoning setup ranks zones by recent building. Applied to the four low-coverage test cities.

Open:
- [x] **Planned-development overlays:** `zoning.apply_overlay` joins an overlay layer on top of base zones; the setup skill says to use it. Not yet applied to Tulsa (PUD-738 and other legacy PUDs).
- [x] **Planned developments in the headline:** report both. The headline covers modeled zones; a second, labeled estimate scales it by the planned-development share (assuming that building responds like the rest), under the same evidence cap.
- [ ] **Phoenix Downtown Code (Chapter 12, rewritten Dec 2024) and height map:** not available online; about 15% of Phoenix's recent units. Needs a user upload.
- [ ] **Other pathways the screen excludes:** lots with no land value (new plats) and exempt public land later sold.
- [ ] **More qualifying time tests.** Only 2 cities pass (10+ built projects, zoning stable or rezoned zones set aside), so the between-city spread uses a chosen floor. Each new one tightens the shared slope. Look for cities with older rolls and stable zoning.
- [x] **Start-year zoning tables:** `zoning/as_of_<year>/` with `load_rules(city, as_of=year)`; `time_backtest(..., zoning_as_of=, rules_until=)` ends the window two years after the rules changed. Setup steps in the setup-zoning skill.
- [ ] **Re-platted lots.** Values-only earlier rolls drop parcels whose ID changed, which are often the rebuilt ones (Fort Collins: 12 of 15 projects). Let `roll_from_earlier_values` keep earlier parcels with their own geometry when the older data has shapes.
- [ ] **Event tests of the size of the effect.** The time test checks where building happens, not how much more a tax change produces. Candidates: abatement programs starting or ending (closest to the reform), upzonings compared with similar areas that weren't rezoned, and Pennsylvania split-rate history as a sanity check on the overall size.
