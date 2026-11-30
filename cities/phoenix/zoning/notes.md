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
- Sections not read: R-4A (619.B density/height elided in the exhibit), R-O, C-O, UR, MUA, RH, PSC/RSC,
  industrial districts, PAD (635), PUD (671), Downtown Code (Chapter 12). These have no rules rows.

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
- **Single-family districts** RE-35..R1-6: multi-family 'np' in Table 608.D. RE-43, RE-24, R1-14 and S-1 are
  classed `no` from their names. The Middle Housing overlay allows up to 4 units, below the 5-unit threshold.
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

## Known gaps

- **PUD, PAD-1..PAD-15 and PCD** (planned developments) carry per-case standards; not modeled.
- **Downtown Code (DTC-*)**: height and density come from parcel-level regulating maps (Sec. 1202) that are not
  published as GIS layers; not modeled. Downtown has had many recent high-rise apartment projects.
- **R-4A** (about 0.8% of parcels): standards not read.
- Rezoning stipulations (`*` cases), overlays, height/density waivers and historic preservation overlays are
  ignored.
