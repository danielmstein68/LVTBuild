# Spokane, WA: zoning in force in 2021 (for the backtest over time)

**UNREVIEWED.** Built by an agent on 2026-12-01. Every row of `rules.csv` needs a human check against the 2021 code before results are relied on.

## Next change: effective 2022 (`rules_until` = 2022)
- **Building Opportunity and Choices for All (BOCA), interim zoning Ord. C36232**, passed 2022-07-18, **effective 2022-08-27** (City of Spokane Planning Services, "BOCA developer outreach", 2022-08-17: "Effective date is August 27, 2022"). It added Chapter 17C.400 SMC: attached houses, duplexes, triplexes and fourplexes on all lots in RSF, RTF, RMF and RHD, notwithstanding maximum density; and, for center and corridor development at least 50% residential, **no maximum FAR**, heights of 55/70/150 ft (CC4 55/55/70) and reduced parking near transit. This is the first change after 2021 that touched apartment rules.
  - Ordinance text: `data/code_2021/c36232.pdf` (unsigned council copy, Wayback snapshot 2022-08-04 of static.spokanecity.org). Effective date: `data/code_2021/boca_dev_outreach_2022-08-17.pdf`.
- Later: Building Opportunity for Housing, Ord. C36459 (eff. 2024; RSF/RSF-C -> R1, RTF -> R2, multi-unit buildings in R1/R2); C36556 (center and corridor, 2024); RMF/RHD heights raised (Aug 2024); South Logan TOD (C36614, eff. 2025-01-12).
- Map changes in 2022 before BOCA: five site rezones effective 2022-01-08 (C36139-C36143) and one 2022-07-01 (C36208). The 2021 map below excludes them.

## Map (`data/zoning_2021_reconstructed.parquet`, field `zone_2021`)
No dated 2021 zoning layer was found: the city's ArcGIS Online `Zoning/FeatureServer/5` and the `services.spokanegis.org` MapServer layers (Public/MapSpokane_WM_Dynamic/45, PublicData/Planning_WM_Dynamic/33) all show today's zoning; an ArcGIS Online search found no 2019-2022 copy. The map is rebuilt from two dated sources:
1. **Today's city layer** (`data/zoning_layer_v2.parquet`, edited 2026-11-10), whose polygons carry `EffDate` and `Ordinance`. Polygons with no ordinance numbered C36139 or later (the first 2022 rezone) and no 2022+ effective date are taken as unchanged since 2021, with the BOH renames undone: R1 -> RSF, R2 -> RTF. (One 2005 polygon lists "C37758", read as a typo for C33758, which 17 other polygons with the same 2005-12-15 date carry.)
2. **2016 snapshot** of City of Spokane zoning, ArcGIS Online item d5c0df38a642492c8ce90353bb199c8e (`services1.arcgis.com/igNkUJZ7SGoMjDNi/.../Zoning/FeatureServer/0`, data last edited 2016-12-02; cached as `data/zoning_2016_ewu.parquet`). It fills the 29 polygons rezoned in 2022 or later (C36139-C36143, C36208, C36310-C36314, C36609-C36611, C36614). None of those 29 carries a 2017-2021 effective date, so the 2016 zone is taken as the 2021 zone.
- Check: on parcels in polygons unchanged since 2016, today's label (with R1 -> RSF, R2 -> RTF) matches the 2016 snapshot for 80,392 of 80,447 parcels (99.9%); the rest are boundary slivers and a few small rezones. In the 2022+ polygons filled from 2016, most parcels were RSF/RTF then (e.g. South Logan C36614: 191 parcels now RMF-40 and 165 now RHD-75 were RSF/RTF), as expected for upzonings.
- 763 of 81,357 parcels take their zone from the 2016 snapshot.
- Join: point inside each parcel (as today). Today's IDs present in the 2021 roll: 74,825; 99.9% match a row (unmatched: CA1-CA4, 76 parcels; 1 outside all polygons).

