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

Done: backtest over time (`lvtbuild/timetest.py`) and the conversion curve built on it; 7 test cities run, 4 with enough building to fit a slope (pooled 0.26 ± 0.21, between-city spread 0.36). Open:

- [ ] **Coverage of where building happens.** In the time tests a large share of new units sat on parcels the model never considers: zones with no rules (Denver: over half of units, in downtown and mixed-use zones left out of setup), planned-development zones created for the project (Cincinnati), lots with no land value, and exempt public land later sold. Each is a pathway the screen excludes; the zoning setup's effort cap is the biggest single one.
- [ ] **Zoning as of the start year.** Time tests use today's zoning map, so later upzonings make parcels look buildable too early (Spokane, Charlottesville). Support an older rules table / map in the time test, or set aside zones changed since.
- [ ] **Re-platted lots.** Values-only earlier rolls drop parcels whose ID changed, which are often the rebuilt ones (Fort Collins: 12 of 15 projects). Let `roll_from_earlier_values` keep earlier parcels with their own geometry when the older data has shapes.
- [ ] **Why cities' slopes disagree.** Denver shows no relation between margin and building; St. Paul a strong one. Check whether it is data (Denver's unmodeled zones) or real (different markets), before relying on the shared slope.
- [ ] **More time tests.** Every city with at least 10 built projects tightens the shared slope.

- [ ] **Backtest over time.** Run the model as of an earlier year (e.g. 2019) and compare with what was built afterwards (e.g. 2020–2025). Feasible doesn't mean built: most feasible parcels sit unbuilt for years, so a feasible parcel left empty is not an error. The questions:
  1. **Did building come from parcels the model called feasible?** Of the projects built afterwards, what share sat on parcels the model said penciled at the start? Many on "infeasible" parcels means the pro forma is wrong.
  2. **Were feasible parcels built more often?** Compare build rates on feasible and infeasible parcels; a good model shows a large gap even if both rates are small.
  3. **Do feasible parcels get built at the same rate?** The headline assumes newly feasible parcels convert at the same rate as today's feasible parcels. Compare rates across recently legalized vs long-legal zones, occupied vs vacant lots, and barely-penciling vs comfortable parcels. If marginal parcels convert much more slowly, the headline is overstated.

  Needs the earlier year's assessment roll (many counties publish yearly rolls). Where there isn't one, work out how to approximate the earlier state of parcels built since.

- [ ] **Talk through how to test the model's accuracy in general.** For example: is a low headline right because some lots convert slowly, or wrong because building hasn't caught up with recent zoning? Ideas to discuss:
  - cities not used in tuning;
  - before/after tests where zoning or taxes changed;
  - Pennsylvania split-rate history;
  - calibrating on older years and predicting recent ones.
