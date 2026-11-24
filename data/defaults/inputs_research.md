# Pro forma input research: South Bend, IN

Researched 2026-11-20. Every value below comes from a free public source that was opened. Where a
value could not be confirmed from the primary document, the entry says so.

## Summary

| Input | Value | Units | Source | Data year |
|---|---|---|---|---|
| Hard cost, wood-frame 3-5 story | 225 | $/gross sf | RLB North America QCR Q2 2026, "Indicative Construction Costs", Multi-family LOW, median of 18 US cities: https://www.rlb.com/wp-content/uploads/sites/4/2026/06/Q2-2026-QCR_7.7.2026.pdf | Q2 2026 |
| Hard cost, podium ~7 story | 320 | $/gross sf | Same table, midpoint of median LOW and median HIGH | Q2 2026 |
| Hard cost, concrete high-rise ~12 story | 420 | $/gross sf | Same table, Multi-family HIGH, median of 18 US cities | Q2 2026 |
| Construction wage, South Bend-Mishawaka MSA | 31.68 | $/hr (mean), SOC 47-0000 | BLS Midwest release, Table A: https://www.bls.gov/regions/midwest/news-release/2026/occupationalemploymentandwages_southbend_20260710.htm | May 2025 |
| Construction wage, United States | 31.42 | $/hr (mean), SOC 47-0000 | Same table | May 2025 |
| Wage index | 1.008 | ratio | 31.68 / 31.42 | May 2025 |
| HUD FMR, South Bend-Mishawaka HMFA (0/1/2/3/4 BR) | 898 / 1,105 / 1,292 / 1,567 / 1,711 | $/month | HUD FY2026 FMR Schedule: https://www.huduser.gov/portal/datasets/fmr/fmr2026/FY2026_FMR_Schedule.pdf (see caveat) | FY2026 |
| ACS median gross rent, South Bend city | 1,033 (±30) | $/month | ACS 2020-2024 5-yr, B25064: https://api.censusreporter.org/1.0/data/show/acs2024_5yr?table_ids=B25064,B25031&geo_ids=16000US1871000 | 2020-2024 |
| ACS median gross rent, units built 2020 or later, South Bend city | 1,470 (±192) | $/month | ACS 2020-2024 5-yr, B25111: https://api.censusreporter.org/1.0/data/show/acs2024_5yr?table_ids=B25111&geo_ids=16000US1871000,31000US43780 | 2020-2024 |
| **Suggested rent, new ~800 sf unit** | **1,470** | $/unit/month (gross rent) | ACS B25111 "built 2020 or later" (above) | 2020-2024 |
| Cap rate, Midwest multifamily | 5.9 | % | Northmarq Midwest Multifamily Market Insights Q1 2026, p.1: https://www.northmarq.com/sites/default/files/docs/NMMarketInsights-Q12026-Midwest.pdf | Q1 2026 |
| Gross district tax rate, South Bend - Portage (dist. 026) | 4.9445 | $ per $100 AV (= 49.445 per $1,000) | DLGF 2026 Budget Order, St. Joseph County, p.3: https://www.in.gov/dlgf/files/2026-reports/2026-budget-orders/St-Joseph-260114-2026-Budget-Order.pdf | 2025 pay 2026 |
| Circuit breaker cap, residential incl. apartments | 2.0 | % of gross AV | DLGF Circuit Breaker Caps fact sheet (Nov 2025): https://www.in.gov/dlgf/files/user-guides/251113-Fact-Sheet-Circuit-Breaker-Caps.pdf | 2025 |
| **Effective tax rate, new apartment building** | **~2.33** | % of gross AV (≈ 23.3 per $1,000) | 2% cap + school referendum levies outside the cap (derivation in section 5) | pay 2026 |
| Structured parking cost | 33,300 | $/space (national median; $98.75/sf) | WGI 2026 Parking Structure Cost Outlook, via BD+C (Sept 4, 2026): https://www.bdcnetwork.com/building-sector-reports/transportation-parking-facilities/article/55403221/parking-structure-construction-cost-up-6-in-2026 | 2026 |

## 1. National base hard cost per gross sq ft

