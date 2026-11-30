# Backtest over time: Denver, CO

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 180 projects (25,883 units) built; 165 matched to parcels in the earlier roll. Set aside as already under construction at the start: 4.
- On a parcel the model called feasible: 24% of projects, 17% of units.
- On a candidate parcel at all: 50%. Projects on non-candidates, by reason: zone_not_in_rules 71, exempt 8, no_fit 2, not_underbuilt 1, recent_construction 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 3%, infeasible 2% (1,762 of 6,555 candidates were feasible).
- Feasible parcels were built 1.7 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **1.19x** the rate of all feasible parcels.
- This city's own slope: **0.15 per point of margin** (robust standard error 0.14; 138 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.148, source: ...}` and `conversion_slope_se: {value: 0.138, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 4,793 | 84 | 1.8% | 124,636 | 5,082 | 0.82 |
| barely (0-1 pt) | 1,514 | 49 | 3.2% | 100,069 | 2,892 | 0.58 |
| 1-2 pt | 246 | 5 | 2.0% | 23,196 | 127 | 0.11 |
| over 2 pt | 2 | 0 | 0.0% | 1,016 | 0 | 0.00 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 1,165 | 31 | 2.7% | 76,288 | 1,191 | 0.31 |
| vacant | 597 | 23 | 3.9% | 47,993 | 1,828 | 0.76 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| M-RX-5 | 246 | 0 | 0.0% | 19,733 | 0 | 0.00 |
| I-MX-3 | 185 | 2 | 1.1% | 19,216 | 23 | 0.02 |
| C-MU-30 | 47 | 4 | 8.5% | 15,467 | 519 | 0.67 |
| E-MX-3 | 226 | 0 | 0.0% | 11,242 | 0 | 0.00 |
| C-MU-20 | 76 | 3 | 3.9% | 10,755 | 478 | 0.89 |
| C-MX-5 | 153 | 12 | 7.8% | 9,337 | 548 | 1.17 |
| U-MX-3 | 222 | 12 | 5.4% | 8,260 | 239 | 0.58 |
| U-MS-3 | 254 | 7 | 2.8% | 7,059 | 152 | 0.43 |
| S-MX-3 | 52 | 0 | 0.0% | 5,798 | 0 | 0.00 |
| C-MX-8 | 32 | 8 | 25.0% | 4,053 | 850 | 4.20 |
| C-MX-12 | 18 | 0 | 0.0% | 3,731 | 0 | 0.00 |
| R-MU-20 | 76 | 0 | 0.0% | 2,485 | 0 | 0.00 |
| S-MU-3 | 41 | 1 | 2.4% | 1,936 | 57 | 0.59 |
| G-MX-3 | 51 | 4 | 7.8% | 1,241 | 113 | 1.82 |
| D-C | 16 | 0 | 0.0% | 884 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
