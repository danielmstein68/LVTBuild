# Pittsburgh, PA: zoning feasibility trial (2026-11-17)

## Step 1: National Zoning Atlas
- **Result: not usable (in progress, and not freely downloadable).**
- https://www.zoningatlas.org/pennsylvania says the PA atlas is in progress and the team is "currently working in the Pittsburgh metro area". A *Zoning Report: Pittsburgh* is listed as forthcoming in 2027.
- https://www.zoningatlas.org/faqs says data downloads go through Land Use Labs (landuselabs.com), the NZA's licensing arm. The data is viewable only, with no open download.
- Friction: `/atlases` returns 404. I had to find the state page through `/states`.

## Step 2: Map
### 2a. Parcel zoning field
- **Not found.** The WPRDC Allegheny County assessment file (CKAN resource `65855e14-549e-4992-b5be-d629afc676fa`), which LVTShift's `cities/pittsburgh/model.ipynb` uses, has 86 columns and none is a zoning field. Its CLASS/USECODE fields are land use, not zoning.
- LVTShift has no local copy of the data (`cities/pittsburgh/data/` is absent). I pulled the attributes through the WPRDC `datastore_search_sql` API, filtered to MUNICODE 101-132, 142,395 parcels. Gotcha: the SQL endpoint silently truncates at 32,000 rows (`records_truncated: true`), so I paged with LIMIT/OFFSET.
- For a spatial join I used the WPRDC parcel centroids file: https://data.wprdc.org/dataset/2536e5e2-253b-4c58-969d-687828bb94c6/resource/3fab7152-3f11-4788-8372-4c33f86ea813/download/parcel_centroids_2025_march.csv (112 MB, county-wide, PIN = PARID). 99.9% of city parcels have a centroid.

### 2b. Zoning district layer
- **Found.** It's the City of Pittsburgh "Zoning" layer, listed on WPRDC (https://data.wprdc.org/dataset/zoning).
  - REST: https://services1.arcgis.com/YZCmUqbcsUpOKfj7/arcgis/rest/services/PGHWebZoning/FeatureServer/0 (maxRecordCount 1000; I paged with resultOffset)
  - Also available as GeoJSON, Shapefile, KML and CSV on WPRDC.
- **Record count:** 1,069 polygons. Last edit is Oct 2026, so the layer is maintained.
- **Zone-code field:** `zon_new`. `full_zoning_type` holds the long name and `legendtype` the group. There is also a `status` field (Approved/Pending; SP-10 is Pending).
- **Distinct codes (57; MTOBOR contains no city parcels so it is absent from zone_codes.csv):** AP, CP, EMI, GI, GPRA, GPRB, GPRC, GT-A, GT-B, GT-C, GT-D, GT-E, H, HC, LNC, MTOBOR, NDI, NDO, P, R-MU, R1A-H, R1A-M, R1A-VH, R1D-H, R1D-L, R1D-M, R1D-VH, R1D-VL, R2-H, R2-L, R2-M, R2-VH, R3-L, R3-M, RIV-GI, RIV-IMU, RIV-MU, RIV-NS, RIV-RM, RM-H, RM-M, RM-VH, RM-VL, RP, SP-1, SP-10, SP-11, SP-4, SP-5, SP-8, SP-9, UC-E, UC-MU, UI, UNC, UPR-A, UPR-B.
- Quirk: one R1A-H polygon has the legendtype "Two-Unit Residential", a label inconsistency. MTOBOR is Mount Oliver Borough, a separate municipality that is mapped inside the city layer.
- Overlays are separate layers and are not in `zon_new`: Riverfront overlay, Uptown IPOD, Baum Centre, Parking Reduction, North Side Commercial Parking, inclusionary zoning, height overlays. None are applied in this trial.
- Polygon areas and group labels are in the downloaded data, and parcel counts are in `zone_codes.csv`.