**Primary source: Rider Levett Bucknall, Construction Cost Report North America Q2 2026** (published
June 24, 2026; PDF linked above), table "Indicative Construction Costs", column Residential >
Multi-family, LOW and HIGH. RLB states these are "hard construction costs based on U.S. dollars per
square foot of gross floor area". RLB gives one multifamily range per city and does not split by
construction type.

Multi-family LOW-HIGH, $/GFA, Q2 2026:

| City | Low | High | City | Low | High |
|---|---|---|---|---|---|
| Austin | 185 | 275 | Minneapolis | 245 | 435 |
| Boston | 290 | 390 | Nashville | 215 | 375 |
| Charlotte | 215 | 365 | New York | 255 | 500 |
| Chicago | 220 | 490 | Phoenix | 200 | 295 |
| Dallas | 190 | 280 | Portland | 350 | 450 |
| Denver | 225 | 400 | San Francisco | 420 | 700 |
| Honolulu | 310 | 520 | Seattle | 290 | 495 |
| Las Vegas | 215 | 510 | Washington, DC | 220 | 370 |
| Los Angeles | 270 | 440 | Miami | 190 | 290 |

Median across the 18 US cities: LOW $222.5, HIGH $417.5. The two Midwest cities (Chicago 220-490,
Minneapolis 245-435) bracket those medians, so a Midwest-only base would be about the same.

**Recommended bases, with how they were derived:**
- Wood-frame 3-5 story: **$225/gsf**, the median LOW (rounded). Wood frame is the cheapest multifamily type.
- Podium (~7 story): **$320/gsf**, the midpoint of median LOW and median HIGH.
- Concrete high-rise (~12 story): **$420/gsf**, the median HIGH (rounded).

**This is a judgment call:** RLB does not say its LOW and HIGH map to wood frame and high-rise. Treat
the type split as an assumption and run the ±15% `cost_band`.

**Cross-checks:**
- RAND, Ward & Schlake 2025, *The High Cost of Producing Multifamily Housing in California* (RR-A3743-1),
  Table 3.1, Panel A: market-rate hard cost per **net rentable** sf is $115 for Texas, $237 for Colorado
  and $253 for California, in **2019 dollars**. Those are regression averages with garden apartments as
  the omitted type. The report says 2019 costs "can be scaled up by 20 to 25 percent" for 2025 prices.
  Texas therefore comes to about $140/NRSF in 2025 dollars, or about $115/gsf at 0.82 efficiency. That is
  the floor for the cheapest state and building type, well below the RLB medians.
  PDF opened: https://sdhc.org/wp-content/uploads/2025/04/Att-2_RAND_RRA3743-1.pdf
- RSMeans 2026 apartment square-foot costs (BD+C, Sept 2026) exist, but the table did not render and
  RSMeans is paid data, so they are not used.
- Not found: a free 2025-2026 Cumming multifamily table, a Terner Center national figure, an NAHB
  $/sf by type, or an Indiana assessor cost schedule for apartments. None of these were checked in
  full, so they remain open leads.

**Caveat for the wage index.** RLB covers large, mostly coastal metros. If South Bend construction were
cheaper overall, scaling only the 45% labor share by 1.008 would not capture that. The model may
therefore overstate South Bend hard costs. A Midwest small-metro cost source would settle this; none
was found free.

## 2. Wage index

BLS, *Occupational Employment and Wages in South Bend-Mishawaka — May 2025* (released July 2026), Table A,
Construction and extraction: mean hourly wage **$31.68** for the South Bend MSA and **$31.42** for the
United States. **Wage index = 31.68 / 31.42 = 1.008.** The table gives means only. The MSA and national
OEWS HTML tables (oes_43780.htm, oes_nat.htm) did not render, so medians were not obtained.
For the prior year: the May 2024 release gives $31.21 for South Bend and $30.73 for the US, an index of 1.016
(https://www.bls.gov/regions/midwest/news-release/2025/occupationalemploymentandwages_southbend_20250512.htm,
seen in search results only).

## 3. Market rent

