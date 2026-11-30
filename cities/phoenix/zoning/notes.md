# Phoenix, AZ zoning setup

> **UNREVIEWED.** Built by an agent without user approval. Every row in `rules.csv` needs a person to check it
> against the adopted ordinance before results are relied on. The official code host
> (phoenix.municipal.codes) blocks automated access with a bot check, so the official text was **not** read
> directly; see "Code" below for what was used instead.

## Map

- Layer: City of Phoenix zoning, `https://maps.phoenix.gov/pub/rest/services/Public/Zoning/MapServer/0`
  (9,671 polygons). Latest `UPDATE_DATE` in the layer: November 2026 (epoch 1795078371000), so it is current.
- Join: spatial, a point inside each Assessor parcel (Maricopa Assessor parcel shapefile, Nov 16 2026),
  parcels limited to those inside the City of Phoenix limits layer (`Public/CityLimit/MapServer/6`).
- Zone code = the layer's `ZONING` field, except Walkable Urban (`ZONING = 'WU'`) where the transect is read
  from `LABEL1` (e.g. `WU Code T5:5 EG*` -> `WU T5:5`); the trailing `*` (stipulations) and the overlay
  suffix (EG, MT, SL, GW, UT ...) are dropped. Overlays, `*` stipulations, HP (historic) and special permits
  (`SP`) are not modeled.

## Code

- **Residential districts (Sections 608, 614-618) and C-1/C-2/C-3 residential provisions (622-624):**
  Exhibit A of the staff report for text amendment **Z-TA-1-25-Y** (Middle Housing, Aug 29 2025), a city-hosted
  PDF: `https://web-prod.phoenix.gov/content/dam/phoenix/pddsite/documents/staffreports/z-ta-1-25-y-and-z-3-25-4-7-8-combined-staff-report.pdf`.
  It restates the full development standards tables (Tables 614.1-618.1) in their new form. Search results show
  it listed as Ordinance G-7446 for adoption on the Nov 19 2025 Council agenda; **the vote was not
  confirmed**. The multi-family values (density, height, coverage, perimeter setbacks) appear unchanged in
  substance from the earlier tables in the same PDF. Extracted with pdfplumber text (the tables are laid out
  as text; each value was read against the column order Standard (A) / PRD (B)).
- **Parking:** Section 702.C in the same exhibit: multi-family 1.5 spaces per dwelling unit.
- **Walkable Urban Code (Chapter 13):** third-party copy at Zoneomics
  (`https://www.zoneomics.com/code/phoenix-AZ/chapter_13`), because the official host is blocked. Heights and
  coverage per transect from Sec. 1303; multi-family permitted in T4-T6, not T3 (Sec. 1306). WU parking
  0.75 spaces/unit: Zoneomics' Table 1307.1 shows 0.75 for T4 (T5/T6 cells illegible) and a law-firm summary of
  amendment Z-TA-8-23-Y says WU multifamily is 0.75 per unit. **T5/T6 parking not verified.**
- **S-1 (603), R-4A (619), UR (642), PAD (635), PC/PCD (636), PUD (671):** a third-party copy of Chapter 6
  (Phoenix Zoning Ordinance Supp. No. 37-39, c. 2017-2018) hosted at
  `https://img1.wsimg.com/blobby/go/236e307b-254f-4102-b2fc-1becce7943e4/downloads/City%20of%20Phoenix%20Chapter%206%20Zoning%20Districts.pdf?ver=1575710650050`
  (saved as `data/code/ch6/phx_ch6_2017.pdf`). It predates later amendments; the 2025 Z-TA-1-25-Y exhibit shows
  619.B unchanged (`***`). A search snippet of the current official 619 also gives 48 ft, front 20 ft, rear 15 ft.
  **A person should check R-4A and UR against the adopted code.**
- Sections not read: R-O, C-O, MUA, RH, PSC/RSC (RSC section missing from the Chapter 6 copy), industrial
  districts, Downtown Code (Chapter 12). These have no rules rows.

## Choices

- **Development option.** Phoenix residential districts offer a Standard option and a Planned Residential
  Development (PRD) option. Apartment complexes use PRD (site plan review per Sec. 507, administrative), so
  the PRD column is used: base density without the 608.H bonus; coverage 60% total for the development;
  setbacks are the PRD **development-perimeter** setbacks (street 20 ft, other property lines 15 ft), since an
  apartment site is one development (individual-lot setbacks are 10 ft front, none rear/side).
- **Height (most restrictive common value).** PRD height in R-2/R-3 is 3 stories and 30 ft within 150 ft of the
  development perimeter, rising 1 ft per 5 ft of further setback to 4 stories / 48 ft; R-3A/R-4 the same from
  40 ft. The rules record 30 ft (R-2, R-3, and C-1/C-2/C-3, which use R-3 standards) and 40 ft (R-3A, R-4), 3
  stories. R-5: 4 stories / 48 ft. Because LVTBuild's smallest prototype (walk-up) is 3 stories at 35 ft, **no
  prototype fits R-2, R-3, C-1, C-2 or C-3**, although Phoenix builds 2-3 story garden apartments at 30 ft in
  these zones. The notebook reports a sensitivity using the 48-ft interior height; it is not used in results.
