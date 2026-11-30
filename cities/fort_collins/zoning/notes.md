# Fort Collins zoning setup

**UNREVIEWED.** An agent built this table without user approval. Check every row of `rules.csv` against the code before relying on results.

## Map

- **Layer:** City of Fort Collins "City Zoning", https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/Zoning/FeatureServer/0
  - Zone field `ZONE`. 340 polygons, State Plane CO North.
  - Data last edited 2026-11-23 (`lastEditDate`). Downloaded 2026-11-23 to `data/zoning.geojson`.
- **Two subdistricts change the use table**, so they get their own codes (see `prep_parcels.load_zoning`):
  - `ZONE=CG` with `GOV_ZONING_SUBDISTRICT=4` (Corridor Activity Center) becomes **CG-CAC**.
  - `ZONE=D` with `GOV_ZONING_SUBDISTRICT=5` (River Corridor) becomes **D-RC**.
- **Join:** a point inside each parcel polygon (Larimer County `GIS_ParcelOwnerSHP.zip`).
- **Larimer County's zoning layer** (`LC_Zoning`) covers unincorporated land only, so it was not used.

## Code

- **Ordinance:** Fort Collins Land Use Code, adopted by Ord. 055-2024 (effective 2024-05-17).
  - Later amendments run through Ord. 118-2026 ("Basic Development Review and Residential Projects", effective 2026-10-16).
  - Source: https://www.fortcollins.gov/Government/City-Code-and-Charter/Land-Use-Code
- **Article PDFs** are saved in `data/zoning_src/`:
  - Art. 2 Zone Districts, PDF dated 2026-04-06
  - Art. 4 Use Standards, dated 2026-10-15, so it includes Ord. 118-2026
  - Art. 5 General Development, dated 2026-02-27
  - Art. 3 Building Types
  - Art. 7 Definitions
- **Treatment of review types:** the Art. 4 Div. 4.2 use table gives each use a review type. Basic Development Review (BDR) and Type 1 are treated as **by-right**; Type 2 is treated as **conditional**.
  - The use table's text layer is garbled, so it was read from a page render and checked against the legend.

## Match

- 60,693 parcels inside the city limits.
- **100% get a zone code that has a rules row.**
  - Every code on the map has a row, including `no` rows for single-family zones, open land and CSU land.
- Residential plus commercial parcels: 100%.
- Parcel counts by zone are in `zone_codes.csv`.

## Known gaps and simplifications

- **Heights are in stories.** Most districts set height in stories, not feet, so `max_height_ft` is blank except in RL, OT-A, OT-B and D.
- **No lot coverage and no FAR** in any district. The envelope comes from setbacks and stories only, so the model builds far more floor area on big sites than real projects do. The code limits that real projects meet (open space, landscaping, building separation, block standards) are not modeled.
- **Commercial-zone setbacks** come from the §5.3.2(F) residential default: 30 ft from an arterial, side 5, rear 8. Whether §5.3.2 applies to single-building projects is not verified.
- **Downtown (D):**
  - Height comes from a map (Fig. 18.7) with 3 to 12 stories. That map is not in GIS, so the most restrictive 35 ft / 3 stories is recorded. This understates downtown projects; recent ones are 5 stories.
  - The Historic Core cell shows two BDR symbols, and their meaning is not explained.
- **OT-C:** the density rule is "4,500 sf + 750 sf per unit above 3". It is approximated as 1,000 sf per unit, which is exact at a 10,000 sf lot.
- **OT-B:** apartments are allowed, but capped at 4 units per lot, so the row is recorded as `no` for 5+ units.
- **LMN:** 12 du/ac is the maximum, with no maximum for affordable projects. The 14,000 sf floor-area cap per building is not modeled.
- **Residential as a secondary use:**
  - NC, CC: ≤30–40% of large plans.
  - HC, E: <50% of the plan, with exceptions.
  - These limits are not modeled, so all of these zones are treated as by-right apartments.
- **CG-CAC** allows only mixed-use dwellings. It is modeled as by-right, which overstates it.
- **River Conservation (RC):** its multi-unit status was not found in the use table, so it is recorded as `no`.
- **Not handled:**
  - PUDs (§2.6.3) and overlays (TOD extra stories, transit-center BDR for multi-unit on lots of 5 acres or less).
  - The affordable-housing height bonuses.
- **Parking:** no minimum for multi-unit dwellings in any zone (§5.9.1(K)(1); Ord. 009-2025, HB24-1304), so `parking_per_unit` is 0.
