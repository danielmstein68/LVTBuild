# Denver, CO zoning feasibility trial (2026-11-17)

Outcome: **both found** (map and code). There was no need to fall back to classifying zones by name. Total agent time was moderate. Map and join were easy. Rule extraction was the main cost.

## 1. National Zoning Atlas (NZA)
- https://www.zoningatlas.org/colorado: the Colorado atlas covers all 334 CO jurisdictions, and the cover image is Denver. The page offers only an interactive map (`/atlas`) and PDF reports. It has no download link.
- https://mercatus.org/economic-insights/features/state-and-regional-zoning-atlas-datasets lists "Colorado Zoning Atlas - Denver Area 2025 (.zip)" at https://www.mercatus.org/media/document/coloradozoningatlas2025zip.
  - curl got **HTTP 403 from a Cloudflare bot challenge**. I stopped there and did not try to get around it.
  - So a download exists in principle, but an automated agent could not retrieve it. Its contents (schema, whether it has polygons or numeric rules) were not checked.
- NZA data is also coarse (district-level categories) compared with what we need.
- **Status: partial.** Viewable, a download is listed, but it is blocked for automation.

## 2. Map
Denver's ArcGIS Online org is `services1.arcgis.com/zdB7qR0BtYrg0Xpl` (1,242 services). Both layers are public, need no key, and allow export to csv/shapefile/geojson.

**Parcels carry zoning per parcel:**
- https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_PROP_PARCELS_A/FeatureServer/245 has 240,580 parcels.
- Fields `ZONE_ID` (58 zone-family codes, e.g. GMU) and **`ZONE_10`** (204 full district codes, e.g. G-MU-3). Also includes assessor values, `D_CLASS_CN` land-use class, `LAND_AREA` and `TOT_UNITS`. That is convenient for LVTShift.
- Only 7 parcels have a null zone.
- Caveat: condo units are separate parcels (44k RESIDENTIAL-CONDOMINIUM). Parcel counts therefore overweight high-density zones. Weight by area or dedupe stacked condos.

**Zoning district layer:**
- https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_ZONE_ZONING_A/FeatureServer/209 has 3,781 polygons and 184 distinct `ZONE_DISTRICT` codes, about 154 sq mi.
- Useful fields: `ZONE_DISTRICT` (code), `ZCODE_VERSION` (2010 = Denver Zoning Code, 1959 = Former Chapter 59), `ZONE_DIST_TYPE`, `OVERLAY_DISTRICT`, `WAIVERS`, `CONDITIONS`, `PUD_NUM`, `HEIGHT_STORIES` and `ADU`.
- The `ZCODE_VERSION` flag is very useful: it tells you which code book applies.

**Distinct codes:** the full list with parcel counts is in `zone_codes.csv` (from the parcel `ZONE_10` field, grouped with a server-side statistics query).

**Areas.** Largest by area: DIA 40.5 sq mi, E-SU-DX 10.3, OS-A 9.1, S-SU-D 9.0, I-B 6.9, U-SU-C 6.1. Largest housing-capable districts by area: C-MU-20 2.8 (Ch.59), R-MU-20 2.5 (Ch.59), PUD 2.5, M-RX-5 1.3, G-MU-3 1.2.

**Code differences between the two layers.** `ZONE_10` differs slightly from the polygon `ZONE_DISTRICT`. The parcel field appends "1" for ADU-allowed variants (U-SU-C1 vs U-SU-C plus ADU flag) and includes PUD numbers ("PUD-G 25"). Of the 204 parcel codes, 25 are not in the zoning layer for these reasons.

## 3. Code (Denver Zoning Code + Former Chapter 59)
- Landing page: https://www.denvergov.org/Government/Agencies-Departments-Offices/Agencies-Departments-Offices-Directory/Community-Planning-and-Development/Denver-Zoning-Code (amended through May 7, 2026).
- Per-article PDFs are 20-50 MB each. Article PDFs are stamped "Republished February 25, 2025, Amendment 1". Article 10 already contains the 8/11/2025 parking repeal, so the PDFs look current, but the stamp date is confusing.
- Former Chapter 59 (old code, still mapped on about 14% of parcels) is split into about 20 scanned-and-OCR'd 2006-era PDFs on the same page.

**How the form-based structure was handled:**
- Denver regulates by neighborhood context (S/E/U/G/C/D/M/I), then zone district, then building form. Each form has its own height and setback table.
- I made **one row per zone district** and took the dimensional standards from the **most-intensive form that allows multi-unit housing** in that district:
  - Apartment for MU/RO districts
  - Row House for RH districts (no apartment form, except a corner-lot exception in U-RH-3A)
  - General (or Shopfront) for MX/MS/RX districts
