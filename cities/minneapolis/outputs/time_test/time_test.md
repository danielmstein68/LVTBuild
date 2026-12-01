# Backtest over time: Minneapolis, MN

The model was run on the 2021 assessment roll, calibrated on projects finished before 2021, and compared with the market-rate projects finished 2021–2025. Feasible does not mean built: most feasible parcels stay unbuilt for years, so a feasible parcel left empty is not an error.

Zoning: the map and rules in force in 2021. Zones whose 2021 rules couldn't be found (I1_*, I2_*, I3_*) are left out, with 10 projects on them. They were replaced in 2023, so the window ends in 2025 (2 years later, the time from permit to finished building).

## 1. Did building come from parcels the model called feasible?

- 63 projects (5,760 units) built; 62 matched to parcels in the earlier roll. Set aside as already under construction at the start: 0.
- On a parcel the model called feasible: 18% of projects, 35% of units.
- On a candidate parcel at all: 45%. Projects on non-candidates, by reason: no_by_right_multifamily 13, no_land_value 10, exempt 6, not_underbuilt 2, no_fit 2, not_housing 1.

## 2. Were feasible parcels built more often?

- Share built over the period: feasible 1%, infeasible 1% (1,335 of 4,399 candidates were feasible).
- Feasible parcels were built 1.6 times as often.

## 3. Do feasible parcels get built at the same rate?

The headline's conversion curve assumes building gets more likely the more a parcel clears the threshold.

- Barely-feasible parcels converted at **0.80x** the rate of all feasible parcels.
- This city's own slope: **0.08 per point of margin** (robust standard error 0.18; 39 built parcels). To use it, add to the city's config: `conversion_slope: {value: 0.076, source: ...}` and `conversion_slope_se: {value: 0.180, source: ...}`; it is blended with the shared slope by precision.

By how far the parcel cleared the threshold (all candidates):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| infeasible | 3,064 | 23 | 0.8% | 65,909 | 1,296 | 0.39 |
| barely (0-1 pt) | 863 | 11 | 1.3% | 23,685 | 491 | 0.41 |
| 1-2 pt | 303 | 1 | 0.3% | 20,272 | 605 | 0.60 |
| over 2 pt | 169 | 4 | 2.4% | 4,114 | 144 | 0.70 |

Feasible parcels, vacant or with a building:

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| has a building | 1,029 | 12 | 1.2% | 32,578 | 1,022 | 0.63 |
| vacant | 306 | 4 | 1.3% | 15,493 | 219 | 0.28 |

Feasible parcels by zone (largest 15 by feasible units):

| Group | Parcels | Built | Share built | Model units | Units built | Built per year per 100 model units |
| --- | --- | --- | --- | --- | --- | --- |
| B4N_BFC6 | 60 | 1 | 1.7% | 4,905 | 96 | 0.39 |
| B4-2_BFC50 | 20 | 0 | 0.0% | 3,766 | 0 | 0.00 |
| C3A_BFT10 | 29 | 0 | 0.0% | 2,956 | 0 | 0.00 |
| R4_BFC4 | 289 | 0 | 0.0% | 2,891 | 0 | 0.00 |
| R5_BFC4 | 137 | 3 | 2.2% | 2,296 | 132 | 1.15 |
| B4N_BFT30 | 28 | 0 | 0.0% | 2,094 | 0 | 0.00 |
| C1_BFC4 | 96 | 1 | 1.0% | 2,068 | 16 | 0.15 |
| C2_BFC4 | 42 | 0 | 0.0% | 2,036 | 0 | 0.00 |
| C2_BFC6 | 35 | 0 | 0.0% | 1,905 | 0 | 0.00 |
| C3A_BFC6 | 22 | 0 | 0.0% | 1,741 | 0 | 0.00 |
| C3S_BFT10 | 10 | 0 | 0.0% | 1,466 | 0 | 0.00 |
| C2_BFT10 | 20 | 0 | 0.0% | 1,464 | 0 | 0.00 |
| R3_BFC4 | 81 | 0 | 0.0% | 1,297 | 0 | 0.00 |
| C3A_BFT30 | 12 | 1 | 8.3% | 1,225 | 73 | 1.19 |
| B4N_BFT10 | 16 | 0 | 0.0% | 1,115 | 0 | 0.00 |

Caveats: rents and costs are the config's.
