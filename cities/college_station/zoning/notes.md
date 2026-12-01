# College Station zoning setup

**UNREVIEWED.** An agent built this table without user approval, from a third-party copy of the code. Check every by-right row of `rules.csv` against the official UDO before relying on results.

## Map

- **Layer:** City of College Station "Zoning", https://gis.cstx.gov/csgis/rest/services/_OpenData/OpenData_PDS/FeatureServer/17
  - Zone field `Zoning_Type` (codes kept as on the map, with spaces: `NG - 1`, `R - 6`, `C - U`).
  - 1,196 polygons. The layer has no edit-date metadata; the latest ordinance on it is dated 2026-08-27 (`Date_Signed`). Downloaded 2026-12-01 to `data/zoning_2026.parquet`.
  - The layer also carries the city's own summary of each district's dimensions (setbacks, height, du/acre), used as a cross-check.
- **Overlays left out of the base join:** Corridor Overlay and Greens Prairie Overlay (`OV`), Neighborhood Conservation Overlay (`NCO`) and the Neighborhood Prevailing Overlay (no `Zoning_Type`). They don't change whether or how big apartment buildings can be.
- **Planned districts** (`PDD`, `P-MUD`) are base districts on this map, not overlays. The layer's `Comments` field names a PDD's base district (e.g. "Base zoning district R-4 Multi-Family"); not used.
- **Join:** a point inside each BCAD 2025 certified parcel polygon.

## Code

- **Ordinance:** College Station Unified Development Ordinance (Code of Ordinances, Appendix A).
  - The official text is on Municode, which blocks automated access (Cloudflare check; not bypassed).
  - The city hosts only 2011-2012 article PDFs (cstx.gov/media/.../article-5.pdf, Ord. 2012-3411).
  - **Values were read from the Zoneomics copy** (https://www.zoneomics.com/code/college-station-TX/chapter_5, _6, _7), which shows amendments through Ord. 2023-4453 (8-10-2023) and Ord. 2023-4467 (9-14-2023). Saved in `data/raw/udo/`.
  - Every by-right row agrees with the dimensional attributes on the city zoning layer where those exist (MF: front 15, rear 20, 30 du/acre; R-6: 25/20/30; NG: no height, minimum FAR 1:1 and 0.75:1). Rows are marked `confidence = inferred` because the copy may lag amendments made after 2023. **The user should check the table against Municode.**
- **Use table (Sec. 6.3):** Multi-Family is P (by right) in MF, MU, P-MUD, R-4, R-6, NG-1, NG-2, NG-3; C (conditional) in WPC. MH allows only Small and Medium Multiplexes (the Medium Multiplex holds up to 12 units). Not permitted anywhere else, including C-U.

## Where building happens (setup-zoning step 3)

Recent market-rate projects (5+ units, BCAD year built 2016-2025, units estimated from floor area; see `backtest_notes.md`), by zone:

| Zone | Units | Share | Cumulative | Row |
|---|---|---|---|---|
| MF | 2,611 | 42.5% | 42.5% | by-right |
| NG - 1 | 1,541 | 25.1% | 67.7% | by-right |
| PDD | 950 | 15.5% | 83.1% | site-specific |
| NG - 2 | 397 | 6.5% | 89.6% | by-right |
| C - U | 306 | 5.0% | 94.6% | no |
| NG - 3 | 208 | 3.4% | 98.0% | by-right |
| WPC | 95 | 1.5% | 99.5% | conditional |
| R - 6 | 29 | 0.5% | 100% | by-right |

Every zone holding recent units has a row (100% classified). **Coverage: 78% of recent units are in by-right zones the model can place projects in**; 15% in PDDs, 5% in C-U (Century Square, 170 Century Square Dr, an apartment building in the College and University district, where the use table does not list multi-family) and 1.5% in WPC (conditional). Coverage can't reach 80% without rules for individual PDDs.

## Match

- 28,104 parcels inside the city limits; **99.99% get a zone code with a rules row** (4 parcels fall outside every base polygon).
- Residential plus commercial parcels: 99.99%.
- Every code on the map has a row (`no` rows for single-family, commercial, industrial and natural-area districts). Counts by zone: `zone_codes.csv`.

## Known gaps and simplifications

- **No size limit in NG-1, NG-2, NG-3 and MU** (`load_rules` warns). Confirmed in the code: Sec. 5.9 lists Max. Height N/A and no density or FAR maximum for the Northgate districts; MU has no height or density maximum. Height there is limited only by Easterwood Airport zoning, which is not modeled. Recent Northgate towers run 10-20 stories.
- **MF and R-6 have no height limit** either; size comes from 30 du/acre. The Low-Density Residential Height Protection (height at most 50% of the distance from a line shared with single-family or townhouse use or zoning) is not a lot-level number and is not modeled.
- **Impervious cover** in MF, R-4, R-6 and MH multiplexes is set by a drainage study, not a number: left blank.
- **Parking** is per bedroom (1.5 per bedroom for 1-BR units, 1 per bedroom for 2+ BR). Recorded 2.0 per unit (a 2-BR unit, the most restrictive common value for the model's 800 sq ft unit); Northgate requires 75% of that (1.5). Redevelopment Areas on the Comprehensive Plan map (not in GIS) also get 75% for non-shared housing: not applied. By-the-bed student buildings (3-4 bedrooms per unit) need 3-4 spaces per unit; the model's 800 sq ft unit doesn't see that.
- **MH** recorded as 12 units per lot (one Medium Multiplex), 8,000 sq ft minimum lot (80 x 100), rear setback 40 ft (20 with an alley).
- **Minimums not modeled:** NG and MU minimum 2 stories and minimum FAR; MF minimum 12 du/acre.
- **PDD, P-MUD, RDD** are `site-specific`: the model places no projects there; the coverage check counts their building.
