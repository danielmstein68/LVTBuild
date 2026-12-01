# Backtest over time: College Station, TX

The model was run on the 2019 assessment roll, calibrated on projects finished before 2019, and compared with the market-rate projects finished 2019–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

Zoning: the map and rules in force in 2019. Zones whose 2019 rules couldn't be found (REZONED_SINCE_2019) are left out, with 3 projects on them. 100% of the matched units are in zones whose rules were inferred rather than read from the code in force (`confidence` in the rules table).

## 1. Did building come from parcels the model called feasible?

- 8 projects (2,351 units) built; 6 matched to parcels in the earlier roll. Set aside as already under construction at the start: 0.
- On a parcel the model called feasible: 0% of projects, 0% of units.
- On a candidate parcel at all: 50%. Projects on non-candidates, by reason: no_land_value 2, no_by_right_multifamily 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 0%, infeasible 1% (125 of 650 candidates were feasible).
- Feasible parcels were built – (no comparison possible).

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at – (too few).
- Too little building to fit the city's own slope (3 projects on candidate parcels; at least 10 needed).

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 525 | 3 | 0.6% | 8,446 | 1,015 | 1.72 |
| barely (0-1 pt) | 125 | 0 | 0.0% | 4,729 | 0 | 0.00 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| vacant | 42 | 0 | 0.0% | 2,552 | 0 | 0.00 |
| has a building | 83 | 0 | 0.0% | 2,177 | 0 | 0.00 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| MF | 36 | 0 | 0.0% | 2,417 | 0 | 0.00 |
| R - 6 | 48 | 0 | 0.0% | 945 | 0 | 0.00 |
| NG - 2 | 5 | 0 | 0.0% | 678 | 0 | 0.00 |
| NG - 3 | 31 | 0 | 0.0% | 520 | 0 | 0.00 |
| MU | 1 | 0 | 0.0% | 130 | 0 | 0.00 |
| NG - 1 | 4 | 0 | 0.0% | 39 | 0 | 0.00 |

Caveats: rents and costs are the config's.
