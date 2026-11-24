# Fix-round research: pro forma inputs (opex, cost index, surface parking, rents, return thresholds)

Researched 2026-11-23. Every source below was opened; page/table cited. Where a number is my own
arithmetic on a source's figures, it is labelled **(computed)**. Nothing is estimated silently.

## Summary table

| # | Item | Recommendation | Main source(s) |
|---|------|----------------|----------------|
| 1a | RAND 35% opex: includes property tax? | **No. Property tax is in addition to the 35%.** RAND: revenue = 12 x rent x units - OperatingExpense - PropertyTax (Model 2); opex = 35% of gross income. | Liu & Ward, RAND RR-A4698-1 (June 2026), report p.18 (PDF p.26), Eq. (2) |
| 1b | Opex excluding property tax, share of EGI | **`opex_share = 0.27` of rent-only EGI** (= about 25% of total revenue incl. other income). Current 0.35 overstates non-tax opex by roughly 8-10 points of EGI. | NAA Survey of Operating Income & Expenses, 2020 (2019 financials) p.7 and 2021 (2020 financials) p.6, market-rate properties |
| 1c | (side finding) Other income | New garden properties earn **6-8% of GPR** in other income (parking, pet, amenity fees) that LVTBuild does not count. Using 0.27 on rent-only EGI is the way to keep this out without adding a new revenue line. | NAA 2020 p.4, p.7 |
| 2 | Regional construction cost index | **HUD public housing TDC/HCC limits, 2024 (latest public-housing file).** Index = locality 2-BR HCC / median of all 388 localities, walkup for walk-up prototypes, elevator for elevator prototypes. Range for our cities: 0.90 (Tulsa) to 1.18 (Minneapolis). | HUD PIH, "2024 Unit Total Development Cost (TDC) Limits" (report dated 11/5/2024); 24 CFR 905.314 |
| 3 | Surface parking | **$10,000 per space (urban, 2022$; $5,000 suburban); 330 sq ft of land per space incl. aisles** (VTPI range 250-350). | VTPI, Comprehensive Parking Supply, Cost and Pricing Analysis (19 Apr 2026), Table 11 p.21; land area p.15 |
| 4 | Market-rate new-apartment rent | **City ZORI (all homes, latest month) x new-construction premium, premium = Census SOMA national median asking rent for newly completed apartments / US ZORI same quarter = 1.10 (Q4 2025).** Use 1.20 if the city series is ZORI multifamily. | Zillow ZORI methodology + public CSVs; Census SOMA via NAHB (May 2026) |
| 5 | Required return on cost | **Threshold = local cap rate + 1.0 pp (range 0.5-2.0).** 2016-21: spreads 0.5-2.0 pp, developer yields ~6.0-6.5% (high-5s in Denver). 2024-26: spreads 1.0-1.5 pp, yields 6.2-7.0% vs cap rates ~4.75-5%. A flat 6% is about right nationally; the fixed threshold is **not** where the 2-4 pp pessimism comes from. | Terner Center Making It Pencil 2019 p.9 and 2023 p.7, p.15; AvalonBay Q4 2019 and Q4 2025 calls; CBRE Q2 2025 |

Rough size of item 1 alone **(computed, illustrative)**: with 5% vacancy, NOI before tax goes from
0.95 x 0.65 = 0.618 of gross rent to 0.95 x 0.73 = 0.694, i.e. +0.076 x gross rent. For a project with
gross rent / TDC around 12%, that adds about **0.9 pp of ROC**. Surface instead of structured parking
for walk-ups, and the rent fix, are the other large pieces.

---

## 1. Operating expenses

### 1a. What RAND actually did

Liu, L. & Ward, J. M. (2026). *Understanding How Impact Fees Shape Housing Development Feasibility and
Local Fiscal Revenue.* RAND RR-A4698-1, published June 24, 2026.
Page: https://www.rand.org/pubs/research_reports/RRA4698-1.html
PDF: https://www.rand.org/content/dam/rand/pubs/research_reports/RRA4600/RRA4698-1/RAND_RRA4698-1.pdf