- **HUD FMR FY2026, South Bend-Mishawaka, IN HMFA** (St. Joseph County): 0 BR $898, 1 BR $1,105,
  2 BR $1,292, 3 BR $1,567, 4 BR $1,711. *Caveat:* the HUD schedule PDF did not render in the fetch tool.
  These values come from the search tool's reading of that PDF. The 2 BR value is confirmed
  independently by the NLIHC *Out of Reach 2026 – Indiana* housing wage for the HMFA, $24.85/hr
  (opened: https://nlihc.org/sites/default/files/oor/2026-OOR-IN.pdf): $24.85 × 2080 × 0.30 / 12 = $1,292.
  HUD published revised FY2026 FMRs in April 2026; check this row against huduser.gov before shipping.
  FMRs are 40th-percentile rents for standard-quality units, not new-construction rents.
- **ACS 2020-2024 5-year, South Bend city (place 1871000):** median gross rent $1,033 (±30). By bedrooms
  (B25031): studio $767, 1 BR $814, 2 BR $1,035, 3 BR $1,156.
- **New-construction premium (ACS B25111, median gross rent by year built), South Bend city:**
  built 2020 or later **$1,470 (±192)**; 2010-2019 $1,316; all units $1,033. Units built 2020 or later rent
  for 1.42× the citywide median. Metro: built 2020 or later $1,411 (±443) vs $1,046 for all units.
- **Zillow ZORI:** not obtained from Zillow. Zillow pages returned 403, and the research CSV was not
  downloaded. A secondary site (city-stats.com, seen in search results only) reports ZORI of about $1,330
  for January 2026. That figure is unverified and not used.

**Suggested rent: $1,470/unit/month** for an ~800 sf new unit. This is the ACS median gross rent for
South Bend units built 2020 or later.
- It is *gross* rent, which includes tenant-paid utilities, so contract rent would be somewhat lower.
- It averages 2020-2024 dollars and is not inflated here.
- Its MOE is wide (±$192).
- It sits about $180 above the 2 BR FMR, which is consistent with a new-construction premium.

## 4. Cap rate

**5.9%**: Midwest multifamily average cap rate, Northmarq *Midwest Multifamily Market Insights Q1 2026*,
p.1 ("cap rates have remained relatively stable at an average of 5.9%"). The Indianapolis section of the
same report puts cap rates at 6.0-6.5%, unchanged since early 2025.
- CBRE's H1 2026 Cap Rate Survey (https://www.cbre.com/insights/reports/us-cap-rate-survey-h1-2026)
  keeps its market tables in the downloadable report. The landing page has no multifamily numbers, so
  CBRE figures are not used.
- South Bend is smaller than Indianapolis, so 6.0-6.5% is a reasonable sensitivity range.
- The current placeholder in `assumptions.py` (5.5%) is below both sourced figures.

## 5. Effective property tax rate for a new apartment building (most important)

**Gross rates (DLGF 2026 Budget Order, St. Joseph County, "2026 Tax Rates (Per Taxing District)", p.3;
order dated 01/14/2026, "Budget and tax rates for 2025 payable 2026").** Rates are per $100 of assessed value:

| District | Pay 2026 | Pay 2025 |
|---|---|---|
| 002 South Bend - Centre | 4.8274 | 4.9608 |
| 004 South Bend - Clay | 4.8423 | 4.9757 |
| 009 South Bend - German | 4.8273 | 4.9602 |
| 026 South Bend - Portage | 4.9445 | 5.0426 |
| 033 South Bend - Penn | 4.4033 | 4.5722 |
| 037 South Bend Warren | 4.8471 | 4.9814 |

The pay-2025 figures were also confirmed in the 2025 Budget Order (Portage 5.0426; Centre 4.9608):
https://in.gov/dlgf/files/St-Joseph-250109-2025-Budget-Order.pdf

Unit rates, pay 2026, per $100:
- St. Joseph County 0.5781
- South Bend Civil City 2.6802
- South Bend Community School Corp. 1.1774
- St. Joseph County Public Library 0.2487
- Airport 0.0380
- Public Transportation 0.0943

The SBCSC total includes two **referendum funds** marked "EXEMPT": Referendum Operating 0.3087
(levy $30.6M) and Referendum Debt 0.0373. Together they are **0.3460**.

**Is the notebook's `millage_rate = 3.3` a units error?** Not in the per-$100 vs per-$1,000 sense, but it
is the wrong rate for LVTBuild.
- The notebook's markdown says it took 3.3 per $1,000 (= $0.33 per $100) "from South Bend School
  Corporation budget" and aimed for about $27 million of revenue.
- That matches the **SBCSC referendum operating fund**: $0.3173 and a $29.7M levy for pay 2025,
  $0.3087 and $30.6M for pay 2026.
- If 3.3 were really per $100, revenue would come to roughly $270M, not $27M.
- So the notebook models one school fund, about 7% of the district rate of 49.4 per $1,000.
- Used as an apartment's property tax, it understates the actual burden of about 23 per $1,000 roughly
  sevenfold.
- Its revenue-neutral `land_millage` and `improvement_millage` are also scaled to that one fund. They are
  not total tax rates.

**Circuit breaker.** Indiana caps tax at 1% of gross AV for homesteads, 2% for residential property, and
3% for nonresidential property.
- The DLGF fact sheet defines residential property to include "a building that includes two (2) or
  more dwelling units", common areas, and the land used with it. A new apartment building and its land
  fall under the **2% cap**.
- The cap is a percentage of **gross** assessed value.
- The same fact sheet says referendum-approved levies are, in most counties, the only exemptions from
  the caps.
- SEA 1-2025 (IC 6-1.1-12-47) adds a deduction from AV for 2%-cap property (DLGF memo, May 27, 2026:
  https://www.in.gov/dlgf/files/2026-memos/260527-Cockerill-Memo-Legislation-Affecting-Deductions-Credits-and-Exemptions.pdf).
  The deduction is 6% of AV for pay 2026, 12% for pay 2027, 19% for 2028, 25% for 2029, 30% for 2030,
  and 33.4% from pay 2031.

**Effective rate, district 026, pay 2026, per $1 of gross AV:**
- Uncapped tax: 4.9445% × 0.94 net = 4.65%. That is more than twice the cap, so the cap binds.
- Non-referendum portion: (4.9445 − 0.3460)% × 0.94 = 4.32%, which is capped to **2.00%**.
- Referendum portion, outside the cap: 0.3460% × 0.94 = **0.33%**.
- **Effective rate ≈ 2.33% of gross AV, or about 23.3 per $1,000.** At the full 33.4% deduction (pay
  2031) and today's rates, it would be about 2.0% + 0.23% = 2.23%.
- The cap binds in every South Bend district: even Penn at 4.40% × 0.94 = 4.1% is well over 2%.
- Caveat (statute not opened in this research): Indiana assesses apartment properties with more than
  four units using income-based methods. Gross AV for a new building may therefore be below its hard +
  soft cost, and `proforma.py` uses cost as AV.

**How the cap interacts with a split-rate reform.**
- The cap limits the total bill to 2% of gross AV (land + building), however the bill is split between
  land and building rates.
- For any apartment parcel whose split-rate tax still exceeds 2% of gross AV, the reform changes nothing:
  the bill stays at 2% plus referendum levies, before and after.
- At today's ~4.6% nominal burden, a 4:1 land:building split lowers the bill only on parcels where the
  building is a large share of value, such as new apartments on cheap land. Even then, the computed
  split-rate tax has to fall below 2% of gross AV before the parcel sees any cut.
- Capped land-heavy parcels see no increase either, so the land side of the reform is muted for
  2%-cap parcels.
- Revenue neutrality has to be computed **after** circuit breaker credits, because the units' cap losses
  change under the split.
- Vacant and commercial land is capped at 3%, which matters for the land release channel.
- For `proforma.py`, the tax line should be: `min(split_tax_excl_referendum, 0.02 × gross_AV) +
  referendum_tax`, in both the baseline and the reform runs.

## 6. Structured parking

**$33,300 per space** ($98.75/sf), the 2026 national median from WGI's *2026 Parking Structure Cost
Outlook*, as reported by BD+C (Sept 4, 2026). The 2025 median was $31,400, and Houston, the lowest-cost
major market, is $27,806.
- The article does not say whether land and soft costs are excluded. The WGI whitepaper itself was not opened.
- For comparison, RLB Q2 2026 gives above-ground parking at $105-155/sf in Chicago and $155-245/sf in
  Minneapolis, as hard cost per GFA.
