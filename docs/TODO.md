# LVTBuild to-do

The goal is a tool that works in any city a user picks. Test cities are only for checking the tool; fixes go into the shared code, the skills or the defaults, not into one city's results.

## Finish the baseline model

- [ ] **Flag a rent factor far from 1.** The summary already warns; decide what the tool should do (warn only, or ask the user to check the cap rate and costs) and put it in the build-city skill.
- [ ] **Assessed-to-cost by building type.** Measure it against the building type each recent project actually is, not always a wood mid-rise.
- [ ] **Flag recent upzonings.** When most of today's feasible capacity is in zones where little was built in the last decade, the city's past pace of building predates its zoning. Detect this in the code and say so in the summary.
- [ ] **Zoning setup checks.** The setup-zoning skill should require floor-area and coverage limits where the code has them, and large-site density limits (`density_applies_above_sqft`), and should flag PUD and downtown zones it can't model.
- [ ] **`left_out` counts:** count only projects with a known unit count, matching the backtest.
- [ ] **Building pace by modeled zone.** Count units built per year only in zones the model covers, so unmodeled zones (PUDs, downtowns) don't inflate the pace.
- [ ] **Put a unit estimate on the land release channel.** Today the land release channel is descriptive only: it reports which vacant or underused parcels face a higher holding cost and by how much, with no unit number. That's because there is no empirical anchor for how fast squeezed owners sell or build. It is never added to the cost channel headline.
  Open questions: is there evidence (for example from split-rate cities) on how quickly vacant land turns over or gets developed when holding costs rise? If we add an estimate, it should stay a separate number with its own range, not folded into units per year.

## Testing accuracy

Done:
- Backtest over time (`lvtbuild/timetest.py`): model on an older roll vs what got built since; earlier rolls from old values only; projects under construction at the start and rezoned zones set aside.
- Conversion curve built on it: chance of building by margin, vacant lot and project size, fitted per parcel. Why cities' slopes disagreed: mostly vacancy and lot size, not margin.
- Pooling with exclusions: 7 test cities run; 2 qualify (Denver; St. Paul without its rezoned H1/H2 zones). Shared slope 0.17 ± 0.13.

Open:
- [x] **Coverage measured and used:** the summary reports what share of recent building is in zones the model covers, the curve is set to the pace in those zones, and the setup-zoning skill now ranks zones by recent building and must classify 90% of recent units, including downtown/form-based zones and `site-specific` planned developments.
- [x] **Coverage-driven zoning applied to the four low-coverage test cities.** Modeled share of recent units: Denver 47% -> 91%, Cincinnati 11% -> 41%, Phoenix 51% -> 54%, Tulsa 64% (unchanged). Planned developments are now `site-specific` everywhere.
- [ ] **Planned-development overlays.** Many PUDs are overlays on a base zone (Tulsa's 341-unit "RS-3" project was built under PUD-738). The zoning join sees only the base zone. The setup skill should join PUD/overlay layers so those parcels count as `site-specific`.
- [ ] **Planned developments in the headline.** In some cities they hold a quarter to over half of recent building (Cincinnati 56%, Phoenix 28%). The headline covers modeled zones only and warns. Decide whether to scale it up, assuming planned-development building responds like the rest.
- [ ] **Phoenix Downtown Code (Chapter 12, rewritten Dec 2024) and height map:** not available online; about 15% of Phoenix's recent units. Needs a user upload.
- [ ] **Other pathways the screen excludes:** lots with no land value (new plats) and exempt public land later sold.
- [ ] **Coverage of where building happens (original note).** In the time tests a large share of new units sat on parcels the model never considers: zones with no rules (Denver: over half of units, in downtown and mixed-use zones left out of setup), planned-development zones created for the project (Cincinnati), lots with no land value, and exempt public land later sold. Each is a pathway the screen excludes; the zoning setup's effort cap is the biggest single one.
- [ ] **More qualifying time tests.** Only 2 cities pass (10+ built projects, zoning stable or rezoned zones set aside), so the between-city spread uses a chosen floor. Each new one tightens the shared slope. Look for cities with older rolls and stable zoning.
- [ ] **Start-year zoning tables.** Let a time test use the rules in force at its start year, so cities that rezoned (Minneapolis, Spokane) can count instead of being left out.
- [ ] **Re-platted lots.** Values-only earlier rolls drop parcels whose ID changed, which are often the rebuilt ones (Fort Collins: 12 of 15 projects). Let `roll_from_earlier_values` keep earlier parcels with their own geometry when the older data has shapes.
- [ ] **Event tests of the size of the effect.** The time test checks where building happens, not how much more a tax change produces. Candidates: abatement programs starting or ending (closest to the reform), upzonings compared with similar areas that weren't rezoned, and Pennsylvania split-rate history as a sanity check on the overall size.
