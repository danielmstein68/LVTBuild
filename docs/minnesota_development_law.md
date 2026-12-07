# Minnesota law affecting housing development in Minneapolis and St. Paul

Checked 2026-12-07 against the Revisor of Statutes (statutes, session laws, bill status) and
city sources. "Verified" means read in the statute, session law or rule text; anything else is
marked with its source.

## Status of each item

| Item | Status | Source | Effect on the model |
|---|---|---|---|
| Statewide zoning preemption (Starter Home Act SF 4123 / HF 3895; parking mandate bills SF 1268 / HF 1309, SF 2286, SF 2738) | **Not enacted.** Each bill stopped in its first committee; the 94th Legislature (2025-2026) has adjourned. Minn. Stat. 462.357 has no parking or housing-type preemption (last amended 2024, subd. 7, group homes). | revisor.mn.gov bill status pages; Minn. Stat. 462.357 | None. Capacity stays on each city's own code. |
| MERA suits against the 2040 plans | **Verified enacted.** Comprehensive plans of first-class metro cities authorized in the last decennial review "shall not constitute conduct that causes or is likely to cause pollution, impairment, or destruction" under 116B.02 subd. 5. Signed May 24, 2024. | Laws 2024, ch. 127, art. 15, sec. 51 | None. Current zoning rules stand. |
| State prevailing wage on assisted housing | **Verified, narrower than first reported.** Minn. Stat. 116J.871 requires prevailing wage where a state agency or allocating agency gives "financial assistance": state grants of $200,000+ or loans of $500,000+ for economic development, local sales-tax abatements, and housing tax credit (LIHTC) awards for multifamily projects of more than 10 units. New housing with under $100,000 of assistance at a site is exempt. **TIF is not listed**, and chapter 469 (TIF) never mentions prevailing wage. The claim that TIF projects of 25+ units must pay it (KBKG summary) is not in state law. Both cities apply prevailing wage to city-assisted projects as local policy (city configs; unverified). | Minn. Stat. 116J.871 subd. 1-2 (amended 2023 c 53; 2024 c 85, c 127); ch. 469 | None for now. Fully LIHTC buildings are already excluded as income-restricted. TIF projects counted as market-rate may carry city prevailing-wage costs the model doesn't price. |
| Single-stair apartment buildings | **Verified current rule:** Minnesota Rules 1305 adopts the 2018 IBC with Minnesota amendments (2020); single exits follow IBC Table 1006.3.3, which for apartments means at most 3 stories and 4 units per story. A 4-story single-stair amendment is slated for the 2026 Minnesota Building Code (DLI study) but is not in the published rules. HF 4545 / SF 5153 (rules by April 2027) stopped in committee. | Minn. R. 1305.1006 subp. 5; DLI single-exit study (2025) | Step 3 (plex prototype): small buildings on narrow lots can use one stair only up to 3 stories; a 4-story building needs two stairs until the 2026 code takes effect. |
| Met Council sewer availability charge (SAC) | **Verified:** $2,485 per SAC unit in 2026; one SAC per apartment unit (a 20% apartment discount may apply). | Met Council 2026 rates; SAC Procedure Manual (Jan 2026) | Per-unit fee, not in the pro forma (`impact_fees` = 0). |
| Minneapolis parkland dedication | $1,948.50 per non-exempt new unit as of April 1, 2024; affordable units exempt. No later change found. | City of Minneapolis parkland dedication FAQ | Per-unit fee. |
| St. Paul parkland dedication | $1,200 per new unit is the last figure found (Ord. 15-27, 2015); likely outdated. | City of St. Paul zoning documents | Per-unit fee; needs the current Chapter 69 schedule. |
| City sewer/water availability charges | Not found for either city. | — | Per-unit fee; unknown. |
| Sales tax refund on new housing construction materials (SF 536, HF 178) | **Not enacted.** Both stopped in committee; Minn. Stat. 297A.71 has no such subdivision. | Bill status pages; Minn. Stat. 297A.71 | None. |
| St. Paul rent stabilization | **In force:** amendment effective June 13, 2025 exempts rental buildings whose first certificate of occupancy was issued after Dec. 31, 2004, permanently (replacing the 20-year exemption). The 3% cap still covers older buildings. State law (Minn. Stat. 471.9996) allows rent control only by voter approval. | City of St. Paul rent stabilization page and June 2025 ordinance PDF | New buildings face no cap, so today's market rents are the right input. The 2022-2025 permit slump sits inside the 10-year pace window. |

## Takeaways for the model

1. No state law changed zoning capacity in Minneapolis or St. Paul; the city codes are the
   whole story for now.
2. The known per-unit fees (Met Council SAC plus parkland dedication) come to about $3,200-4,400
   per unit, around 1% of development cost. They are not priced today. Most of their effect on
   the level is already absorbed by the rent calibration, but they matter slightly more for small
   projects.
3. The single-stair rule should shape the small-building prototype in step 3.
4. St. Paul's past pace includes a period when new buildings faced rent-cap risk that no longer
   applies, which argues for making the pace choice explicit (step 5).
