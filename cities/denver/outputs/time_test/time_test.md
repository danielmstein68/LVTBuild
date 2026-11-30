# Backtest over time: Denver, CO

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 180 projects (25,883 units) built; 165 matched to parcels in the earlier roll. Set aside as already under construction at the start: 4.
- On a parcel the model called feasible: 40% of projects, 37% of units.
- On a candidate parcel at all: 82%. Projects on non-candidates, by reason: exempt 11, zone_not_in_rules 10, no_by_right_multifamily 3, no_fit 2, not_underbuilt 1, recent_construction 1, not_housing 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 4%, infeasible 2% (2,288 of 8,325 candidates were feasible).
- Feasible parcels were built 1.8 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **1.02x** the rate of all feasible parcels.
- This city's own slope: **0.17 per point of margin** (robust standard error 0.11; 238 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.170, source: ...}` and `conversion_slope_se: {value: 0.113, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 6,037 | 143 | 2.4% | 192,234 | 11,865 | 1.23 |
| barely (0-1 pt) | 1,921 | 78 | 4.1% | 145,335 | 5,813 | 0.80 |
| 1-2 pt | 364 | 17 | 4.7% | 42,177 | 1,578 | 0.75 |
| over 2 pt | 3 | 0 | 0.0% | 1,055 | 0 | 0.00 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 1,537 | 53 | 3.4% | 109,981 | 2,514 | 0.46 |
| vacant | 751 | 42 | 5.6% | 78,586 | 4,877 | 1.24 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| I-MX-3 | 218 | 2 | 0.9% | 21,588 | 23 | 0.02 |
| M-RX-5 | 246 | 0 | 0.0% | 19,733 | 0 | 0.00 |
| C-MU-30 | 53 | 4 | 7.5% | 17,277 | 519 | 0.60 |
| E-MX-3 | 239 | 0 | 0.0% | 12,365 | 0 | 0.00 |
| I-MX-5 | 91 | 5 | 5.5% | 11,299 | 182 | 0.32 |
| C-MU-20 | 78 | 3 | 3.8% | 11,001 | 478 | 0.87 |
| C-MX-5 | 171 | 13 | 7.6% | 10,084 | 579 | 1.15 |
| U-MX-3 | 236 | 13 | 5.5% | 8,686 | 364 | 0.84 |
| U-MS-3 | 263 | 7 | 2.7% | 7,346 | 152 | 0.41 |
| S-MX-3 | 57 | 0 | 0.0% | 6,003 | 0 | 0.00 |
| M-IMX-12 | 17 | 1 | 5.9% | 5,961 | 135 | 0.45 |
| C-MX-16 | 22 | 2 | 9.1% | 5,855 | 206 | 0.71 |
| I-MX-8 | 21 | 1 | 4.8% | 5,497 | 397 | 1.44 |
| C-MX-8 | 34 | 9 | 26.5% | 4,733 | 870 | 3.67 |
| C-MX-12 | 21 | 0 | 0.0% | 3,793 | 0 | 0.00 |

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