## Step 3: Code
- **Official sources are blocked to automated access.** Pittsburgh Title Nine is hosted on Municode (https://library.municode.com/pa/pittsburgh/codes/code_of_ordinances?nodeId=PIZOCO). WebFetch got HTTP 403, and api.municode.com served a Cloudflare "Just a moment..." challenge. A search result showed ecode360.com (e.g. https://ecode360.com/45477734) also hosts the code, but it also served a Cloudflare challenge. Per the rules I did not try to get past either.
- **Used instead:** the third-party Zoneomics mirror, which is free with no login: https://www.zoneomics.com/code/pittsburgh-PA/chapter_1 through chapter_9. I downloaded the raw HTML with curl and converted it to text locally.
  - Chapter 5 (the 911.02 use table) returned HTTP 413 the first time and worked on retry.
  - The mirror shows amendments through Ord. No. 1-2026 (eff. 1-28-2026), and 903.03 reflects Ord. No. 10-2025 (eff. 5-7-2025). That looks current, but it is not the official text.
- **Code structure, and what made extraction hard:**
  - **Residential districts combine two parts.** Each code is a Use Subdistrict (R1D/R1A/R2/R3/RM) plus a Development Subdistrict (VL/L/M/H/VH). The 903.03 tables are written per density level, with rows for each use subdistrict, so I had to assemble each zone code's row from two places. That is mechanical once understood.
  - **Use permissions come from one large matrix (911.02)** with 25 columns, P/A/S/C codes and many blank cells. In the HTML-to-text output a blank cell is just an empty `|`, so getting the column alignment right needed manual counting. Result for Multi-Unit (4+ units): P in RM, NDO, LNC, NDI, UNC, UC-MU, R-MU, GT, RIV-RM/MU/NS/IMU. A (Administrator Exception) in UC-E and EMI. S (Special Exception) in UI. Not allowed in R1D, R1A, R2, R3, HC, GI, P, H, RIV-GI. I coded A and S as "conditional".
  - **No density rule.** The current 903.03 tables have no lot area per unit and no du/acre limit, so those columns are blank. The ADU section 912.08 still mentions "minimum lot size per unit" requirements, which suggests a per-unit rule existed before Ord. 10-2025 and should be confirmed against the official text. Residential tables also have no FAR or lot coverage.
  - **Some districts have no fixed numbers.** UC-MU, UC-E and R-MU heights come from a "Height Map" plus performance-point bonuses (915.07), so those cells are blank. RIV has a base height of 60 ft (45 ft where mapped), bonusable to the Height Map. GT heights are set by inclined planes. EMI is governed by Institutional Master Plans.
  - **Transit-dependent values.** UNC, HC and UI FAR and heights change within 1,500 ft of a major transit facility. I recorded the base values and put the higher ones in notes.
  - **Empty cells in the source.** The lot coverage cells for UNC, HC and UI are empty in the mirror; they might be images or truly blank. I left them blank.
  - **Parking.** 914.02 Schedule A (last amended Ord. 4-2024) requires a minimum of 1 per unit for Two-, Three- and Multi-Unit housing. RIV requires 50% of Schedule A. A Dec 2024 parking-reform draft exists (pittsburghpa.gov PDF), but the mirror shows no later amendment to 914.02, so whether it was adopted is unverified. GT-specific parking reductions were not checked.
- **Output:** `rules.csv` has 28 rows. 22 zones allow multi-unit by right or conditionally, and 6 R2/R3 rows allow 2-3 units and are marked multifamily_allowed = no. I added a `notes` column after `source_url`. `source_url` points to the Zoneomics chapter I actually read; the official Municode URL is given above.

## Step 4: Join check
- **Method:** a full spatial join, not a sample. 142,225 city parcel centroids were joined (point-in-polygon) to the zoning layer, and 99.97% hit a zone polygon. Residential + commercial parcels (CLASS R or C) number 130,210.
- **Match to the rules table:** 33.5% of R/C parcels (a 1,500-parcel random sample gives 34.9%). The rate is low because the table deliberately covers only housing zones that allow 2+ units.
- **Code-resolvable share:** 97.4%. This counts parcels in a base district whose code rules I could read, adding R1D/R1A/H/P/HC/GI zones, where 911.02 does not permit multi-unit (63.9% of R/C parcels).
- **Main unmatched codes and why:**
  - R1D-H, R1D-L, R1D-M, R1A-VH, R1A-H, R1D-VL, R1A-M, R1D-VH: single-unit districts, multi-unit not permitted, 64% of R/C parcels in total.
  - H (Hillside), 7,499 R/C parcels: single-unit only, by Administrator Exception.
  - P (Parks), 2,398 parcels.
  - RP, AP, CP (Planned Unit Developments), 1,801 parcels: site-specific plans with no generic standards.
  - UPR-A/B and GPRA/B/C (Uptown and Grandview Public Realm districts in ch. 908), 1,217 parcels: they have their own standards, which I did not extract.
  - SP-1/4/5/8/9/10/11 (Specially Planned districts), 279 parcels.
  - 39 parcels whose centroid falls in no zone polygon.
  - No renamed or stale codes were found: every `zon_new` value corresponds to a district in the current code.

## Steps 5-7: Outcome
- **Both found.** The map is a clean, maintained GIS layer with a well-structured code field. The code text is available, but only through a third-party mirror, because the official hosts block automated access. No fallback to classifying zones by name was needed. The zone names are also very descriptive, so name-based classification would have worked well for use permissions, though not for dimensions.
