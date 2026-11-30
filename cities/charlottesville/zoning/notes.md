# Charlottesville, VA zoning setup

**UNREVIEWED.** Built by an agent on 2026-11-23 without the user-approval step of the setup-zoning
skill. Every row of `rules.csv` needs a human check against the code before results are relied on.

## Map

- Zone codes come from the parcel records themselves: City of Charlottesville GIS, OpenData_2
  MapServer layer 20 "Real Estate (Base Data) Active and Inactive Parcels", field `Zone`
  (https://gisweb.charlottesville.org/arcgis/rest/services/OpenData_2/MapServer/20), active
  parcels (`IsActive=1`), fetched 2026-11-23. Same table LVTShift uses. Attribute join, no spatial
  join. The service publishes no last-edited date. The codes are the current Development Code
  districts (R-A ... CM), not the pre-2024 codes, so the field has been updated since adoption.
- City zoning polygons also exist (OpenData_1 layer 48 "Zoning Multiple Area") but were not needed.
- Match: 15,816 of 15,816 active parcels (100%) have a zone with a rules row; 100% of residential,
  commercial and vacant parcels.

## Code

- *Chapter 34, Development Code of the City of Charlottesville*, adopted December 18, 2023
  (effective February 2024), city-hosted PDF:
  https://charlottesville.gov/DocumentCenter/View/11104/Development-Code-PDF (439 pages, cover
  "ADOPTED | DECEMBER 18, 2023"). Downloaded 2026-11-23 to `data/code/devcode.pdf`.
- District standards: Div. 2.2-2.7 (Sec. 2.2.2 R-A through 2.7.3 CV). Use permissions: Sec. 3.2.2
  (General household living is P in every district except CV). Parking: Sec. 4.5.4.C.1 "Off-street
  parking is not required" (TDM plan above 50,000 sq ft), so `parking_per_unit` = 0 everywhere.
- Amendments after the adopted PDF were not checked. **Legal status:** the code was voided by a
  default judgment on 2025-06-30 (Charlottesville Circuit Court), and the judgment was reversed on
  2025-08-22; later reports mention a settlement and/or a jury trial set for September 2026. The
  current status was not confirmed; the user must check that this code is in force.

## How the table was filled

- Base (no-bonus) heights and stories are used. Bonus heights (affordable dwelling unit bonus,
  Sec. 4.2) are in `notes`.
- R-A (3 dwellings/lot) and RN-A (1 dwelling/lot) are `no`: no 5+ unit building by right.
  CV is `no` (residential not allowed).
- R-B and R-C allow small apartment buildings by right but cap **dwellings per lot** (6 / 8 base)
  and **building footprint** (3,500 / 4,000 sq ft). The units cap is in `max_units_per_lot`, which
  the shared prototype fit (`lvtbuild.prototypes.density_cap_units`) now applies, so the notebook
  no longer patches the fit (the round-1 wrapper is removed). The footprint cap is kept in the extra
  column `max_footprint_sqft` for reference only: shared code does not read it. With the unit caps
  it rarely binds (6 units in a 3-story walk-up need about 2,000 sq ft of footprint); it would bind
  only on R-C two-story low-rise options (8 units need about 4,900 sq ft).
- Coverage that varies by unit count: the value for a 5+ unit building is used (R-B 65% for 5-8
  units, R-C 65% up to 8 units).
- Street setbacks are min/max ranges (e.g. 0 ft / 10 ft); the minimum is recorded. Side and rear
  minimums are 0 ft in the mixed-use districts (5 ft on an alley).

## Known gaps (not encoded)

- **Inclusionary requirement** (Sec. 4.2.2): projects of 10+ units outside R-A/RN-A/R-B/R-C must
  provide 10% of units at or below 60% AMI for 99 years (or pay a fee in lieu). The pro forma prices
  all units at market rent, so it overstates feasibility in the mixed-use districts.
- Transition standards next to lower-intensity districts (Sec. 2.10.7, Types A-D, X), build-to
  widths, maximum building widths (175-275 ft), outdoor amenity space (10-20%), ground-story
  heights (14 ft in NX/DX/IX) and overlays (ADC, IPP, HC, EC, NC, FHP) are not encoded.
- Lot width minimums (15-100 ft) are not in the schema.