Report page 18 (PDF page 26), "Analytical Approach":
- "Annual revenue equals rental income (adjusted for vacancy) minus operating expenses and property taxes."
- "We set operating expenses at 35 percent of gross income." Property tax rates are then given separately
  (1.18% SF, 1.20% LA, 1.17% SD, 1.19% Palo Alto, "data from Zillow").
- Eq. (2): AnnualRevenue = 12 x monthly rent x units - OperatingExpense - PropertyTax.
- Footnote 8: 5% vacancy from CoStar. Footnote 9: 7% ROC threshold as sensitivity.
- Soft costs 35% of construction (p.17-18), citing Terner Center 2020.

**Conclusion:** the 35% **excludes** property tax; tax is a separate line on top. So LVTBuild's docstring
("excluding property tax ... RAND") correctly describes RAND's structure. The problem is the level: RAND gives
no source for the 35%, and in high-rent California markets a 35% non-tax ratio is already generous;
in lower-rent cities it is higher than surveyed operations (below). Note also RAND applies the 35% to
"gross income"; LVTBuild applies it after vacancy (to EGI), which is slightly less punitive.

### 1b. Free benchmark: NAA Survey of Operating Income & Expenses (market-rate, individually metered/RUBS)

**NAA 2020 survey (2019 financials)**, executive summary, p.7 table "All market rent properties,
individual metered and recovery system properties".
https://www.naahq.org/sites/default/files/2020_ies_exec_summary_final.pdf
(2,489 properties, 697,275 units.)

| $/unit/yr | Total | Garden | Mid & high-rise |
|---|---|---|---|
| Gross potential rent | 16,509 | 14,961 | 23,067 |
| Rent revenue collected | 15,277 | 13,908 | 21,076 |
| Other revenue | 1,093 | 989 | 1,534 |
| Total revenue | 16,370 | 14,898 | 22,610 |
| Taxes | 2,184 | 1,867 | 3,529 |
| Total operating expenses | 6,241 | 5,581 | 9,036 |
| **Opex ex-tax / total revenue (computed)** | **24.8%** | **24.9%** | **24.4%** |
| **Opex ex-tax / rent collected (computed)** | **26.6%** | **26.8%** | **26.1%** |

**NAA 2021 survey (2020 financials)**, executive summary, p.6, same table.
https://naahq.org/sites/default/files/2021_ies_executive_summary_final.pdf (2,709 properties, 745,109 units.)

| $/unit/yr | Total | Garden | Mid & high-rise |
|---|---|---|---|
| Rent revenue collected | 15,209 | 14,081 | 19,939 |
| Total revenue | 16,199 | 14,997 | 21,239 |
| Taxes | 2,259 | 1,934 | 3,623 |
| Total operating expenses | 6,403 | 5,771 | 9,057 |
| **Opex ex-tax / total revenue (computed)** | **25.6%** | **25.6%** | **25.6%** |
| **Opex ex-tax / rent collected (computed)** | **27.2%** | **27.3%** | **27.3%** |

Notes from the same documents:
- Opex lines: salaries, insurance, utilities, management fees, administrative, marketing, contract
  services, repairs and maintenance. **Capital expenditures / reserves are excluded** (reported separately,
  about 10-11% of GPR, mostly renovation of older stock; glossary p.7).
- Property taxes were 35% of total opex and 13.2% of GPR in 2019, the highest since 2000 (2020 survey p.3).
- Other revenue: 6.6% of GPR overall; "the newest garden-style properties (stabilized but less than 5 years
  old) derived 8 percent of their revenue through other sources" (2020 survey p.4).
