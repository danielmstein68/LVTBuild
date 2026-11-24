# Base hard cost by construction type: research

Researched 2026-11-20. This follows `inputs_research.md` section 1, which took one RLB multifamily
LOW-HIGH range per city and mapped LOW to wood frame and HIGH to concrete. Every number below comes
from a free public document that was opened (PDF text extracted and read). Derived numbers say how
they were derived.

**Main finding:** no free source gives a 2024-2026 *national* hard cost split by construction type.
What does exist is a set of city feasibility studies that price wood frame, podium and Type I
prototypes **side by side, by the same estimator, in the same market and year**. Their *ratios* are
reliable even where their levels are local. The recommendation is to keep a national wood-frame
level and set podium and concrete from the median within-study ratios.

## Summary table

| Construction type | $/sf | Hard or total | Basis | Geography | Cost year | Source (table/page) |
|---|---|---|---|---|---|---|
| Type V, 5 st | 509 | Hard | Residential $/GSF | San Francisco | Q1 2026 | SF Controller, IH TAC Meeting 2 (Feb 11, 2026), slide 7, TBD Consultants: https://media.api.sf.gov/documents/TAC_Meeting_2_Presentation_-_2-11-2026.pdf |
| Modified Type III, 8 st | 519 | Hard | Residential $/GSF | San Francisco | Q1 2026 | same, slide 7 |
| Type I, 13 st | 615 | Hard | Residential $/GSF | San Francisco | Q1 2026 | same, slide 7 |
| Type I, 24 st | 652 | Hard | Residential $/GSF | San Francisco | Q1 2026 | same, slide 7 |
| Wood frame, 3 st | 320 | Hard ("construction costs") | $/gross sf, parking separate | Unincorp. Alameda Co., CA | 2026 | Street Level Advisors, *Financial Feasibility Analysis*, draft July 2026, Table 1: https://www.acgov.org/cda/planning/ahppolicies/documents/AC-Financial-Feasiblity-Analysis_july2026.pdf |
| Podium, 5 st | 360 | Hard | $/gross sf, parking separate | Unincorp. Alameda Co., CA | 2026 | same, Table 1 |
| Type V (<5 st) | 220 / 235 / 260 (low/med/high) | Hard | $/GSF excl. parking | Portland, OR | 2023 | BAE, *Portland Inclusionary Housing Calibration Study* (Nov 3, 2023), p.7 table "Hard Cost per Gross Square Foot (excl. parking)": https://portland.gov/phb/documents/portland-inclusionary-housing-study-final-report/download |
| Type III (5-7 st, over podium) | 275 / 315 / 350 | Hard | $/GSF excl. parking | Portland, OR | 2023 | same, p.7 |
| Type I (8+ st) | 330 / 375 / 415 | Hard | $/GSF excl. parking | Portland, OR | 2023 | same, p.7 |
| Type V, 3 st surface-parked | ~260 (derived) | Hard, excl. parking | $/sf of building | Portland, OR | 2023 | BAE, *Residential Development Cost Study* memo (Jan 30, 2024), Table 2 + prototype text, p.5-8: https://www.portland.gov/phb/documents/residential-development-cost-study-2024/download |
| Podium, 6 st | ~348 (derived) | Hard, excl. parking | $/sf of building | Portland, OR | 2023 | same |
| Type I, 30 st | ~414 (derived) | Hard, excl. parking | $/sf of building | Portland, OR | 2023 | same |
| Stick (wood) | 340 | Hard | $/sf (basis not stated; 80% efficiency given separately) | Boston, MA | 2022 | RKG Associates, *Boston IDP Financial Feasibility Analysis* (Feb 1, 2023), Appendix 1, p.47 "Hard Construction Costs": https://www.bostonplans.org/documents/projects/inclusionary-development-policy/city-of-boston-inclusionary-development-policy-fin |
| Stick over podium | 390 | Hard | same | Boston, MA | 2022 | same |
| Steel frame | 490 | Hard | same | Boston, MA | 2022 | same |
| Wood frame / podium / Type I | 442 / 524 / 639 | **Total** development cost | $/residential sf, all structures | San Diego LIHTC projects | 2017-2023 apps | BAE for SDHC, *The Cost of Affordable Housing* (Apr 2025), Figure 32, p.73-74: https://sdhc.org/wp-content/uploads/2025/04/Att-1_Affordable-Housing-Cost-Study-4.17.25.pdf |
| Type I premium over all other types | +65 to +71 | Hard | $/sf (regression) | California, 223 projects | 2008-2018 | Terner Center, *Hard Construction Costs* (Mar 2020), Table 3, p.13: https://ternercenter.berkeley.edu/wp-content/uploads/2020/08/Hard_Construction_Costs_March_2020.pdf |
| National base (current file) | 225 / 320 / 420 | Hard | $/GFA | 18-city median | Q2 2026 | RLB QCR Q2 2026 (see `inputs_research.md`) |

## Within-study ratios (the usable signal)

Each ratio divides by the same study's wood-frame figure, so it removes city and year.

| Study | Podium / wood | Concrete (Type I) / wood | Notes |
|---|---|---|---|
| San Francisco 2026 (TBD) | 519/509 = **1.02** | 615/509 = **1.21** (13 st) | Wood here is 5 st on an expensive site; "modified Type III" 8 st |
| Portland 2023 IH (BAE, medium) | 315/235 = **1.34** | 375/235 = **1.60** | Low and high columns give 1.25/1.50 and 1.35/1.60 |
| Portland 2024 memo (BAE, derived) | 348/260 = **1.34** | 414/260 = **1.59** | Same consultant and year as row above, so not independent |
| Boston 2022 (RKG, Marshall & Swift + developer adj.) | 390/340 = **1.15** | 490/340 = **1.44** | Steel frame, not concrete |
| Alameda Co. 2026 (Street Level) | 360/320 = **1.13** | n/a | No Type I prototype |
| San Diego LIHTC (BAE 2025) | 524/442 = **1.19** | 639/442 = **1.45** | **Total** dev cost, affordable projects; parking cost included |
| Terner 2020 (CA regression) | n/a | about **1.30** | +$65-71 on a 2016-18 mean of about $220/sf; Type I vs all others including podium |

