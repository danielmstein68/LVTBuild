# Backtest over time: Cincinnati, OH

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 28 projects (2,981 units) built; 20 matched to parcels in the earlier roll. Set aside as already under construction at the start: 1.
- On a parcel the model called feasible: 15% of projects, 23% of units.
- On a candidate parcel at all: 20%. Projects on non-candidates, by reason: no_by_right_multifamily 10, no_land_value 5, not_underbuilt 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 0%, infeasible 0% (3,002 of 6,970 candidates were feasible).
- Feasible parcels were built 4.0 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **0.77x** the rate of all feasible parcels.
- Too little building to fit the city's own slope (4 projects on candidate parcels; at least 10 needed).

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 3,968 | 1 | 0.0% | 45,804 | 171 | 0.07 |
| barely (0-1 pt) | 1,807 | 1 | 0.1% | 31,020 | 264 | 0.17 |
| 1-2 pt | 790 | 2 | 0.3% | 9,902 | 271 | 0.55 |
| over 2 pt | 405 | 0 | 0.0% | 7,771 | 0 | 0.00 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 1,630 | 0 | 0.0% | 28,850 | 0 | 0.00 |
| vacant | 1,372 | 3 | 0.2% | 19,843 | 535 | 0.54 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| RM-2.0 | 256 | 0 | 0.0% | 4,490 | 0 | 0.00 |
| CC-P-T | 309 | 1 | 0.3% | 4,193 | 155 | 0.74 |
| CC-M-T | 187 | 0 | 0.0% | 3,820 | 0 | 0.00 |
| CC-A-T | 77 | 0 | 0.0% | 3,021 | 0 | 0.00 |
| CC-A | 178 | 0 | 0.0% | 2,711 | 0 | 0.00 |
| DD-F9-H750 | 89 | 0 | 0.0% | 2,619 | 0 | 0.00 |
| RF-R | 120 | 0 | 0.0% | 2,140 | 0 | 0.00 |
| RM-1.2 | 200 | 0 | 0.0% | 2,050 | 0 | 0.00 |
| RM-1.2-T | 122 | 0 | 0.0% | 1,854 | 0 | 0.00 |
| CC-M-B | 143 | 0 | 0.0% | 1,757 | 0 | 0.00 |
| UM-T | 68 | 0 | 0.0% | 1,405 | 0 | 0.00 |
| RM-2.0-MH | 93 | 0 | 0.0% | 1,340 | 0 | 0.00 |
| CN-P-T | 99 | 0 | 0.0% | 1,314 | 0 | 0.00 |
| DD-F5-H750 | 18 | 0 | 0.0% | 1,174 | 0 | 0.00 |
| CC-M | 56 | 0 | 0.0% | 1,141 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
