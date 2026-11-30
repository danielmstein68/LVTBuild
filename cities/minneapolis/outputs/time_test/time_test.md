# Backtest over time: Minneapolis, MN

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

## 1. Did building come from parcels the model called feasible?

- 73 projects (6,866 units) built; 72 matched to parcels in the earlier roll. Set aside as already under construction at the start: 0.
- On a parcel the model called feasible: 22% of projects, 34% of units.
- On a candidate parcel at all: 64%. Projects on non-candidates, by reason: no_land_value 12, exempt 6, no_by_right_multifamily 3, not_underbuilt 2, no_fit 2, not_housing 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 1%, infeasible 0% (4,060 of 19,118 candidates were feasible).
- Feasible parcels were built 2.6 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **0.70x** the rate of all feasible parcels.
- This city's own slope: **0.19 per point of margin** (robust standard error 0.20; 66 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.188, source: ...}` and `conversion_slope_se: {value: 0.203, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 15,058 | 39 | 0.3% | 166,577 | 1,613 | 0.19 |
| barely (0-1 pt) | 2,806 | 11 | 0.4% | 51,003 | 678 | 0.27 |
| 1-2 pt | 1,006 | 10 | 1.0% | 27,853 | 778 | 0.56 |
| over 2 pt | 248 | 6 | 2.4% | 6,107 | 156 | 0.51 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 3,617 | 20 | 0.6% | 63,149 | 1,114 | 0.35 |
| vacant | 443 | 7 | 1.6% | 21,814 | 498 | 0.46 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| UN3_BFC4 | 1,085 | 2 | 0.2% | 11,846 | 83 | 0.14 |
| CM2_BFC4 | 338 | 2 | 0.6% | 6,796 | 65 | 0.19 |
| DT1_BFC6 | 69 | 1 | 1.4% | 6,275 | 96 | 0.31 |
| CM2_BFC6 | 92 | 1 | 1.1% | 4,923 | 47 | 0.19 |
| UN2_BFI3 | 453 | 0 | 0.0% | 4,505 | 0 | 0.00 |
| UN2_BFI2 | 435 | 0 | 0.0% | 4,478 | 0 | 0.00 |
| CM3_BFT10 | 44 | 0 | 0.0% | 4,474 | 0 | 0.00 |
| RM1_BFC4 | 369 | 0 | 0.0% | 3,805 | 0 | 0.00 |
| DT2_BFC50 | 25 | 2 | 8.0% | 3,322 | 79 | 0.47 |
| CM3_BFT30A | 27 | 2 | 7.4% | 2,902 | 678 | 4.67 |
| UN3_BFC3 | 256 | 2 | 0.8% | 2,651 | 28 | 0.21 |
| CM1_BFC4 | 159 | 0 | 0.0% | 2,488 | 0 | 0.00 |
| CM2_BFT10 | 43 | 0 | 0.0% | 2,436 | 0 | 0.00 |
| DT1_BFC50 | 10 | 0 | 0.0% | 2,187 | 0 | 0.00 |
| CM3_BFC6 | 69 | 4 | 5.8% | 2,040 | 136 | 1.33 |

**Zoning changed after the start year:** Land Use Rezoning Study, effective 2023-07-01: every parcel got a new primary district; 4+ unit buildings newly allowed across most former R1-R2B land, commercial districts widened. This test used today's rules, so its slope is left out of the shared pool.

Caveats: zoning is whatever the earlier roll was joined to, often today's map (later upzonings would make parcels look feasible too early); rents and costs are the config's.
