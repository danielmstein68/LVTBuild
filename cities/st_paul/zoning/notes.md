# Saint Paul, MN: zoning setup

**UNREVIEWED.** Built by an agent on 2026-11-23 without user approval. The rules table comes from a
third-party copy of the code (Zoneomics), because the official Municode text returned 403. Every row
needs checking against the official Legislative Code before results are relied on.

## Map
- Layer: Saint Paul open data "Principal Zoning",
  https://services1.arcgis.com/9meaaHE3uiba0zr8/arcgis/rest/services/PrincipalZoning_TEST/FeatureServer/6
  (listed in the city's DCAT feed https://information.stpaul.gov/api/feed/dcat-us/1.1.json as "Principal Zoning",
  modified 2026-11-16). Despite "TEST" in the service name, this is the layer the city catalog publishes.
- 1,092 polygons; zone field `Zoning`, name `Zoning_Name`. Layer `lastEditDate` 2026-11-16, so it is current.
  Some polygons are invalid; the notebook runs `make_valid` first.
- The Ramsey County parcel layer has no zone field, so parcels get the zone under a representative
  point (spatial join, `lvtbuild.zoning.join_zoning`).
- Overlays (General Overlay Zoning, river corridor, floodplain, airport) are separate layers and are
  not modeled. Historical snapshots back to 2007 are in PrincipalZoning_OverTime (not used).

## Code
- Saint Paul Legislative Code, Title VIII Zoning Code, Chapters 60-69. Municode
  (library.municode.com/mn/st._paul) returned 403 to automated access, so I did not use it.
- Used: Zoneomics copy of Chapter 66, https://www.zoneomics.com/code/saint-paul-MN/chapter_8
  (Tables 66.221, 66.231, 66.321, 66.331, 66.421, 66.431, 66.521, 66.531, 66.921, 66.931 and notes),
  Chapter 63 (chapter_4; Sec. 63.201 "There are no requirements for a minimum number of parking
  spaces") and Chapter 65 (chapter_7; Sec. 65.143 mixed residential and commercial use).
- Currency: the copy's history notes include Ord 23-43 (H1/H2 1-4 unit reform, effective
  2023-11-26), Ord 25-34 (2025-07-16, parking), Ord 25-59 (2025-11-12, T district study) and
  Ord 25-72 (2025-12-10). I found no later amendment, but did not check 2026 ordinances.
- The city's "Zoning Basics" PDF on stpaul.gov still shows the pre-2023 R1-R4/RT districts and was not used.

## Rules table (rules.csv, 32 rows)
- by-right: H1, H2, RM1-RM3, T1-T4, T1M/T3M/T4M, OS, B1-B5, BC, IT, ITM, I1, F1-F6.
- conditional: I2 (CUP above 6 dwelling units). no: RL, I3, VP.
- Judgement calls (details in each row's `notes`):
  - **H1 / H2** allow "multiple-family dwelling" by right but cap principal units per lot at 4 / 5
    (6 with bonuses). The base caps are in the `max_units_per_lot` column (added 2026-11-24 for the
    final run; read by the shared prototype fit), alongside lot area per unit (1,500 / 1,000 sq ft). H2 height 36 ft (flat-roof limit) used.
  - **RM1-RM3** FAR depends on surface vs structured parking; the surface-parking (lower) FAR is
    used as most restrictive. **T2** uses 3.0 because the code gives it explicitly for "structured or no parking".
  - **B1-B3, IT, I1** allow housing only as "mixed residential and commercial use" with ground-floor
    commercial requirements (Sec. 65.143); treated as by-right, ground floor not modeled.
  - Heights recorded at base values; stepback allowances (B, T, I notes) and CUP heights are in notes.
  - T and B "no side/rear yard except 6 ft where walls have windows" recorded as 6.
  - T*M / ITM (districts with an adopted master plan) use base-district standards.
  - Ford districts (F1-F6) use the "Multifamily" building-type row of Table 66.931 (F1: "Multi-unit
    home"; F6: "Nonresidential or mixed").
- `lvtbuild.zoning.load_rules('st_paul')` passes.

## Join check (from model.ipynb)
- 83,420 parcels; 83,419 got a zone by spatial join (1 point fell outside every polygon).
- **99.3%** of all parcels (82,859) and 99.35% of residential, commercial and vacant parcels have a zone with a rules row.
- Unmatched: CA 494 (Capitol Area, zoned by the state Capitol Area Architectural and Planning
  Board under its own rules, not the city code), PD 66 (planned developments, site-specific), 1 with no zone.
- Parcel counts by zone are in zone_codes.csv.

## Known gaps
- H1/H2 unit-cap bonuses, per-building-type limits, overlays, contextual front setbacks,
  affordability FAR/unit bonuses and master-plan height increases are not captured.
- No National Zoning Atlas data was used.
