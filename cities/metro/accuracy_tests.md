# Accuracy tests

## Test 1: does margin predict building out of sample? (2026-12-07)

`oos_test.py`, on the metro panel (`outputs/panel.parquet`). The curve is fitted on early
years and used to predict, parcel by parcel, which candidates got a new market-rate 5+
unit permit in later years. Each test year's level is set so predictions add up to that
year's actual permits (as the city runs set the level to a pace), so the test is about
where building lands. Compared against the same curve without margin (vacancy, net units,
land value per square foot, city terms). Cities with no training-year building are left
out of the test (their city term is unknown). Results in
`outputs/oos_<train>_to_<test>.json`.

| | Train 2021-2022, test 2023-2025 | Train 2021-2023, test 2024-2025 |
|---|---|---|
| Training slope (per point) | 0.02 (0.16) | 0.07 (0.14) |
| Test permits on candidate parcels | 36 (22 more in cities with no training building) | 31 (9 more) |
| Log-likelihood, full minus no-margin | **+0.18 (90%: +0.02 to +0.36)** | +0.48 (90%: -0.18 to +1.08) |
| Permits on top 10% of predicted parcels | 78% vs 78% | 87% vs 84% |
| Slope that best fits the test years (other terms from training) | **0.41 (90%: 0.14 to 0.67)** | 0.26 (90%: -0.03 to 0.55) |

By margin band (train 2021-2023, test 2024-2025): parcels more than 1 point over the
threshold got 6 permits against 3.9 predicted by the full curve and 3.5 by the no-margin
curve; below -2 points, 0 against about 1.

## What it means

- **Margin is not rejected.** Out of sample it adds a small improvement over the
  no-margin curve, clearly positive in one split and inconclusive in the other. With
  31-36 test permits, the test can't do better than that.
- **Location does most of the predicting.** Both curves put 78-87% of later permits on
  the top tenth of parcels: vacancy, project size, land value and city carry it.
- **The slope looks steeper in the slow market.** Margin barely mattered in 2021-2022
  (cheap money, most things got built) and clearly mattered in 2023-2025 (0.26-0.41
  against 0.19 fitted on all five years). If that holds, the reform's effect per unit of
  building is larger in today's market, while the pace is far lower: the two labeled
  headlines don't simply scale with pace.
- Too few test permits to fit a separate slope by market period with confidence; more
  roll years (pre-2021, or 2026 when published) would settle it.

## Test 2: is the rent calibration stable? (2026-12-07)

`cities/rent_holdout.py`, results in `cities/rent_holdout.json`. Each city's rent level
is set so half its recent market-rate projects, re-run as vacant lots, pencil today;
judged on those same projects, half pencil by construction. Here the projects are split
by permit year, the factor is calibrated on one cohort, and the other cohort's share
that pencils at that factor is reported. Bar: near half (35-65%).

| | Factor, 2016-2020 projects | Factor, 2021-2025 projects | Held-out share penciling |
|---|---|---|---|
| Minneapolis (100 / 52 projects) | 1.173 | 1.196 | 42% of 2021-2025; 53% of 2016-2020 |
| St. Paul (27 / 21 projects) | 1.322 | 1.334 | 43%; 52% |

**Passes.** The factor barely moves between cohorts (by 0.01-0.02), so the calibration
captures something stable about each city rather than fitting noise. The flip side: the
20-33% gap between the model's inputs and what recent building implies is systematic,
not random. Rents, costs or the cap rate are off by a steady amount in each city, which
is what step 4 (local costs, new-building rents) should find and fix.

## Test 3: which input is the rent factor standing in for? (2026-12-07)

The rent factor (1.19 Minneapolis, 1.33 St. Paul) is stable (test 2) but could be
correcting rents, hard costs or the cap rate.

**Free local evidence doesn't settle it.**
- Rents: Class A buildings traded at about $236,000 a unit in Q2 2025 (broker, via
  KeyCrew). At a 4.75-5.5% cap rate, with the model's vacancy, operating costs and
  Minneapolis's 18.99 tax rate, that value supports a rent of about $1,740-1,880 a month,
  close to the model's uncalibrated $1,924. So rents look about right for existing buildings.
- Costs: a developer quoted $320,000-340,000 a unit for a 4-5 story building (Axios, June
  2025) and a Minnesota Multifamily Council post about $300,000 for wood frame, against
  the model's $347,000 before land. Neither page could be read to confirm whether the
  figures include soft costs and land. Permit construction values (median $167,000 a unit
  in Minneapolis, 2016-2025) are likely computed from the ICC valuation table, not from
  contracts, so they aren't independent.
- TIF: recalibrating without TIF projects leaves both factors unchanged
  (`cities/rent_tif_check.py`, `rent_tif_check.json`); TIF isn't the explanation.

**It matters which input it is** (`cities/attribution_check.py`, `attribution_check.json`):
hard costs lowered and the rent factor recalibrated.

| | Hard costs | Rent factor | Units/yr, normal market (range) | Today's market |
|---|---|---|---|---|
| Minneapolis | as now | 1.19 | 151 (24-282) | 8 |
| | -15% | 1.05 | 192 (51-345) | 10 |
| | -25% | 0.95 | 215 (55-393) | 11 |
| St. Paul | as now | 1.33 | 34 (0-70) | 12 |
| | -15% | 1.18 | 40 (0-84) | 14 |
| | -25% | 1.08 | 45 (0-95) | 16 |

If costs rather than rents are what's off, the reform's tax cut is a bigger share of a
cheaper building and the headline is 25-40% higher. The current setup (correct costs,
higher rents) gives the lowest of these. Settling it needs a local hard-cost source that
can be cited: contract costs for recent Twin Cities apartment buildings, or a
user-supplied cost file (CLAUDE.md: paid data enters as a user-supplied file).

## Test 1 again, after recovering lost events (2026-12-07)

The panel now includes vacant public land (screened like other land, with its own term
in the fit; untaxed parcels without an assessed land value get one imputed from their
taxable neighbors, `metro.impute_land_values`) and uses a 1.5x underbuilt cutoff
(measured: `outputs/lost_events.json`). Built observations: 135 -> 151. Full fit: slope
0.208 (0.102), vacant 1.97, log net units 0.86, log land $/sq ft 0.71, public land -0.78
(0.41).

| | Train 2021-2022, test 2023-2025 | Train 2021-2023, test 2024-2025 |
|---|---|---|
| Test permits | 39 (24 more in cities with no training building) | 35 (10 more) |
| Training slope | 0.02 (0.13) | 0.08 (0.12) |
| Log-likelihood, full minus no-margin | **+0.31 (90%: +0.11 to +0.49)** | **+0.85 (90%: +0.11 to +1.55)** |
| Permits on top 10% of predicted parcels | 82% vs 82% | 83% vs 86% |

**Margin now passes in both splits**: out of sample, the curve with margin predicts
where later building lands better than the same curve without it, with 90% intervals
above zero. The effect is still small next to location, and the early-years slope is
still near zero, so the steeper slope in the slow market (test 1) stands.

Still lost: about 36 built parcels with no assessed values yet (new plats, created
right before building), and about 25 that the roll already shows under construction.
