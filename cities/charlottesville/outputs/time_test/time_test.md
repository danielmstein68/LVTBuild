# Backtest over time: Charlottesville, VA

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 5 projects (298 units) built; 5 matched to parcels in the earlier roll. Set aside as already under construction at the start: 0.
- On a parcel the model called feasible: 20% of projects, 6% of units.
- On a candidate parcel at all: 60%. Projects on non-candidates, by reason: not_underbuilt 2.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 0%, infeasible 0% (375 of 3,283 candidates were feasible).
- Feasible parcels were built 3.9 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **1.00x** the rate of all feasible parcels.
- Too little building to fit the city's own slope (3 projects on candidate parcels; at least 10 needed).

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 2,908 | 2 | 0.1% | 63,482 | 78 | 0.02 |
| barely (0-1 pt) | 375 | 1 | 0.3% | 16,213 | 18 | 0.02 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 298 | 0 | 0.0% | 13,336 | 0 | 0.00 |
| vacant | 77 | 1 | 1.3% | 2,877 | 18 | 0.13 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| RX-3 | 101 | 0 | 0.0% | 3,605 | 0 | 0.00 |
| CX-5 | 94 | 0 | 0.0% | 3,586 | 0 | 0.00 |
| CX-3 | 40 | 1 | 2.5% | 1,901 | 18 | 0.19 |
| NX-3 | 30 | 0 | 0.0% | 1,840 | 0 | 0.00 |
| RX-5 | 42 | 0 | 0.0% | 1,822 | 0 | 0.00 |
| CX-8 | 10 | 0 | 0.0% | 1,471 | 0 | 0.00 |
| NX-5 | 7 | 0 | 0.0% | 883 | 0 | 0.00 |
| NX-10 | 7 | 0 | 0.0% | 804 | 0 | 0.00 |
| R-B | 25 | 0 | 0.0% | 143 | 0 | 0.00 |
| R-C | 18 | 0 | 0.0% | 126 | 0 | 0.00 |
| CM | 1 | 0 | 0.0% | 32 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
