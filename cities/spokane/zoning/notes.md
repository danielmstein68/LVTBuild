# Spokane, WA: zoning setup (2026-11-23)

**UNREVIEWED.** Built by an agent without user approval. Every row of `rules.csv` needs a human check against the official Spokane Municipal Code (SMC) Title 17C before results are relied on.

## Map
- **City of Spokane Zoning**, https://services.arcgis.com/3PDwyTturHqnGCu0/arcgis/rest/services/Zoning/FeatureServer/5 (owner `gisadmin_spokane`). 640 polygons. Data last edited 2026-11-10. Service description: "updated regularly to reflect the current municipal code and associated amendments".
- Fields: `ZoneLabel` (e.g. `GC-70`, `RHD-55`, `CC1-DC`), `ZoneCode`, `Height`, `Center`, `ZoneDesc`, `ZoneGen`, `Ordinance`, `EffDate`.
- **Zone code used: `ZoneLabel`.** Spokane sets height by a map suffix (SMC 17C.120.220: "Exceptions to the maximum structure height are designated on the official zoning map by a dash and a height listed after the zone map symbol (i.e., CB-150)") and Center & Corridor height by center type (NC/DC/EC). Both are in the label.
- The `Height` attribute does not always agree with the label (e.g. plain `RMF` polygons carry 35, the pre-2024 RMF height; some `GC-70` carry 55). The label is used.
- The older `services.spokanegis.org/.../MapSpokane_WM_Dynamic/MapServer/45` layer says it was last updated in 2012, so it was not used.
- Join: spatial join of a point inside each parcel (county assessor parcels clipped to city limits).

## Code
- The official SMC site (my.spokanecity.org/smc) and static.spokanecity.org are behind an Incapsula bot check (HTTP 403 to curl and to WebFetch). I did not try to get around it. web.archive.org was also unreachable.
- **Residential zones (17C.111):** from Washington Dept. of Ecology SEPA register copies of City of Spokane documents:
  - DocumentId 206094, "Co-living Housing Code Updates, October 8, 2025: Plan Commission Code Draft". It reproduces Tables 17C.111.115-1 (housing types allowed) and 17C.111.205-1/-2/-3 "as adopted in C36750" (Sept 22, 2025). Proposed changes in it (co-living rows, open space) do not touch the values used here. The co-living ordinance C36810 was adopted Dec 8, 2025.
  - DocumentId 177031, RMF/RHD text amendments (South Logan TOD, approved by Council Aug 12, 2024): RMF height 40 -> 55 ft, RHD 40 -> 75 ft. Matches the 2025 table.
- **Commercial (17C.120), Center & Corridor (17C.122), Downtown (17C.124), Industrial (17C.130):** third-party copy at zoneomics.com (`/code/spokane-WA/chapter_3`, `_4`, `_6`, `_7`), which shows amendments through ORD C36863 (effective June 10, 2026). **Third-party copy; check against the official code.**
- Parking: no minimums in the table (`parking_per_unit` = 0). Spokane repealed residential parking mandates in 2023-24 (BOH ordinance C36459 and C36556; City of Spokane "Report on off-street parking mandates", Urban Development Committee 2026-03-16; The Urbanist 2024-08-16). I did not read SMC 17C.230 itself.

## Rules (what is in `rules.csv`)
- **R1 and R2 are by-right multifamily.** Since Building Opportunity for Housing (Ord. C36459, effective 2024-01-01), Table 17C.111.115-1 permits "Multi-Unit Residential Building" in R1, R2, RMF and RHD (N only in RA). There is no density maximum on sites of 2 acres or less (10 du/ac in R1, 20 in R2 on sites over 2 acres; entered 2026-11-30 with `density_applies_above_sqft` = 87,120 after the first runs showed 275 large R1 lots carrying 65,000 of 220,000 feasible R1 units; checked against SMC 17C.111.205/.210 as amended by C36810, effective 2026-01-18). Building size in R1/R2 is limited by the per-building footprint: 2,450 sq ft on lots of 7,000 sq ft or less, 35% of lot area above that. `max_lot_coverage_pct` = 35 (most restrictive common value; on lots under 7,000 sq ft the 2,450 sq ft cap is above 35%, so small lots are understated). Total building coverage is 65% (R1) / 80% (R2). Height 40 ft. This makes 64,869 R1 parcels by-right for small walk-ups, which is what the code says but is a big driver of results.
- RMF 55 ft, RHD 75 ft base, 100% coverage, setbacks front 10 / side 5 / rear 10. Map suffixes (`RMF-40`, `RHD-35/55/70/75`) are taken as the height limit. I could not read SMC 17C.111.230 (height) to confirm this works the same way as in the commercial chapter.
- Commercial (O, OR, NR, CB, GC): residential household living P in all; FAR limits apply to nonresidential only; height from the map suffix; setbacks 0 except 10 ft from R-zoned lots (entered as rear 10); no lot coverage limit. Height transition within 150 ft of R1/R2 (40 ft at the line, +2 ft per ft) not modeled.
- Center & Corridor (Table 17C.122.200-2, Ord. C36556 2024): NC 55 ft; DC/corridor 75 ft (CC4 55); EC 150 ft (CC4 75); +15 ft amenity bonus not entered; no max FAR; setbacks 0 (10 ft from R1/R2).
- Downtown (Table 17C.124.210-1): DTC no height limit; DTG/DTU/DTS 12 stories where the map shows no height; map height applies otherwise (DTG-70 etc.); FAR applies to nonresidential only.
- LI / HI: residential household living is limited to sites within 1/4 mile of the Spokane River (17C.130.110), entered as `conditional` (not modeled).
- RA: multi-unit not permitted (`no`).
- Not captured: tall building standards (17C.250) above 50/70 ft, angled interior side setbacks in residential zones, design standards, open space (36-150 sq ft per unit), plan districts and overlays (Airfield overlay, shoreline, South Logan), development bonuses (17C.111.225 coverage bonus).

## Match
- 81,357 city parcels; **81,230 (99.8%) have a zone in rules.csv.** Unmatched: CA1 "Context Area 1" (126 parcels; standards not extracted) and 1 parcel outside all polygons.
- See `zone_codes.csv` for counts by zone.

## Files
- Code copies: `cities/spokane/data/code/` (gitignored): sepa_206094.pdf/.txt, sepa_177031.pdf/.txt, zoneomics_ch3/4/6/7.txt.
