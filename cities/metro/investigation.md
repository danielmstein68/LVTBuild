# Metro slope: why margin showed no effect, and what fixes it

2026-12-07. Panel: `cities/metro/outputs/panel.parquet` from `fit_slope.py` (rolls
2021-2025, 245,422 parcel-years in the 45 cities with building, 135 built). All fits are
Poisson, errors clustered by parcel, with city and year terms, vacancy and log project size.

## 1. The two neighborhood rent measures don't agree within a city

Within a city and year, log ZIP rent (Zillow ZORI) and log block-group rent (ACS 2020-2024
median gross rent) correlate at 0.09 (parcels whose block group has an ACS rent).
Neighborhood rent is about 60% of the margin's variation within a city
(corr(ZIP margin, flat-rent margin) = 0.62). So most of what separates one parcel's margin
from another's inside a city is a rent difference that at least one free source,
probably both, can't measure at that scale.

## 2. What's left of the margin is confounded by location demand

| Margin used | Slope (per point) |
|---|---|
| ZIP rents (the model's) | -0.02 (0.14) |
| Block-group rents | -0.07 (0.08) |
| Flat rent (no neighborhood variation) | **-0.66 (0.19)** |

With rent variation removed, the margin varies with land and building values, and parcels
on expensive land are built more often: assessed land value carries the demand the rent
measures miss, and in the margin it counts as a cost. An instrumental-variable fit (ZIP
margin instrumented by the block-group margin) was too weak to help (first stage 0.15).

## 3. Holding land value per square foot fixed recovers a positive slope

| Fit | Margin slope | log land $/sq ft |
|---|---|---|
| ZIP margin + land $/sq ft | **+0.20 (0.12)** | +0.73 (0.10) |
| Flat-rent margin + land $/sq ft | +1.00 (0.34) | +0.91 (0.11) |

Vacancy (about +2.0) and size (+0.88) hardly move. With land value as a demand term,
the margin's effect is measured among parcels in equally sought-after locations.

- The ZIP version (+0.20) matches the margin the city runs use, and agrees with the
  earlier four-city pool (0.12 +/- 0.09).
- The flat-rent version (+1.00) measures the cost side alone: building value, envelope
  and taxes, which is what the reform changes. Noise in ZIP rents pulls the ZIP version
  toward zero, so +0.20 is likely a lower bound on the effect of a cost change.

## 4. Building events lost before the fit

Of 311 built parcels found in the rolls (2021-2025), 135 entered as built candidates:
outside apartment zones 63, not underbuilt 34 (old commercial buildings the value test
calls fully used), exempt 29 (mostly public land sold to developers), recent construction
19 (the roll already shows the project starting), no land value or lot area 21 (new plats),
other 10. Not yet recovered.

## Adopted (2026-12-07)

The curve now carries log land value per square foot as a third site term, held at today's
value in both runs. Refit on the panel with net units (as the city runs apply the size
term): slope 0.186 (0.117), vacant 1.95 (0.22), log net units 0.87 (0.05), log land $/sq ft
0.73 (0.09); in `lvtbuild/assumptions.py`. A margin x core-cities term shows no detectable
difference between Minneapolis/St. Paul and the suburbs (-0.04, se 0.22), too noisy to
settle; the between-city spread of 0.15 is kept.

Headlines (base costs): Minneapolis 114 -> 151 units/yr (range 24-283), St. Paul 19 -> 33
(range 0-70).
