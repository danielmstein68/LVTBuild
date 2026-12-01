# Saint Paul, MN: zoning as of 2021 (for the backtest over time)

**UNREVIEWED.** Built by an agent on 2026-12-01 for `time_test.py` (start year 2021). Every row needs
checking against the code text in force in early 2021 before results are relied on.

## Next change (rules_until = 2023)
- Ord 23-43 (1-4 Unit Housing Study, Phase 2), adopted 2023-10-18, effective **2023-11-26**: replaced
  R1-R4, RT1 and RT2 with H1/H2 and rewrote RL. The city's zoning archive has snapshots dated
  2023-11-25 (old districts) and 2023-11-26 (H1/H2), which confirms the date. The time test cuts its
  window at 2023 + 2 = 2025, the same as its requested end.
- Changes during the start year go into this table: Ord 21-27 repealed all minimum parking
  requirements, effective **2021-10-01**, so every row has `parking_per_unit` 0.
- Checked for an earlier apartment-rule change between 2022 and Ord 23-43; none found:
  - Ord 22-1 (Phase 1, adopted 2022-01-19, effective 2022-03-05; text cached in
    `data/code/asof2021/ord_22-1.pdf`): ADUs, accessory buildings, one-family side yards in RM1-RM2,
    front-setback averaging method, building separation. The RM rows' numbers are restated unchanged.
  - The Planning Commission's 2022 annual report lists only Phase 1 and consent-petition amendments
    (Ord 22-33) adopted in 2022. The T district study started in 2022 but was adopted by Ord 25-59
    (2025-11-12). East Grand Avenue overlay (Ord 23-57, 12-13-23) came after Ord 23-43. The river
    corridor (MRCCA) overlay update of 2023 changes an overlay, which neither table models.
  - Ord 21-35 (10-13-21) and later ordinances amended the Ford table (see Coverage).