- Newer properties have lower opex than older ones (2020 survey p.3 chart "Operating Expenses by Age of
  Property").
- Later NAA data moved to a paid product (Income/Expense IQ) and is not comparable to the old series;
  the 2020 and 2021 free summaries are the latest free full tables I found.

**Recommendation:** `opex_share = 0.27` of rent-only EGI, excluding property tax, insurance included,
reserves excluded. Source: NAA 2020 and 2021 surveys (26.6-27.2% of collected rent). Applying 0.27 to
rent-only EGI and ignoring other income is equivalent to about 25% of total revenue; it does not credit
the 6-8% other income, so it remains slightly conservative. If a reserve line is wanted, it must be
sourced separately (not researched here).

Terner Center Making It Pencil (2019, 2023) does not publish its opex ratio (checked both PDFs; NOI defined
only in endnotes).

---

## 2. Regional construction cost index: HUD TDC limits

**Latest public-housing file:** HUD PIH, *2024 Unit Total Development Cost (TDC) Limits*, report "TDC for
all building types", dated 11/5/2024, printed 11/13/2024, 88 pages.
https://hud.gov/sites/dfiles/PIH/documents/2024_Units_TDC_Limits.pdf
Earlier years in same format: TDCs_2022.pdf, TDCs_2021.pdf, TDCs_2020.pdf, TDCs_2019_Final.pdf,
2018TDC_Limits.pdf (same folder).

Caution: `2025_Total_Development_Costs.pdf` (attachment to Notice PIH 2025-25) is the **NAHASDA tribal**
schedule by tribal area, with no walkup/elevator split. It is not the public-housing file. I found no 2025
or 2026 public-housing unit TDC file (2026 URL patterns return 404).

**Method (24 CFR 905.314, https://www.law.cornell.edu/cfr/text/24/905.314):** HCC guideline = average of
RSMeans ("average" quality) and Marshall & Swift ("good" quality) residential costs, by bedroom size and
structure type. TDC = HCC x 1.6 for elevator and x 1.75 for non-elevator structures (checked in the file:
Bridgeport walkup 0-BR 107,903 x 1.75 = 188,830).

**Structure of the file:** HUD region, state, then named localities (388 in the 2024 file, mostly cities);
for each, four structure types (detached/semi-detached, row house, **walkup**, **elevator**) and columns
HCC and TDC for 0-6 bedrooms with a reference size (0BR 500 sf, 1BR 700, 2BR 900, 3BR 1200, 4BR 1500,
5BR 1700, 6BR 1900).

**2024 values, 2-bedroom (900 sf) HCC, $ per unit** (pages of the 88-page file: Charlottesville p.19,
Phoenix p.38, South Bend p.50, Minneapolis/Saint Paul p.53, Cincinnati p.54, Tulsa p.65, Denver/Fort
Collins p.77, Spokane p.88; parsed from the PDF text):

| Locality | Walkup HCC | Walkup index | Elevator HCC | Elevator index |
|---|---|---|---|---|
| Denver | 158,940 | 0.996 | 189,299 | 1.004 |
| Fort Collins | 153,267 | 0.961 | 183,440 | 0.973 |
| Minneapolis | 187,845 | 1.177 | 220,722 | 1.171 |
| Saint Paul | 184,987 | 1.160 | 218,893 | 1.161 |
| Phoenix | 151,701 | 0.951 | 177,142 | 0.940 |
| Tulsa | 144,241 | 0.904 | 171,424 | 0.909 |
| South Bend | 160,660 | 1.007 | 190,176 | 1.009 |
| Cincinnati | 157,823 | 0.989 | 187,247 | 0.993 |
| Spokane | 162,420 | 1.018 | 192,268 | 1.020 |
| Charlottesville | 160,781 | 1.008 | 185,835 | 0.986 |
| **Median of all 388 localities (computed)** | **159,532** | 1.000 | **188,497** | 1.000 |
| Mean of all 388 localities (computed) | 164,463 | | 193,914 | |

Corresponding 2-BR TDC (= HCC x 1.75 walkup, x 1.6 elevator), e.g. Denver walkup 278,146, elevator 302,879.
Index = locality / median **(computed)**. The ratio is the same for any bedroom column within a few tenths of
a percent, so the 2-BR column is a fine choice.

**Can it serve as a metro cost index?** Yes, with caveats:
- Free, annual, national coverage, built from the same two commercial indices developers use, and split by
  walkup vs elevator, which matches LVTBuild's prototypes.
- Localities are named cities, not CBSAs. For a city not listed, use the nearest listed locality in the same
  state (document the choice in config).
- The national median is an unweighted median of HUD's locality list (not population-weighted), so treat
  "1.0" as a typical HUD locality, not the US average dollar.
- It is a residential "good quality" cost and should only be used as a ratio applied to LVTBuild's national
  base cost, not as a dollar level. If used, it should replace (not stack on) the current wage-index
  scaling of the labor share, since RSMeans/M&S location factors already include local labor.
- Latest public file is dated Nov 2024; check hud.gov PIH capital fund pages for a newer one each year.

Alternatives if HUD TDC is unsuitable: RSMeans City Cost Index (the standard, but paid; cannot ship);
Rider Levett Bucknall quarterly North America cost report (free but only ~14 large cities); the current
approach (BLS QCEW construction wages on the labor share).

---

## 3. Surface parking

**VTPI, Todd Litman, *Comprehensive Parking Supply, Cost and Pricing Analysis*, 19 April 2026.**
https://www.vtpi.org/pscp.pdf
- p.15 "Land Area and Value": a space is 8-10 ft x 18-20 ft (144-200 sq ft). "Off-street parking typically
  requires 250-350 square feet ... per space, including access lanes and landscaping, allowing 125-175
  spaces per acre"; a survey of six real lots averaged 85 spaces per acre (Marshall 2014), i.e. about 512
  sq ft per space **(computed)**. Standard stalls are widening from 8.5 to 9.0 ft (Gordon 2023).
- p.21 Table 11 "Typical Parking Costs, 2022 (Parking Calculator)", construction cost per space, excluding
  land: **suburban surface $5,000; urban surface $10,000; CBD surface $10,000**; 2-level structure $15,000;
  urban 3-level structure $25,000; underground $30,000-40,000. Annual O&M $400-800 per surface space.
- p.11 (same report) Franco (2016/2020): surface space in LA region about $4,282 incl. land and construction.

Same figures appear in VTPI *Transportation Cost and Benefit Analysis II, 5.4 Parking Costs* (3 Oct 2022),
https://www.vtpi.org/tca/tca0504.pdf, p.5.4-2 (land area) and Table 5.4.3-8 p.5.4-11 (annualized costs).

Other sources checked:
- MAPC Sustainable Transportation Parking Toolkit (posted Jan 6, 2011):
  "roughly $1,500-2,000 per space for surface parking in suburban areas", land excluded. Old.
  https://www.mapc.org/resource-library/sustainable-transportation-parking-toolkit/
- UCF project cost sheet, E-1 surface lot, 59 spaces, completed Jan 23, 2026: construction $914,813
  ($15,505/space, computed), $18,947/space incl. design. Small institutional lot with landscaped islands,
  irrigation and lighting: an upper bound, not typical.
  https://fp.ucf.edu/wp-content/uploads/projects/costs/2026/24134001%20Creation%20of%20E-1%20Surface%20Parking%20Lot.pdf
- WGI 2024/2026 outlooks and UCLA "No Such Thing as Free Parking" (2026, RLB 2025 data: about $52,000
  above-ground and $73,000 underground per space, land excluded) cover structures only.

**Recommendation:** surface space = **$10,000** (VTPI urban, 2022$; paved, drained, lit, landscaped) and
**330 sq ft of land per space** including aisles (inside VTPI's 250-350 range, near the top because stalls
are widening). Use $5,000 as a low case. Land for surface parking must come out of the buildable lot
(reduces footprint/FAR available), which is the real cost on urban lots.

---

## 4. Market-rate rent for new apartments

### What each free option measures
- **Zillow ZORI** (methodology page, https://www.zillow.com/research/methodology-zori-repeat-rent/ ; data
  https://www.zillow.com/research/data/ , CSVs at files.zillowstatic.com/research/public_csvs/zori/):
  repeat-rent index of **asking** rents for the same unit over time, weighted so the mix of building age
  (ACS decade built) and structure type (1, 2-4, 5+ units) matches the **ACS rental stock**. Dollar level =
  "mean of the middle 30% (the 35-to-65 percentile) of the asking rent" in the latest month, weighted the
  same way. Published at national, metro, county, **city** and zip levels; all-homes (SFR+condo+MF) and
  multifamily-only series. **Does not represent new construction**: weighting deliberately pushes it toward
  the age mix of the whole stock, and the middle-percentile mean cuts off the top of the market where new
  buildings sit. It does exclude subsidized units in practice (listings on Zillow), unlike ACS B25111.
- **ACS B25111 (built 2020 or later)**: all renter-occupied units including LIHTC and other subsidized
  units; gross rent; 5-year window. Too low, as found.
- **Census Survey of Market Absorption (SOMA)**: asking rents of **newly completed, unfurnished,
  unsubsidized, privately financed apartments in buildings with 5+ units** (Redfin description,
  https://www.redfin.com/news/apartments-rented-near-slowest-rate-on-record/ ; Census SOMA,
  https://www.census.gov/programs-surveys/soma.html , HUD-sponsored, sampled from the Survey of
  Construction). Exactly the right product, but published only for the **US and 4 regions** (API
  geographies are `us` and `region` only; metro tables stopped after 2018). Q4 2025 completions median
  asking rent **$2,034**; Q4 2024 **$1,946** (NAHB Eye on Housing, May 2026,
  https://eyeonhousing.org/2026/05/rent-prices-continue-to-rise-while-absorption-remains-low/).
- Apartment List and HUD 50th-percentile / FMR rents: both are whole-stock measures, no new-construction
  cut; no advantage over ZORI.

### Premium of new construction over ZORI (computed from the two sources above)

| Quarter | SOMA new-apt median | US ZORI all homes (Oct-Dec avg) | Ratio | US ZORI multifamily | Ratio |
|---|---|---|---|---|---|
| Q4 2024 | 1,946 | 1,821 | 1.07 | 1,675 | 1.16 |
| Q4 2025 | 2,034 | 1,856 | 1.10 | 1,697 | 1.20 |

### City values (ZORI all homes, Zillow city CSV `City_zori_uc_sfrcondomfr_sm_month.csv`)

| City | ZORI Dec 2025 | ZORI Oct 2026 (latest) | x 1.10 (computed) |
|---|---|---|---|
| Denver | 1,793 | 1,836 | 2,020 |
| Fort Collins | 1,842 | 1,915 | 2,107 |
| Minneapolis | 1,698 | 1,749 | 1,924 |
| Saint Paul | 1,487 | 1,518 | 1,669 |
| Phoenix | 1,535 | 1,568 | 1,725 |
| Tulsa | 1,216 | 1,259 | 1,385 |
| South Bend | 1,230 | 1,255 | 1,381 |
| Cincinnati | 1,419 | 1,467 | 1,614 |
| Spokane | 1,393 | 1,447 | 1,591 |
| Charlottesville | 1,988 | 2,047 | 2,252 |
| Pittsburgh | 1,555 | 1,607 | 1,768 |

Cross-check: Tulsa config cites a Class A asking rent of $1,364 (Q2 2026 Oklahoma multifamily report),
close to 1,385.

**Recommendation (works for any US city with a ZORI series):** new-build rent = city ZORI (all homes,
latest month) x 1.10, with the premium recomputed each year as SOMA national median asking rent for the
latest completion quarter / US ZORI all-homes for the same quarter. Caveats: the premium is national
(SOMA has no city detail) and SOMA completions skew to Sun Belt metros; ZORI is asking contract rent
(ACS was gross rent with utilities), so this is a like-for-like asking-rent basis; it is still a
typical-unit rent, so the existing block-group adjustment stays. Where ZORI has no city series, use the
county or metro series.

---

## 5. Return thresholds (untrended return on cost / development spread)

**2016-2021**
- Terner Center, *Making It Pencil: The Math Behind Housing Development* (Aug 2019), p.9: "a minimum spread
  of between 1.0 percent and 1.5 percent is needed for projects in the East and South Bay regions, while
  projects in Sacramento are moving forward at a spread of 1.5 to 2.0 percent"; ROC = Year-1 NOI / total
  project cost; cap rates from Yardi and CBRE H2 2018 (endnote 13).
  https://ternercenter.berkeley.edu/wp-content/uploads/pdfs/Making_It_Pencil_The_Math_Behind_Housing_Development.pdf
- Terner Center, *Making It Pencil 2023* (Dec 2023), p.7, looking back: "In 2019, many investors were
  willing to invest in projects that could demonstrate a return-on-cost (ROC) that was between 0.5 and 1.0
  percent higher than capitalization rates."
- AvalonBay Q4 2019 call (Feb 6, 2020; Motley Fool transcript,
  https://www.fool.com/earnings/call-transcripts/2020/02/07/avalonbay-communities-inc-avb-q4-2019-earnings-cal.aspx):
  2019 completions at a 6.5% yield; 2020 starts "low to mid-6s"; RiNo (Denver) ground-up "high five yields";
  development yields "roughly 200 basis points above prevailing cap rates" since 2010.
- CBRE North America Cap Rate Survey H2 2019, p.3: multifamily cap rates 5.11% infill, 5.37% suburban
  (stabilized). (Its "expected return on cost" is for value-add acquisitions, not development.)
  https://www.adventuresincre.com/academy/wp-content/uploads/2021/02/North-America-Cap-Rate-Survey_H2-2019_AWXl.pdf

**2024-2026**
- Terner Center 2023, p.7 and p.15: "Today, investors require project ROC to be 1.0 to 1.5 percent higher
  than capitalization rates"; "a minimum spread of between 1.0 and 1.5 percent is required."
  https://ternercenter.berkeley.edu/wp-content/uploads/2023/12/Making-It-Pencil-December-2023.pdf
- CBRE brief, Q2 2025 underwriting survey: core multifamily going-in cap rate 4.75%, exit 4.96%, unlevered
  IRR 7.70%; value-add going-in 5.20%.
  https://www.cbre.com/insights/briefs/multifamily-underwriting-metrics-improve-in-q2
- AvalonBay Q4 2025 call (Feb 5, 2026; Motley Fool transcript,
  https://www.fool.com/earnings/call-transcripts/2026/04/28/avalonbay-avb-q4-2025-earnings-transcript/):
  2025 starts at a projected initial stabilized yield of 6.2%; 2026 starts 6.5-7%; cap rates "circa 5%";
  starts since 2024 at yields "110 to 130 basis points higher than the cost of capital".

**Recommendation:** threshold = local cap rate + **1.0 pp** (slider range 0.5-2.0). With cap rates of
4.75-5.5%, that is 5.75-6.5%, so the current 6% default is consistent with the sources for both periods.
Developer-reported yields are "projected initial stabilized" yields; none of these sources states
explicitly whether they are untrended, so this is the closest free evidence, not a strict untrended figure.
For a backtest of 2016-2021 permits, use cap + 0.75 pp (midpoint of Terner's retrospective 0.5-1.0).