- **Commercial districts.** Multi-family is permitted in C-1/C-2/C-3 "as permitted in the R-5 district" and
  "shall conform to the yard, height, area and density requirements set forth in Section 615 for the R-3 district
  except as otherwise provided herein"; the "otherwise provided" sub-items are elided in the exhibit and were not
  read. Inside the downtown redevelopment area (Resolution 15143) R-5 standards apply; not mapped.
- **Single-family districts** RE-35..R1-6: multi-family 'np' in Table 608.D. RE-43, RE-24 and R1-14 are
  classed `no` from their names. S-1 is `no` from Sec. 603.A.1 (one farm dwelling per acre). The Middle Housing overlay allows up to 4 units, below the 5-unit threshold.
- **WU T6:HWR** (height waiver) is `conditional`: its height comes from the approving case.

## Match

From the notebook run (`outputs/zoning_match.json`), 526,074 parcels:
- 89.5% of all parcels and **90.3% of residential + commercial parcels** have a zone with a rules row; 59
  parcels fall outside every zoning polygon.
- Largest unmatched: A-1 6,605 and A-2 3,295 (industrial, no residential rules extracted), PCD 6,207,
  PUD 5,508, R-4A 3,969, PAD-14 3,916, PAD-10 2,854, PAD-9 2,747, PAD-8 1,904, PAD-7 1,742.
- **Planned districts and special codes (share of all parcels):** PUD 5,508 (1.05%); PAD-1..15 20,556 (3.91%);
  PCD 6,207 (1.18%); Walkable Urban Code 432 (0.08%); Downtown Code 2,952 (0.56%). They matter far more for
  recent apartments than their parcel share suggests: of 246 apartment parcels built 2016-2025, 47 (11,451
  units, 27% of units) are PUD, 27 (6,399 units) Downtown Code and 17 (3,588 units) Walkable Urban.

## Coverage of recent building (Nov 30 2026 pass)

Recent market-rate projects (`lvtbuild.history.city_history`, 2016-2025, 42,799 units) grouped by zone:

| | Zones with a row | By-right (model places projects) |
|---|---|---|
| Before | 53.8% | 51% (summary line) |
| After | **84.1%** | **53.6%** |

Added: `PUD` (11,451 units, 26.8%), `PCD`, `PAD-1`..`PAD-15` as `site-specific` (no numbers); `R-4A` (940 units)
and `UR` (204 units) as `by-right` with full rules; `S-1` (939 units) re-sourced to Sec. 603.A.1 (still `no`).

**Below the 90% target.** The rest is almost all Downtown Code: DTC-GTWY 1,927, DTC-E-ROO 1,065, DTC-W-EV 860,
DTC-E-EV 786, DTC-TwnPk 549, DTC-VANB 504, DTC-BCORE 323, DTC-WARE 300, DTC-S-ROO 70, DTC-EEVER 15 (6,399 units,
15.0%), plus RSC 400 (0.9%). DTC rows were **not added**:
- Downtown is where apartments are built (the Z-TA-3-25-Y staff report, per a search summary not read in full,
  says DTC density is unlimited), but **height is set block by block by the Sec. 1202 height map**, not by the
  character area, and the map is not published as GIS. Sec. 1203 (multi-family permission by area) was not read.
- The current Chapter 12 (repealed and replaced by Z-TA-5-22-4-7-8, adopted Dec 4 2024) could not be read:
  phoenix.municipal.codes returns 403, Zoneomics' Chapter 12 page is too large to fetch, and the city's staff
  report PDFs for Z-TA-5-22 now return 404.
- The only height map found is a scanned 2013 one (Ordinance G-5777, `data/code/dtc/g-5777.pdf`, p. 17).
  It has since been amended (e.g. a 2024 Gateway height bonus, Z-TA-10-23-7, `data/code/dtc/pc_2024-06-06_gateway.pdf`;
  a 2024 request to change a height-map area from 30 ft to 250 ft; the 2024 rewrite), so its values were not used.
- To close the gap: upload the current Chapter 12 (Sections 1202 and 1205-1222) or a current height map, then
  give each DTC code a row using the most restrictive base height in its character area (or split rows by height).
- RSC: Section 638 is missing from the Chapter 6 copy; not sourced.

## Known gaps

- **PUD, PAD-1..PAD-15 and PCD** (planned developments) carry per-case standards; rows are `site-specific`,
  so they count toward coverage but the model places no projects there.
- **Downtown Code (DTC-*)**: no rows; see "Coverage" above.
- Rezoning stipulations (`*` cases), overlays, height/density waivers and historic preservation overlays are
  ignored.