## Map
- City of Saint Paul ArcGIS Online, service `PrincipalZoning_OverTime` ("An archive of the city's
  Principal Zoning layer, as available digitally over time"), layer 5 "Principal Zoning - February
  19th, 2021":
  https://services1.arcgis.com/9meaaHE3uiba0zr8/arcgis/rest/services/PrincipalZoning_OverTime/FeatureServer/5
- 1,234 polygons, zone field `Zoning`. Cached as `data/stpaul_zoning_2021.gpq`. The whole city is
  taken from this layer (today's map is not used to fill anything).
- Joined to the 2021 parcel roll by representative point (`join_zoning`), after `make_valid`.

## Code (in force February 2021)
Municode (the codifier) blocks automated access, so the 2021 text was assembled from dated city
documents, cross-checked against the amendment history notes in today's code:
- **R1-R4, RL, RT1, RT2 (Tables 66.221, 66.231):** the text deleted by Ord 23-43
  (https://www.stpaul.gov/sites/default/files/2024-02/Ordinance23-43_121323.pdf, pp. 23-26: the
  struck-out use and dimensional tables). Uses: RL, R1-R4 one-family only; RT1 one- and two-family;
  RT2 adds three- and four-family dwellings and townhouses; multiple-family (5+) only in RM1-RM3.
  Dimensional values agree with the RM study table (Sept 2020) and the 2015 Zoning Basics summary.
- **RM1-RM3:** the FAR-based rows adopted by the RM study (Ord 20-28/20-30, Sept 2020), as quoted in
  the 2021-09-03 Planning Commission packet
  (https://www.stpaul.gov/sites/default/files/2021-08/2021.09.03%201-4%20Unit%20Infill%20Housing%20Zoning%20Study%20PC%20packet.pdf, p. 31)
  and in the Ord 23-43 deletions. The RM study's proposed text
  (https://www.stpaul.gov/sites/default/files/Media%20Root/Planning%20%26%20Economic%20Development/Proposed%20RM%20Study%20Code%20Amendments.pdf)
  gives the RT2 change (2,500 to 2,000 sq ft per unit; the 9,000 sq ft multifamily minimum lot deleted).
- **T1-T4 (Table 66.331):** the city's Zoning Basics summary
  (https://www.stpaul.gov/sites/default/files/Media%20Root/Zoning%20Basics%20Updated.pdf; cached as
  `data/code/Zoning_Basics_Updated.pdf`), whose copy of the table ends with Ord 15-20 (6-10-15). Today's
  history note for Sec. 66.331 lists no amendment between Ord 15-20 and Ord 21-27 (8-18-21), so this
  is the 2021 table. T was rewritten by Ord 25-59 (2025-11-12), so these rows differ from today's:
  "Multifamily" building-type values (T1 1,700 sq ft/unit and 25 du/acre on 1+ acre; T2 FAR 2.0 with
  surface parking; T3 45 ft for multifamily, 55 ft for mixed-use buildings; T4 75 ft, no FAR max).
- **OS, B1-B5, BC (Table 66.431):** history is Ord 20-28 (9-9-20), then only Ord 25-34 (7-16-25);
  the values match the Zoning Basics summary, so today's rows are kept.
- **IT, ITM, I1-I3 (Table 66.531):** unchanged since Ord 15-20; today's rows kept.
  I2's housing status (today: conditional above 6 units) was not confirmed for 2021 (the use table was
  amended after 2021); kept as `conditional`. No building in the window was in I zones.
- **Parking:** none (Ord 21-27, effective 2021-10-01, in the start year). Before that, Table 63.207
  required 1-2 spaces per apartment by room count (T districts 25% less, none in B4/B5), per the
  Planning Commission parking memo of 2021-03-19 (cached in `data/code/asof2021/`).
- Where the code offers surface vs structured parking FARs (RM, T2), the surface value is used as most
  restrictive: the 2021 code gives no FAR for buildings with no parking.

## Coverage
- Market-rate projects finished 2021-2025 (`built_projects`, matched to the 2021 roll): 23 projects,
  2,067 units (including one already under construction at the start). By 2021 zone: T3 1,164,
  T2 307, RM2 177, B5 142, F5 97, B2 80, B3 60.
- In a zone with a rules row: **95.3%** of those units (1,970), all of it in `by-right` zones.
  Not classified: F5 (97 units, 4.7%).
- Ford districts F1-F6 are passed to the time test as `zones_unknown`, so their parcels and the F5
  project are left out rather than counted as misses.
- Ford districts F1-F6 are left out: the Ford table (Sec. 66.931) was amended by Ord 21-35 (10-13-21),
  Ord 23-30 and Ord 26-25, and no 2021 text of it was found, so today's values can't stand in.
  Also unclassified: CA (Capitol Area, state rules) and PD (planned developments), as in today's setup.
- Parcels: 99.05% of the 83,308 parcels in the 2021 roll have a zone with a rules row; 1 parcel has no zone.
- `lvtbuild.zoning.load_rules('st_paul', as_of=2021)` passes.

## Confidence (`confidence` column)
- `confirmed`: RL, R1-R4, RT1, RT2, RM1-RM3. Read from code text bracketing 2021: the RM study table
  (Sept 2020), the 2021-09-03 packet's existing text, Ord 22-1's restated RM rows, and the text
  deleted by Ord 23-43, which agree.
- `inferred`: T1-T4, T3M, T4M (from the city's Zoning Basics summary, not the code text); OS, B1-B5, BC,
  IT, ITM, I1-I3, VP (today's rows, kept because the history notes show no dimensional amendment
  between 2021 and today apart from parking); I2's 2021 housing status is unconfirmed.
- The time test reports 92% of matched window units in inferred zones (mostly T2/T3).

## Known gaps
- RM study FARs are from a September 2021 packet that quotes the code after Ord 21-27; that ordinance
  changed parking, and the RM FAR values are the same in the Ord 23-43 deletions.
- Density/height bonuses, CUP heights, master-plan heights (T3M note l) and overlays are not modeled.
