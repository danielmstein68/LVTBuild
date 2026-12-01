# Backtest over time: Saint Paul, MN

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

Zoning: the map and rules in force in 2021. Zones whose 2021 rules couldn't be found (F1, F2, F3, F4, F5, F6) are left out, with 1 projects on them. 92% of the matched units are in zones whose rules were inferred rather than read from the code in force (`confidence` in the rules table). They were replaced in 2023, so the window ends in 2025 (2 years later, the time from permit to finished building).

## 1. Did building come from parcels the model called feasible?

- 21 projects (1,913 units) built; 21 matched to parcels in the earlier roll. Set aside as already under construction at the start: 1.
- On a parcel the model called feasible: 33% of projects, 33% of units.
- On a candidate parcel at all: 62%. Projects on non-candidates, by reason: no_land_value 5, not_underbuilt 2, exempt 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 1%, infeasible 0% (1,400 of 6,566 candidates were feasible).
- Feasible parcels were built 2.7 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **1.54x** the rate of all feasible parcels.
- This city's own slope: **0.13 per point of margin** (robust standard error 0.54; 19 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.132, source: ...}` and `conversion_slope_se: {value: 0.539, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 5,166 | 11 | 0.2% | 64,866 | 522 | 0.16 |
| barely (0-1 pt) | 1,204 | 7 | 0.6% | 51,459 | 572 | 0.22 |
| 1-2 pt | 196 | 1 | 0.5% | 36,057 | 60 | 0.03 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 1,033 | 5 | 0.5% | 70,581 | 164 | 0.05 |
| vacant | 367 | 3 | 0.8% | 16,935 | 468 | 0.55 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| RM3 | 174 | 0 | 0.0% | 35,998 | 0 | 0.00 |
| RM2 | 398 | 0 | 0.0% | 14,805 | 0 | 0.00 |
| I1 | 141 | 0 | 0.0% | 12,154 | 0 | 0.00 |
| T2 | 351 | 1 | 0.3% | 7,384 | 243 | 0.66 |
| T3 | 99 | 6 | 6.1% | 5,630 | 309 | 1.10 |
| T4 | 43 | 0 | 0.0% | 3,324 | 0 | 0.00 |
| T3M | 24 | 0 | 0.0% | 2,784 | 0 | 0.00 |
| B2 | 57 | 1 | 1.8% | 1,976 | 80 | 0.81 |
| ITM | 5 | 0 | 0.0% | 816 | 0 | 0.00 |
| IT | 6 | 0 | 0.0% | 721 | 0 | 0.00 |
| T4M | 6 | 0 | 0.0% | 613 | 0 | 0.00 |
| B3 | 11 | 0 | 0.0% | 361 | 0 | 0.00 |
| RM1 | 29 | 0 | 0.0% | 313 | 0 | 0.00 |
| T1 | 16 | 0 | 0.0% | 280 | 0 | 0.00 |
| B5 | 6 | 0 | 0.0% | 253 | 0 | 0.00 |

Caveats: rents and costs are the config's.
