# Backtest over time: Spokane, WA

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2024. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

Zoning: the map and rules in force in 2021. Zones whose 2021 rules couldn't be found (CA1, CA2, CA3, CA4) are left out, with 1 projects on them. They were replaced in 2022, so the window ends in 2024 (2 years later, the time from permit to finished building) instead of 2025.

## 1. Did building come from parcels the model called feasible?

- 51 projects (2,050 units) built; 20 matched to parcels in the earlier roll. Set aside as already under construction at the start: 0.
- On a parcel the model called feasible: 10% of projects, 8% of units.
- On a candidate parcel at all: 55%. Projects on non-candidates, by reason: not_underbuilt 5, no_by_right_multifamily 4.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 0%, infeasible 0% (1,501 of 5,475 candidates were feasible).
- Feasible parcels were built 0.6 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **0.95x** the rate of all feasible parcels.
- This city's own slope: **0.02 per point of margin** (robust standard error 0.22; 11 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.020, source: ...}` and `conversion_slope_se: {value: 0.216, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 3,974 | 9 | 0.2% | 37,804 | 173 | 0.11 |
| barely (0-1 pt) | 1,198 | 1 | 0.1% | 20,390 | 26 | 0.03 |
| 1-2 pt | 225 | 1 | 0.4% | 2,513 | 7 | 0.07 |
| over 2 pt | 78 | 0 | 0.0% | 1,783 | 0 | 0.00 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 903 | 0 | 0.0% | 13,008 | 0 | 0.00 |
| vacant | 598 | 2 | 0.3% | 11,678 | 33 | 0.07 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| GC-70 | 211 | 0 | 0.0% | 7,445 | 0 | 0.00 |
| RMF | 380 | 0 | 0.0% | 3,958 | 0 | 0.00 |
| CB-55 | 165 | 0 | 0.0% | 3,418 | 0 | 0.00 |
| O-35 | 164 | 1 | 0.6% | 2,943 | 7 | 0.06 |
| NR-35 | 51 | 0 | 0.0% | 1,200 | 0 | 0.00 |
| GC-150 | 84 | 0 | 0.0% | 1,019 | 0 | 0.00 |
| RHD-35 | 62 | 0 | 0.0% | 961 | 0 | 0.00 |
| CC2-DC | 77 | 0 | 0.0% | 779 | 0 | 0.00 |
| DTU | 52 | 0 | 0.0% | 775 | 0 | 0.00 |
| CC1-DC | 55 | 0 | 0.0% | 495 | 0 | 0.00 |
| RHD-55 | 8 | 0 | 0.0% | 327 | 0 | 0.00 |
| OR-35 | 10 | 0 | 0.0% | 234 | 0 | 0.00 |
| CC4-DC | 34 | 0 | 0.0% | 225 | 0 | 0.00 |
| CC1-EC | 26 | 0 | 0.0% | 217 | 0 | 0.00 |
| CC1-NC | 38 | 0 | 0.0% | 213 | 0 | 0.00 |

Caveats: rents and costs are the config's.