Medians, counting the two Portland rows once: **podium 1.15** (range 1.02-1.34), **concrete 1.44**
(range 1.21-1.60).

## How the derived Portland 2024 numbers were computed

Table 2 of the 2024 memo gives hard cost per unit and in total. The text on p.5-6 gives each
prototype's floor area.
- Surface-parked (Type V, 40 units, 28,500 sf): $185,250 × 40 = $7,410,000; ÷ 28,500 = $260/sf.
- Tuck-under (4 st, 45,375 sf): $11,797,500 ÷ 45,375 = $260/sf.
- Podium (6 st, "nearly 100,000" sf incl. 3,500 sf ground floor): $34,779,150 ÷ ~100,000 ≈ $348/sf.
- High-rise (30 st, "roughly 365,000" sf): $150,968,700 ÷ ~365,000 ≈ $414/sf.
Areas are rounded in the source, so the podium and high-rise values are approximate. Parking is a
separate line in all four.

## Sources checked that do not split by type

- **RSMeans (Gordian) model pages**, free, 2019 national average, total incl. 25% contractor fees and
  6-7% architect fees, all modeled as brick veneer on reinforced concrete:
  1-3 st $195.97, 4-7 st $193.94, 8-24 st $227.00 per sf (union).
  https://www.rsmeans.com/model-pages/apartment-1-3-story, .../apartment-4-7-story, .../apartment-8-24.
  Same frame type at every height, so this measures only the height effect (8-24 st about 17% over
  4-7 st). The data is 2019.
- **RSMeans blog** "How much does it cost to build an apartment complex" (May 29, 2026): ranges of
  $220-575 (1-3 st), $210-475 (4-7 st), $250-700 (8-24 st) per sf. These are too wide and overlap too
  much to use, and the article does not say what is included.
  https://www.rsmeans.com/resources/how-much-does-it-cost-to-build-an-apartment-complex
- **BD+C "Apartment building construction costs for 2026"** (Sept 15, 2026): the RSMeans table did not
  render. Not used.
- **Cumming Group Q1 2025 Market Analysis**, table "Construction Cost Range by Region": Residential has
  one "Market Grade Apartment" row and one "Condominium" row, with low/median/high $/SF by region (hard
  cost only, excluding soft costs). It is not split by construction type. The text extraction
  misaligned row labels, so values are not quoted here; read the PDF visually if they are needed.
  https://cumming-group.com/wp-content/uploads/2025/06/CummingGroup_Q1_2025_MarketingAnalysis_5.5.25-compressed.pdf
- **Austin EPS Downtown Density Bonus**: one $320/sf residential figure for all heights (seen in
  search results only, not opened).
- **Blocked (403) or not found:** Detroit 2025 multi- vs single-family cost report, San José 2025 cost
  of development study, Seattle downtown and Northgate feasibility appendices, ULI 2025 pro forma, JCHS
  blog. Not found: Terner "Making It Pencil" 2025 edition, a RAND 2026 prototype study, a free Cumming
  type split, a free Turner & Townsend apartment table, any Midwest feasibility study with a type split.

## Recommendation

| Prototype | Recommended base, $/gsf (hard) | Derivation | Sensitivity range | RLB-mapping value |
|---|---|---|---|---|
| Wood frame 3-5 st (Type V) | **225** | RLB Q2 2026 18-city median LOW (unchanged) | 200-260 | 225 |
| Podium ~7 st (III/V over I) | **260** | 225 × 1.15 median within-study ratio | 230-300 (ratios 1.02-1.34) | 320 |
| Concrete ~12 st (Type I) | **325** | 225 × 1.44 median within-study ratio | 270-360 (ratios 1.21-1.60) | 420 |

Reasoning:
1. **The wood level of $225 holds up.** RLB LOW against each study's own wood figure: San
   Francisco 420 vs 509 (0.83); Boston 290 (2026) vs 340 (2022) (0.85); Portland 350 vs 235-260 (about
   1.4). These go both ways and bracket 1, so LOW ≈ wood frame is plausible.
2. **RLB's HIGH-to-LOW spread (1.88) is wider than any study's concrete-to-wood ratio (1.21-1.60).**
   RLB's HIGH reflects luxury high-rise finishes in each city as well as structure. Mapping HIGH to a
   ~12-story rental tower overstates its cost by roughly 25-30%. The podium midpoint ($320) overstates
   the podium premium even more: studies put podium at 2-34% above wood, not 44%.
3. **The ratios are the most portable part.** Each comes from one estimator pricing all types in one
   market and year. They rely on code-driven structural differences, which do not change much by region.
4. **Caveat: every type-split source is coastal** (CA, OR, MA). No Midwest or Sun Belt study with a type
   split was found free. Where wages are lower, the concrete premium may be somewhat smaller in dollars
   but similar as a ratio, since concrete work is also labor-heavy. Run the ±15% `cost_band` and the
   ratio ranges above as sensitivities.
5. Hard cost excludes parking in the Portland, Alameda and San Francisco residential figures. Price
   structured parking separately (see `inputs_research.md` section 6).
