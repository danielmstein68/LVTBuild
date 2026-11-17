# South Bend, IN: zoning feasibility trial (2026-11-17)

Outcome: **both found** (map and code). This city can go through an automated flow. The map is a parcel-level layer with a clean zone-code field that joins to LVTShift parcels by PARCELID. The code is a form-based code with only 12 districts and no PUDs.

## Step 1: National Zoning Atlas
- https://www.zoningatlas.org/states lists Indiana, and https://www.zoningatlas.org/indiana says the NZA is "analyzing" all 657 Indiana jurisdictions. Its progress counters show placeholders ("--"). The page does not mention South Bend or St. Joseph County, and it has no download link.
- The old bulk-download bucket, statezoningatlasdata.s3.amazonaws.com (linked from older pages and a Mercatus page), now returns `NoSuchBucket`. The status page edit.zoningatlas.org/atlas/status returned 403, and zoningatlas.org/data and /download returned 404.
- Verdict: **not usable**. I found no evidence that South Bend is coded, and no working download path. The map viewer is JS-only, so I did not check it interactively.

## Step 2: Map
### LVTShift parcel layers (services.arcgis.com/OjftlhRHkAABcyiF, St. Joseph County AGOL, ~190 services)
- `Parcel_Civic` (119,680 records countywide; 47,158 with TAXDIST LIKE '%SB%') has **no zoning field**. Its fields are PARCELID, CLASSCODE, PROPTYPE, TAXDIST, values, POINT_X/Y, and others.
- `parcel_boundaries` has only FID, PARCELID, PARCELSTAT and the shape fields.
- Zoning-related services on the same org:
  - `Zoning_South_Bend` (parcel polygons, 48,022 records). It has fields SB_ZONE_CO / SB_ZONE_DE / NEW_ZONE_D. Last edit 2020-01-15, so it is a **stale snapshot** of the 2019 adoption map.
  - `Zoning` / `Zoning_View` (10,068 records). This is countywide APC zoning. South Bend appears only as one code, `ZONING='SB'`, so it is not usable for the city.
  - `Walkerton_Zoning_Classifications`, `South_Bend_Rezoning_points` / `Mishawaka_Rezoning_points`, `Zoning_Points`. Not needed.
- The city map service https://gis.southbendin.gov/arcgis/rest/services/LandRecords/PublicEssentials/MapServer/5 "Zoning" uses old county-style letter codes, so it is not the city's current zoning.

### Chosen layer (current, city-maintained)
- **https://gis.southbendin.gov/arcgis/rest/services/LandRecords/City_of_South_Bend_Zoning_Public/FeatureServer/0** (`South_Bend_Zoning`)
- 47,527 parcel-polygon records (47,124 unique PARCELID). Its last_edited_date runs from 2026-08-28 to 2026-11-09, so the layer is current.
- Zone code field: `SB_ZONE_CODE`; name field: `SB_ZONE_DESC`. It also has `HEIGHT` / `HEIGHT_DISTRICT` (35/40/55/60/150/200/Unlimited), `PREVIOUSZONING`, `ORD_NUM`, `PETITIONNUM`.
- maxRecordCount is 2000, and offset paging works. JSON only. CRS is EPSG:2244.
- The service description still says "includes 2019 proposed map changes", which is misleading because the edit dates are current.
- Distinct codes (records): U1 25,939; S1 12,933; NC 1,668; U3 1,549; I 1,456; U2 1,196 (+7 with null desc); C 888; S2 709; UF 516; DT 442; OS 169; U 32; null 21.
- No PUD or overlay codes appear in the field. Overlays are in Article 21-05 and a separate height-district field; I did not model them.
- The city's own viewer is https://southbend.maps.arcgis.com/apps/webappviewer/index.html?id=d95daf77ca50463cb62738d2f88a62b1 (linked from https://southbendin.gov/zoning/).

## Step 3: Code
- The zoning page https://southbendin.gov/zoning/ returned 403 to curl but worked through WebFetch. It links to the Laserfiche folder https://docs.southbendin.gov/WebLink/Browse.aspx?id=291740&dbid=0&repo=sbend.
- WebLink says "Cookies must be enabled". This is an anonymous session cookie, not a sign-in. curl with a cookie jar plus a POST to `/WebLink/FolderListingService.aspx/GetFolderListing2` lists the folder. PDFs download from `/WebLink/ElectronicFile.aspx?docid=<id>&dbid=0&repo=sbend`.
- The current consolidated text is **"Chapter 21 Zoning Ordinance 2026.05-20 (current)"** (docid 408890, 290 pages), which is Ordinance 10689-19 as amended. The per-article PDFs I used:
  - 21-03 Standard Districts: docid 408824
  - 21-04 Special Districts: docid 408825
  - 21-06 Uses (Table 21-06A): docid 408827
  - 21-07 Parking: docid 408828
