# Backtest over time: Spokane, WA

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 45 projects (1,984 units) built; 12 matched to parcels in the earlier roll. Set aside as already under construction at the start: 0; on parcels in zones rezoned since the start (R1, R2, RMF*, RHD*), left out with those parcels: 10.
- On a parcel the model called feasible: 25% of projects, 33% of units.
- On a candidate parcel at all: 58%. Projects on non-candidates, by reason: not_underbuilt 4, zone_not_in_rules 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 0%, infeasible 0% (999 of 3,048 candidates were feasible).
- Feasible parcels were built 1.5 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **0.31x** the rate of all feasible parcels.
- Too little building to fit the city's own slope (7 projects on candidate parcels; at least 10 needed).

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 2,049 | 4 | 0.2% | 51,377 | 113 | 0.04 |
| barely (0-1 pt) | 900 | 1 | 0.1% | 29,196 | 26 | 0.02 |
| over 2 pt | 46 | 1 | 2.2% | 3,438 | 66 | 0.38 |
| 1-2 pt | 53 | 1 | 1.9% | 1,813 | 7 | 0.08 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 678 | 0 | 0.0% | 21,701 | 0 | 0.00 |
| vacant | 321 | 3 | 0.9% | 12,746 | 99 | 0.16 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| GC-70 | 182 | 0 | 0.0% | 10,431 | 0 | 0.00 |
| CB-55 | 157 | 0 | 0.0% | 5,194 | 0 | 0.00 |
| CC2-DC | 114 | 0 | 0.0% | 4,136 | 0 | 0.00 |
| O-35 | 140 | 1 | 0.7% | 3,790 | 7 | 0.04 |
| CC2-EC | 95 | 0 | 0.0% | 1,767 | 0 | 0.00 |
| NR-35 | 41 | 0 | 0.0% | 1,611 | 0 | 0.00 |
| CC1-DC | 44 | 0 | 0.0% | 1,461 | 0 | 0.00 |
| CC4-DC | 58 | 1 | 1.7% | 1,288 | 66 | 1.02 |
| GC-150 | 37 | 0 | 0.0% | 987 | 0 | 0.00 |
| DTU | 17 | 0 | 0.0% | 814 | 0 | 0.00 |
| CC1-NC | 41 | 0 | 0.0% | 775 | 0 | 0.00 |
| GC-75 | 16 | 0 | 0.0% | 579 | 0 | 0.00 |
| CC1-EC | 18 | 0 | 0.0% | 532 | 0 | 0.00 |
| CC4-EC | 21 | 0 | 0.0% | 321 | 0 | 0.00 |
| OR-35 | 9 | 0 | 0.0% | 251 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
