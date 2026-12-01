# College Station zoning as of 2019 (backtest over time)

**UNREVIEWED; every row inferred.** Built by `build_zoning_2019.py`.

## Map

- No archived zoning layer was found: the city ArcGIS server (gis.cstx.gov/csgis/rest/services, folders `_OpenData`, `_PublicUse`, `IT_GIS`, `_TrakIt`) holds only the current layer, with no year-named, legacy or "old zoning" services; no state or regional snapshot was found.
- The current layer (OpenData_PDS/17, cached as `data/zoning_2026.parquet`) records, per polygon, the ordinance that zoned it (`ORD_Number`, `Date_Signed`). The 2019 map is today's polygons signed **before 2020-01-01** (rezonings signed during 2019 count: people deciding that year knew them), plus polygons with no date.
- Polygons signed 2020 or later (146 polygons, 1,958 acres; today PDD 518, MH 405, GS 295, RS 230, MF 155, GC 136 acres, and smaller) were rezoned after the start year and their 2019 district is not on the layer. They get the code `REZONED_SINCE_2019`, passed to the time test as `zones_unknown` (their parcels and projects are left out). A polygon re-signed after 2019 may also have been rezoned earlier; that can't be told apart.
- Overlays are left out as in today's setup.

## Rules

- The UDO text in force in 2019 was not found. Municode keeps dated versions but blocks automated access; the city hosts only 2011-2012 article PDFs (Art. 5, Ord. 2012-3411; Art. 7, Ord. 2011-3348) and the Zoneomics copy is the post-2023 text.
- `rules.csv` therefore copies today's table (minus MH, which was created in 2023), every row `confidence = inferred`. Support for the main rows: R-6 in the 2012 Article 5 has the same density (30 du/acre), setbacks and no height limit as today; the Northgate districts had no height or density limit in 2012 and today. MF (created after 2012) and the per-bedroom parking table could not be checked for 2019.
- **rules_until:** none set. The 2023 UDO reorganization (Ord. 2023-4453, 8-10-2023) may have changed details; with the 2-year construction lag it would end the window in 2025 anyway, the same end year.