- Amendment summaries (folder id 414343) cover #7 (effective 1/28/2026) and #8 (effective 5/20/2026). The articles above are dated May 20, 2026, so these amendments are already included. One relevant change: the special-exception requirement for a new-construction U1 duplex was removed.
- The rules in `rules.csv` cover 9 rows: all 7 multi-unit districts plus S1 and U1. S1 and U1 are included as "no" rows because together they hold about 86% of parcels.

### What made extraction hard or easy
- Easy: it is a form-based code with one uniform 6-page layout per district. Height, stories, coverage, setbacks, lot width and lot depth sit in the same place for every district.
- Easy: there are **no FAR, density or lot-area-per-unit rules** anywhere in the code (grep confirmed), and **no off-street parking minimums for any use** (each district and 21-07). Those columns are blank or 0 because the code really has no such rule.
- Hard: **use permissions are vector symbols, not text.** In Table 21-06A and in the district use tables, "allowed", "conditional" and "special exception" are drawn as dark squares, shaded squares and light squares, so text extraction loses them entirely. I had to parse the PDF content stream (fill colours, shading ops, coordinates mapped to the column and row grid) and calibrate against the legend. No PDF renderer was available (no poppler or PyMuPDF), and the Read tool could not render pages. A naive agent would get multifamily_allowed wrong or would guess it.
- Hard: the setback tables extract as a vertical list of interleaved min and max values (front min, front max, corner min, ...). This needed manual interpretation.
- Not captured: per-building-type limits in 21-08.02 (building width, units per type, story caps by type), overlays in 21-05, contextual setbacks, and height-district variation (DT east of the East Race is 60 ft / 5 stories). These matter for a capacity model.
- Interpretation calls: I used residential setbacks where the code splits residential and non-residential. Front setbacks are the minimum; the build-to maximum is in notes. For U, I used the not-adjacent-to-residential setbacks.

## Step 4: Join check
- Join method: attribute join of LVTShift `Parcel_Civic` (filtered as in model.ipynb: PROP_CITY contains SOUTH BEND and TAXDIST contains SB; 44,325 parcels) to the city layer on PARCELID. I used all parcels, not a sample.
- Residential (CLASSCODE 5xx) plus commercial (4xx) parcels: 41,154. Of these, **40,106 (97.5%) have a zone in rules.csv**. If C and I count as covered zones (they allow no housing, which is a legitimate rule), coverage is 99.5%.
- Unmatched:
  - C (583 parcels) and I (253): no dwellings are allowed in Table 21-06A, so they were excluded from rules on purpose. Commercial parcels in C are the main group that would need a rule of "residential not allowed".
  - No zoning record (212 res/com; 294 total): PARCELID mismatches. Causes are condo unit IDs and lot splits/renumbering, for example 025-… in Parcel_Civic versus 004-… in the zoning layer, and 018-2102-3840 versus 018-2102-3842. A point-in-polygon test on 5 of these resolved 4 (to I, U1, S2, U1), so a spatial join fallback fixes most of them.
  - 31 parcels carry two zone records (split-zoned).
  - No PUDs, no overlay codes, and no renamed zones in the field.

## Steps 5-7: Outcome
**Both found.** The map is current, parcel-level, with a clean code field and a direct PARCELID join. The code is current (May 2026) and form-based with 12 districts. No fallback to classifying zones by name is needed. The zone descriptions are also in the layer, and they would classify correctly by name.

## Files / scripts
- Downloads: C:\Users\Dell\AppData\Local\Temp\claude\54eeb1087ea9044f\135c9b37-25bd-4a50-bd8e-158b8a842d2b\scratchpad\sb_dl
- Scripts: C:\Users\Dell\AppData\Local\Temp\claude\54eeb1087ea9044f\135c9b37-25bd-4a50-bd8e-158b8a842d2b\scratchpad\sb_scripts
  - summ.py: layer summary
  - pdf2txt.py: PDF text extraction
  - shapes.py / grid2.py: decode the use-table symbols
  - join.py: match rate and zone_codes.csv
