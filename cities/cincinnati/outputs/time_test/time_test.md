# Backtest over time: Cincinnati, OH

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 28 projects (2,981 units) built; 20 matched to parcels in the earlier roll. Set aside as already under construction at the start: 1.
- On a parcel the model called feasible: 5% of projects, 7% of units.
- On a candidate parcel at all: 5%. Projects on non-candidates, by reason: no_by_right_multifamily 10, zone_not_in_rules 6, no_land_value 3.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 0%, infeasible 0% (1,675 of 6,319 candidates were feasible).
- Feasible parcels were built – (no comparison possible).

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **1.54x** the rate of all feasible parcels.
- Too little building to fit the city's own slope (1 projects on candidate parcels; at least 10 needed).

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 4,644 | 0 | 0.0% | 52,782 | 0 | 0.00 |
| barely (0-1 pt) | 1,156 | 1 | 0.1% | 16,294 | 155 | 0.19 |
| over 2 pt | 247 | 0 | 0.0% | 4,954 | 0 | 0.00 |
| 1-2 pt | 272 | 0 | 0.0% | 3,825 | 0 | 0.00 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 748 | 0 | 0.0% | 12,722 | 0 | 0.00 |
| vacant | 927 | 1 | 0.1% | 12,351 | 155 | 0.25 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| RM-2.0 | 113 | 0 | 0.0% | 2,376 | 0 | 0.00 |
| CC-M-T | 109 | 0 | 0.0% | 2,318 | 0 | 0.00 |
| CC-P-T | 166 | 1 | 0.6% | 2,300 | 155 | 1.35 |
| RF-R | 112 | 0 | 0.0% | 1,955 | 0 | 0.00 |
| CC-A | 130 | 0 | 0.0% | 1,808 | 0 | 0.00 |
| CC-A-T | 34 | 0 | 0.0% | 1,673 | 0 | 0.00 |
| RM-1.2-T | 95 | 0 | 0.0% | 1,461 | 0 | 0.00 |
| UM-T | 48 | 0 | 0.0% | 1,236 | 0 | 0.00 |
| CC-M-B | 105 | 0 | 0.0% | 1,106 | 0 | 0.00 |
| RM-0.7-T | 124 | 0 | 0.0% | 922 | 0 | 0.00 |
| CC-M | 36 | 0 | 0.0% | 896 | 0 | 0.00 |
| CN-P-T | 70 | 0 | 0.0% | 852 | 0 | 0.00 |
| RF-R-MH | 9 | 0 | 0.0% | 737 | 0 | 0.00 |
| CN-M-B | 74 | 0 | 0.0% | 649 | 0 | 0.00 |
| IR | 29 | 0 | 0.0% | 574 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
