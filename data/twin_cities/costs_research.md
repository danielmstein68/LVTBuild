# Twin Cities hard costs: sources checked (2026-12-08)

`base_costs.csv` here replaces the national defaults for Minneapolis and St. Paul
(`cost_file` in each config). Why: the rent calibration needed rents 19% (Minneapolis)
and 33% (St. Paul) above Zillow's for half of recent projects to pencil, and with free
data we couldn't tell whether rents or costs were off (cities/metro/accuracy_tests.md,
test 3). Local evidence says the national costs were high for taller buildings.

## The source used

Street Level Advisors, *Inclusionary Zoning Comprehensive Review*, for the City of
Minneapolis (CPED), Dec 10, 2024, Appendix C, Table 1 (report p.25):
https://lims.minneapolismn.gov/Download/RCAV2/48785/Inclusionary-Zoning-Final-Recommendations-Report.pdf
(the site blocks scripted downloads; open it in a browser).

| Rental prototype | Construction cost per gross foot (2024) | x 1.0834 to Q2 2026 | Model type |
|---|---|---|---|
| 3 stories, 25 units | $214 | $232 | wood walk-up |
| 6 stories, 100 units | $225 | $244 | wood frame (5 stories) |
| 8 stories, 125 units | $230 | $249 | wood over concrete podium (7 stories) |
| 12 stories, 225 units | $242 | $262 | concrete (12 stories) |

- Costs come from developer interviews and the ENR Minneapolis cost index (report p.41).
  Parking is priced separately ($32,000 a space; the model uses $33,300 structured).
  The report doesn't say whether site work or contingency is in the per-foot cost.
- Escalation: RLB National Construction Cost Index, Q2 2026 288.58 over the 2024
  average 266.37 (Q1-Q4 262.00, 264.94, 267.77, 270.75), RLB Quarterly Cost Report Q2
  2026 p.3 (the report the national defaults already cite). HUD's TDC limits have no
  2025 or 2026 public-housing edition to use instead.
- St. Paul: same costs times HUD's 2024 St. Paul / Minneapolis ratio (walk-up 0.985,
  elevator 0.992; data/defaults/hud_cost_index.csv).
- Compared with what the model used before (national defaults x HUD Minneapolis index):
  walk-up $224 -> $232 (+4%), wood frame $263 -> $244 (-7%), podium $305 -> $249
  (-18%), concrete $381 -> $262 (-31%).

## Checks

- **Minneapolis project budgets** (CPED Housing Project Data Worksheets in council
  reports, "Construction" line, before contingency; floor area from Planning staff
  reports): Seven Points, 3045 Hennepin, 5 stories, 2025: $218/sq ft ($224 with
  contingency). Satori, 825 W Broadway, 6 stories, 2021: $188. Two others with no floor
  area: Bessemer at Seward Commons (2019) $168k a unit; 200 Central (2023, 27 stories,
  half income-restricted) $295k a unit. Worksheets:
  https://lims.minneapolismn.gov/Download/RCAV2/51507/Seven%20Points%20Project%20Data%20Worksheet.pdf,
  https://lims.minneapolismn.gov/Download/RCAV2/17602/Satori%20Boutique%20Apartments%20Project%20Data%20Worksheet.pdf
- **Permit valuations** (city open data, new 5+ unit buildings 2019-2025, main permit
  plus split foundation permits): median about $183k a unit in Minneapolis (145
  projects), $176k in St. Paul (62). Census place-level permits agree (Minneapolis
  2019-2022: $165k-$213k a unit). Valuations leave out pieces (elevators, some
  foundation and finish permits), so they are a floor, not a level.
- **Pointing the other way:** Grounded Solutions Network's 2018 inclusionary study for
  Minneapolis, escalated roughly, lands near the old costs (about $320/sq ft podium,
  $345 concrete, both including parking). It is older and includes parking.
- **Not usable for a level:** Minnesota Housing publishes total development cost per
  unit and its construction share (69-78%) for subsidized projects, not hard cost per
  square foot by building type (2025 Cost Containment Report). St. Paul HRA reports are
  on Legistar, which refused scripted access, so no St. Paul project budgets were read.
