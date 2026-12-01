# Minneapolis, MN: zoning in force in 2021 (start year of the time test)

Built 2026-12-01 by `build_zoning_2021.py` (rerun it to change a value; do not hand-edit `rules.csv`). Used by `time_test.py` through `load_rules("minneapolis", as_of=2021)`.

## What was in force in 2021

Two districts on every lot, as today, but different ones:

| Layer | Code (2021) | Governs |
|---|---|---|
| Primary district: R1-R6, OR1-OR3, C1-C4, B4 / B4S / B4C (with -1/-2 suffixes), B4N, I1-I3 | Chapters 546-550, use Tables 546-1 ... 550-1 | which uses are allowed |
| Built form overlay district: Interior 1-3, Corridor 3/4/6, Transit 10/15/20/30, Core 50, Production, Parks | Chapter 552 (Ord. 2020-070, adopted 2020-12-18, effective 2021-01-01) | the whole envelope: FAR, height, lot dimensions for 4+ units, yards, coverage |

**Did both govern apartment size?** No. Ord. 2020-070 struck the multiple-family lot-area-per-unit, FAR and height columns from every primary-district table (e.g. Table 546-13 -> 546-7 R4 keeps only 1-3 unit lot dimensions) and made 546.100/110, 547.100/110, 548.100/110, 549.100/110 point to Chapter 552. In 2021 the primary district only decided whether apartments were allowed; the built form district sized them. Both are needed, so the zone code is the pair `<primary>_<built form>` (e.g. `C2_BFC6`), with FAR, coverage and yards taken from the "R, OR" or "all other districts" column as the primary district requires.

- **Use** (multiple-family dwelling of 5+ units; 4+ in R districts), Municode as of 2021-04-03: P in R3-R6 (Table 546-1, "four (4) units or more"); not listed in R1, R1A, R2, R2B (up to three units, `no`); P in OR1-OR3 (Table 547-1), C1, C2, C3A, C3S, C4 (Table 548-1), B4, B4S, B4C, B4N (Table 549-1). Industrial Table 550-1 lists no dwellings.
- **Envelope**, Chapter 552 as of 2021-04-03: same values as the 2023 Chapter 540 except Parks FAR 0.5 for all primaries (0.8/2.0 after 2023) and a single Transit 30 district (split 30A/30B later).
- **Parking**: Table 541-1 minimums were in force on 2021-01-01; Ord. 2021-023 (adopted 2021-05-14) repealed Chapter 541 and set no minimums (541.10). A change during the start year, so the table uses 0.
- All rows `confirmed`: every value was read from the code as codified in 2021.

## Sources (cached under `data/code/`)
- `municode_2021-04-03/*.json`: Municode Title 20 Chapters 541, 546-550, 552, as served by api.municode.com (`jobId=377440`) and archived by web.archive.org on 2021-04-03 (e.g. https://web.archive.org/web/20210403005545/https://api.municode.com/CodesContent?jobId=377440&nodeId=MICOOR_TIT20ZOCO_CH548CODI&productId=11490). Municode itself blocks automated access; these are the archive's copies, not a bypass.
- `municode_2021-09-09/CH541_541.320.json`: Chapter 541 after Ord. 2021-023 (archived 2021-09-09).
- `built-form-policies-ordinance-2020.pdf`: Ord. 2020-070 as adopted (LIMS file 23063, archived 2023-02-01), with strikeouts showing what it removed from the primary districts.
- `built-form-handbook-2021.pdf`: city Built Form Overlay District Handbook, February 2021 (cross-check only).

## Map
- **Primary district**: the 2021 assessor roll's `ZONING` field (Assessors_Parcel_Data_2021, assessment as of January 2021) for 130,957 of 130,976 roll parcels; 5 parcels without it take the city's primary layer archived 2023-06-30 (`PrimaryZoningArchive`, cached `data/zoning_primary_archive_20230630.gpq`); 14 have neither. The roll agrees with the 2023 archive on 99.8% of parcels; where they differ the roll mostly still shows the 2017 map's district (rezoned after the roll), so the roll is the closer record of 2021.
- **Built form**: city layer `BuiltForm` / `BuiltForm01052021` (data last edited 2021-02-09), cached `data/zoning_built_form_20210105.gpq`, joined by the parcel's point.
- Also cached for reference: primary layer as of 2017-01-26 (`data/zoning_primary_20170126.gpq`).
- Match in the time test: 97.7% of earlier-roll parcels have a rules row; the rest are industrial (left out, below) or unzoned.

## Next change
Land Use Rezoning Study (new primary districts UN/RM/CM/DT/PR/TR), adopted 2023-05-25, **effective 2023-07-01**: `rules_until=2023`, so the window ends 2025 (unchanged).

## Coverage of the window's building (market-rate projects finished 2021-2025)
- 73 projects, 6,866 units. In zones with a rules row: 63 projects, 5,760 units (**84%**), mostly C2, R5, C3A, C1, OR2, R6 and the B4 districts.
- **Below the 90% target**: 10 projects (1,106 units, 16%) sit on parcels the 2021 roll zones I1 or I2.
- 13 projects sit on 2021 parcels zoned R1-R2B (`no`): they were rezoned after 2021 to be built; under the 2021 rules they count as not allowed.

## Zones left out (`zones_unknown`)
- **I1, I2, I3** (`I1_*`, `I2_*`, `I3_*`). Table 550-1 allows no dwellings, but the IL Industrial Living Overlay District (Ch. 551) allowed housing on some I1/I2 land. Searched for its 2021 map (city ArcGIS overlay services `zoningOverlay`, `zoningOverlay2040`, `Planning_Zoning_Overlay`, `Planning_Secondary_Zoning`, `CPEDzoning`; ArcGIS Online search) and its 2021 text (Municode Chapter 551 is not in the archived 2021 job; LIMS is behind a bot check): neither found. Several of these projects were also rezoned out of industrial after 2021.

## Simplifications (as in today's table)
- FAR and height are base values; premiums not modelled. Yards in R/OR are the Table 552-20 yard at the district's maximum height (most restrictive). Maximum lot areas (Table 552-15) are in `notes`, not the schema.
- Overlays other than built form (PO Pedestrian Oriented, SH Shoreland, MR, DP, B4H, NM, HA, AP, WB) are not applied. The DH Downtown Height overlay was repealed by Ord. 2020-070.
- Site rezonings during 2021-2023 are not dated beyond what the roll shows.