## Code (`data/code_2021/`, gitignored)
Spokane Municipal Code pages as archived by the Wayback Machine (snapshots 2020-08 to 2022-07, all before BOCA took effect; each page's "Effective Date" footer is 2005-2019 except 17C.124.110, 2021-05-06). Snapshot timestamps per section are in `sections_snapshots.json`; each row's `source_url` is the Wayback URL.
- Residential: Table 17C.110-2 (housing types; Multidwelling Structure N in RA/RSF/RTF, P in RMF/RHD), Table 17C.110-3 (ORD C35730, eff. 2019-02-27), 17C.110.205, 17C.110.215 (RMF/RHD height from the map suffix).
- Commercial: Table 17C.120-1 (residential P), Table 17C.120-2 (FAR nonresidential only; heights), 17C.120.220.
- Center and corridor: Tables 17C.122-1 to -4. Residential FAR: basic 1.0 (CC1), 0.5 (CC2), 1.0 (CC4); up to 2.0/1.5/1.5 with public amenities (no residential maximum in CC1-EC/CC2-EC with amenities). The basic value is entered. Heights 40/55/150 ft (CC4 40/40/70) by center type.
- Downtown: Table 17C.124-1 (PDF linked from the code page, Wayback 2022-01-07), Table 17C.124-2 (ORD C35346, 2016), 17C.124.220. Same as today's rows except parking.
- Industrial: Table 17C.130-1 note [2] and 17C.130.110: residential only within 1/4 mile of the Spokane River -> `conditional`.
- Parking: 1 per unit (Table 17C.230-2, ORD C35731, eff. 2019); CC/downtown per Table 17C.230-1 (1 per 1,000 gsf or 1 per unit; downtown only where Map 17C.230-M1 requires parking, not checked). Entered as 1.
- Not captured: Hamilton Form Based Code context areas CA1-CA4 (17C.123), plan districts and overlays, tall building standards (17C.250), height transitions next to RSF/RTF, RMF pitched-roof height bonus, design standards.
- CC setbacks to RSF/RTF lots (10 ft) are entered as 0 to match today's table convention; commercial zones carry 10 ft as rear, as today.

## Changes during 2021, confidence, unknown zones
- Changes effective during 2021: the 2020/2021 UDC maintenance ordinances C36023-C36027 (eff. 2021-05-06). Of the pages used, only 17C.124.110 (downtown limited uses, not apartment rules) carries a 2021 date. The residential pages (17C.110.115/.200/.215) are Oct 2020 snapshots and were not re-checked against a post-May-2021 copy (none archived before BOCA); their footers show effective dates of 2018-2019. No 2021 change to heights, FAR, density, setbacks or parking was found.
- `confidence`: every row `confirmed` (numbers read from the archived code in force in 2021). Entry conventions, not inferences: basic CC FAR entered (bonus in notes), CC 10 ft setback from RSF/RTF entered as 0, downtown parking entered as 1 although Map 17C.230-M1 exempts parts of downtown (map not checked).
- **Unknown zones** (no rows; passed as `zones_unknown` to the time test): CA1, CA2, CA3, CA4 (Hamilton Form Based Code, 17C.123; 76 parcels, 1 project of 14 units in the window).

## Coverage of the test window (market-rate projects finished 2021-2024, `built_projects` on today's parcels zoned with this map)
- 52 projects, 2,064 units. By zone: O-35 458, RSF 349, RMF 254, CC2-DC 248, DTU 134, DTG 117, GC-70 108, LI 97, CB-55 88, CC1-NC 73, CB-150 50, OR-55 26, CC4-DC 16, CA4 14, CC4-EC 12, CC1-DC 11, RHD-35 9.
- **Zones with a row: 99.3% of units** (only CA4, 14 units, is unclassified). **By-right zones: 77.7%** (RSF 349 units are in a `no` zone; LI 97 is `conditional`).
- 10 projects (349 units) finished 2021-2024 sit on parcels zoned RSF in 2021, where multi-dwelling structures were not permitted. They may be senior/group housing, PUDs, or sites rezoned before 2021 whose polygon dates were not recorded; not checked.
