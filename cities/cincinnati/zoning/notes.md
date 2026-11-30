# Cincinnati, OH: zoning setup

**UNREVIEWED.** This rules table was built by an agent (2026-11-23) without the user-approval step of the
setup-zoning skill. Every row needs a person to check it against the official code before results are used.

## Map
- **Layer:** City of Cincinnati zoning, CAGIS open data:
  https://services.arcgis.com/JyZag7oO4NteHGiq/arcgis/rest/services/Open_Data_Feature_Collection/FeatureServer/31
  (`Cincinnati_Zoning`, 2,471 polygons). Data last edited 2026-07-22 (`editingInfo.dataLastEditDate`).
  Also in the CAGIS quarterly geodatabase (cagis.org/Opendata/Quarterly_GIS_Data, `Cincinnati_Zoning`).
- **Zone field:** `ZONING` (base district plus Connected Communities suffix `-T`, `-MH`, `-B`).
  `ZONE_TYPE` is a truncated copy (e.g. `RM-0.7-M`) and carries the PD number; `ZONE_ORD` gives the ordinance.
- **Join:** spatial, a point inside each CAGIS parcel (parcels carry no zone field). Parcel source:
  cagis.org/Opendata/Auditor/HAM_PARCELS.gdb.zip, tax district `CINTI CORP-CINTI CSD`.
- Not on this layer, so not modelled: Urban Parking Overlay districts (§1425-04, no parking minimums, e.g.
  parts of Over-the-Rhine), Hillside, Historic, Urban Design and IDC overlays.

## Code
- The official Cincinnati Zoning Code (Title XIV, Chapters 1400-1451) is published on Municode and American
  Legal; both returned 403 to automated requests. **The rules come from the Zoneomics copy**
  (https://www.zoneomics.com/code/cincinnati-OH/chapter_N, fetched 2026-11-23), which includes the amendment
  history through Emer. Ord. No. 199-2024 (Connected Communities, eff. 2024-07-01). Third-party copy: the user
  must check the table against the official code. I could not confirm whether amendments after 2024
  (e.g. any 2025-26 parking or density changes) are reflected.
- Chapters used: 1403 Single-Family (zoneomics chapter_3), 1405 Residential Multi-Family (chapter_4),
  1407 Office (chapter_5), 1409 Commercial (chapter_6), 1410 Urban Mix (chapter_7), 1411 Downtown
  (chapter_8, read but not tabulated), 1413 Manufacturing (chapter_9), 1415 Riverfront (chapter_10),
  1416 Parks (chapter_11), 1417 Institutional-Residential (chapter_12), 1425 Parking (chapter_17),
  1429 Planned Development (chapter_19).

## How the table was filled
- **Connected Communities (2024).** Each base district can carry `-T` (Transportation Corridor), `-MH`
  (Middle Housing) or `-B` (Neighborhood Business District). Read from §§1403-04, 1405-04, 1407-04, 1409-04,
  1410-04, 1413-04, 1415-04:
  - `-T`: minimum lot area per unit does not apply, no parking minimum, +12 ft height. In the RM chapter the
    subsection opens with "two-, three- and four-family uses are permitted"; I read the lot-area and parking
    waivers as applying to all residential uses (as the wording is general). **Check.**
  - `-MH`: parking none for buildings of 10 or fewer units, 0.5/unit above 10 (recorded as 0.5, the most
    restrictive marginal rate). In RM districts the lot-area-per-unit waiver is limited to 2-4 family, so it
    stays for 5+ unit buildings. In SF districts MH and T allow only 2-4 units (rows are `no`).
  - `-B`: lot-area-per-unit does not apply (except SF, where it is not set for multi-family anyway);
    parking as MH. In SF districts `-B` permits multi-family under the SF development regulations, so
    SF-x-B rows are `by-right`.
- **Base parking:** 1 space per unit (Schedule 1425-19-A; §1410-09(a) for UM).
- **Setbacks:** RM and Office setbacks grow with building height (Schedule 1405-07 footnotes 1-4;
  §§1407-09/11/13). The table records the base values; the model applies fixed setbacks, so taller prototypes
  get too-small setbacks. Side setback = minimum per side, or half the required total where the code gives
  a total ("5/17" -> 8.5).
- **No height limit** for multi-family in RM-1.2 and RM-0.7 (Schedule 1405-07 shows "-"); those cells are blank.
  Their density is still capped by lot area per unit (1,200 / 700 sq ft), except in `-T` and `-B` variants,
  which have neither a height nor a density cap in this table.
- **CC-M / CC-A:** multi-family only above the ground floor of a mixed-use building (L2). Treated as
  `by-right`; the model prices an all-residential building.
- **OG / ML:** `conditional` (residential limited to mixed-use above ground floor on arterials / abutting
  existing residential).
- **RMX:** new multi-family not permitted (L3), so `no`.
- **PD:** `conditional` (each PD has its own Council-approved plan).

## Left out (zone_not_in_rules)
- **DD (Downtown Development, ~580 acres)**: multi-family is permitted in all four subdistricts, but height
  and FAR come from overlay Maps 1411-09 and 1411-13 and the subdistrict (A-D) is not on the zoning layer.
  I could not obtain the maps, so DD has no rules row rather than a guessed one.
- **Form-based districts** (T3E, T3N, T4N.SF, T4N.MF, T5MS, T5N.LS, T5N.SS, T5F, with -O/-P suffixes;
  Chapter 1703): not in the Zoneomics copy I used. ~600 acres.

## Match (notebook run 2026-11-23)
- 122,851 city parcels; 122,841 (99.99%) get a zone from the map; 115 distinct codes on the map.
- 118,151 parcels (96.2%) have a zone with a rules row; 96.4% of residential and commercial land-use classes
  (400-599). Main unmatched codes: DD 2,229 parcels; form-based T3N 665, T4N.SF 483, T4N.MF-P 210,
  T5N.SS-O 205, T3E-P 127, T5MS-P 104 (about 2,460 form-based parcels in all).
- PD (2,808 parcels) is in the table as `conditional`. **27 of the 98 recent apartment projects (4,363 of
  8,593 units) sit in PDs**, so treating PDs as not by-right is the single largest reason the backtest misses
  projects. DD holds 4 more projects (1,104 units).
