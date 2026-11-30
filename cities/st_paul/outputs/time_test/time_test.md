# Backtest over time: Saint Paul, MN

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 22 projects (2,010 units) built; 22 matched to parcels in the earlier roll. Set aside as already under construction at the start: 1; on parcels in zones rezoned since the start (H1, H2), left out with those parcels: 0.
- On a parcel the model called feasible: 41% of projects, 37% of units.
- On a candidate parcel at all: 68%. Projects on non-candidates, by reason: no_land_value 5, not_underbuilt 1, exempt 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 1%, infeasible 0% (1,301 of 6,040 candidates were feasible).
- Feasible parcels were built 3.3 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **1.53x** the rate of all feasible parcels.
- This city's own slope: **0.47 per point of margin** (robust standard error 0.50; 21 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.472, source: ...}` and `conversion_slope_se: {value: 0.498, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 4,739 | 11 | 0.2% | 78,133 | 522 | 0.13 |
| barely (0-1 pt) | 1,131 | 9 | 0.8% | 50,058 | 680 | 0.27 |
| 1-2 pt | 170 | 1 | 0.6% | 33,356 | 60 | 0.04 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 982 | 5 | 0.5% | 66,537 | 164 | 0.05 |
| vacant | 319 | 5 | 1.6% | 16,877 | 576 | 0.68 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| RM3 | 173 | 0 | 0.0% | 35,959 | 0 | 0.00 |
| RM2 | 443 | 0 | 0.0% | 12,523 | 0 | 0.00 |
| I1 | 112 | 0 | 0.0% | 8,892 | 0 | 0.00 |
| T2 | 298 | 2 | 0.7% | 8,845 | 254 | 0.57 |
| T3 | 97 | 7 | 7.2% | 5,083 | 389 | 1.53 |
| T4 | 41 | 0 | 0.0% | 3,227 | 0 | 0.00 |
| T3M | 21 | 0 | 0.0% | 2,522 | 0 | 0.00 |
| B2 | 42 | 0 | 0.0% | 1,218 | 0 | 0.00 |
| ITM | 7 | 0 | 0.0% | 1,144 | 0 | 0.00 |
| F5 | 5 | 1 | 20.0% | 800 | 97 | 2.42 |
| IT | 5 | 0 | 0.0% | 702 | 0 | 0.00 |
| T4M | 6 | 0 | 0.0% | 638 | 0 | 0.00 |
| F6 | 4 | 0 | 0.0% | 588 | 0 | 0.00 |
| B3 | 9 | 0 | 0.0% | 297 | 0 | 0.00 |
| F2 | 3 | 0 | 0.0% | 295 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