- The form is recorded in an extra column `building_form_used`. A `notes` column holds incentive heights, depth-split heights, protected-district limits and caveats.
- The DZC has **no FAR (except Downtown and I-A/I-B), no density / lot-area-per-unit limits, and mostly no lot coverage** for these forms. Those columns are blank on purpose.
- Parking is 0: Div. 10.4 as amended 8/11/2025 says there is no minimum vehicle parking. See also Admin Policy 2025-2 (https://www.denvergov.org/files/assets/public/v/1/community-planning-and-development/documents/zoning/denver-zoning-code/interpretations-determinations-clarifications/2025_parking_implementation_period_admin_policy_08-14-2025.pdf).
- Height incentives (DZC 10.12.1, tied to affordable housing) are in the notes, not in `max_height_ft`.
- Front setbacks in residential forms are often "calculated per Sec. 13.1.5.9", which is block-average based. They are recorded as text.

**Ch.59 rows (R-MU-20/30, C-MU-20/30):** height, FAR, minimum lot and use permission come from §59-303/59-312/59-316. Setback tables span pages and wrap words inside cells, so I did not extract them. The C-MU FAR assignment depends on reading X marks by text column position (moderate confidence). Most mapped Ch.59 MU land also carries waivers or conditions that override the base text.

**Extraction friction:**
1. `pdftotext -layout` scrambled the tables: values were vertically offset by one row, which gave wrong setbacks and building coverage. I almost misread S-MU building coverage this way. **`pdftotext -table` (xpdf 4.06) fixed it.**
2. Neither poppler nor pdftoppm was available, so I could not render pages visually to check.
3. Footnotes (e.g. "*Form permitted ONLY on corner lots") change the meaning.
4. Multiple forms per district: an agent must decide which form drives capacity.
5. Height is split by lot depth in E/U contexts.
6. The Ch.59 PDFs are old typeset scans with wrapped table cells.

**Rows:** 29. These are all S/E/U/G/C/M/I-MX/D zones that allow multi-unit housing and cover the most parcels or area, plus 4 Ch.59 mixed-use zones.

## 4. Join check
**Full population:**
- Parcels whose `ZONE_10` matches a rules row: 67,277 of 240,580 (28.0%).

**Random sample** (2,500 parcels, seed 42, representative point within zoning polygons):
- **The spatial join and the parcel field agree on 85.3%.** Nearly all disagreements are the "1"/ADU suffix and PUD numbering, not real conflicts.
- Residential or commercial parcels (`D_CLASS_CN`, n=2,451):
  - **26.8% matched** a rules row.
  - Excluding single- and two-unit-only zones, which need no MF rules because the answer is "no": **53.7% of res/com parcels in zones that could allow MF are matched.**
  - If SU/TU zones are added to the table as `multifamily_allowed=no`, which is a trivial step, **about 77% of res/com parcels are classified.**

**Unmatched res/com sample by reason:**

| Reason | Parcels |
|---|---|
| Single/two-unit zones (S-SU-D, E-SU-DX, U-SU-C, U-TU-C...) | 1,230 |
| Former Chapter 59 zones (R-2-A, R-2, R-1, R-3, B-8, B-3, O-1...) | 352 |
| PUDs (PUD, PUD-G n), which need individual PUD documents | 88 |
| Housing-capable DZC zones skipped under the effort cap (D-GT, D-LD, C-MS-5, U-MS-5, C-MX-3, S-MU-12...) | 95 |
| Industrial/open space/campus | 30 |

Other sample stats:
- 10.8% of sampled parcels sit in districts with waivers or conditions. These change the rules but carry the same code, which is a silent mismatch risk.
- 18.5% have an overlay district (e.g. UO-3, CO-x conservation overlays). Overlays are not modelled.

## 5-7. Outcome
**Both found.** The zoning map is excellent: it is a per-parcel field, and the official polygons carry code-version, waiver and PUD flags. The ordinance is online and current. Rules need a hand-checked, form-aware extraction.

Remaining gaps:
- Ch.59 zones (about 14% of parcels) are in a different, older code book.
- PUDs (about 3%) and waivered districts (about 11%) need per-ordinance documents. These would need a fallback such as classification by name/type (`ZONE_DIST_TYPE`) or the `HEIGHT_STORIES` field on the zoning layer.

## Files
- Scripts: `scratchpad/denver_scripts/` (`fetch.py`, `rules.py`, `join.py`, `pg.py`)
- Data: `scratchpad/denver_dl/` and `scratchpad/denver_pdf/` (not copied here)
