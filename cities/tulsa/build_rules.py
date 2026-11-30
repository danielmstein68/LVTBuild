"""Writes zoning/rules.csv for Tulsa from the Tulsa Zoning Code (Title 42), as amended
and effective October 26, 2026 (https://tulsaplanning.org/plans/TulsaZoningCode.pdf).

UNREVIEWED: values transcribed by an agent from the code PDF; check against the code before use.
"""
from pathlib import Path

import pandas as pd

URL = "https://tulsaplanning.org/plans/TulsaZoningCode.pdf"
COLS = ["zone_code", "zone_name", "multifamily_allowed", "max_height_ft", "max_stories", "max_far",
        "max_lot_coverage_pct", "front_setback_ft", "side_setback_ft", "rear_setback_ft",
        "min_lot_area_per_unit_sqft", "max_density_du_per_acre", "min_lot_size_sqft",
        "parking_per_unit", "source_section", "source_url", "notes"]
N = None
rows = []


def r(code, name, mf, h, far, front, side, rear, per_unit, min_lot, park, sect, notes):
    rows.append([code, name, mf, h, N, far, N, front, side, rear, per_unit, N, min_lot, park,
                 sect, URL, notes])


R = "Tables 5-2, 5-2.5, 5-3; Table 55-1"
SF = "Single-family district. Apartment/Condo building type prohibited (Table 5-2.5)."
r("RE", "Residential Single-family Estate", "no", 35, N, 35, 15, 25, N, 22500, 1, R, SF)
r("RS-1", "Residential Single-family 1", "no", 35, N, 35, 5, 25, N, 13500, 1, R, SF)
r("RS-2", "Residential Single-family 2", "no", 35, N, 30, 5, 25, N, 9000, 1, R,
  SF + " Street setback 35 on arterials, 30 other.")
r("RS-3", "Residential Single-family 3", "no", 35, N, 25, 5, 20, N, 6900, 1, R,
  SF + " Duplex by special exception. Street setback 35 on arterials, 25 other.")
r("RS-4", "Residential Single-family 4", "no", 35, N, 20, 5, 20, N, 5500, 1, R,
  SF + " Duplex by special exception. Street setback 35 on arterials, 20 other.")
r("RS-5", "Residential Single-family 5", "no", 35, N, 20, 5, 20, N, 3300, 1, R,
  SF + " 3+ households only as cottage house development (P) or multi-unit house of 3-4 units"
  " (S; 1,100 sf lot area per unit).")
r("RD", "Residential Duplex", "no", 35, N, 25, 5, 20, N, 5500, 1, R,
  "Duplex P; multi-unit house (3-4 units) S; Apartment/Condo prohibited.")
r("RT", "Residential Townhouse", "no", 35, N, 10, 5, 20, N, 5500, 1, R,
  "Townhouses and multi-unit houses (3-4 units, 1,800 sf/unit) P; Apartment/Condo prohibited."
  " Street setback 35 on arterials.")
APT = ("Apartment/Condo P (Table 5-2.5). Values are the Apartment/Condo rows of Table 5-3. Side setback"
       " {s} ft for apartment/condo (Table 5-3 note {n}). Street setback 10 ft on arterials and other"
       " streets. Min open space per unit {o} sf (not modeled). Screening wall where abutting"
       " RE/RS/AG-R (40.030). Parking 1.0/unit (Table 55-1; 0 in PI overlay).")
r("RM-0", "Residential Multi-family 0", "by-right", 35, N, 10, 10, 20, 2900, 10000, 1, R,
  APT.format(s=10, n=6, o=1200) + " Min lot width 100 ft.")
r("RM-1", "Residential Multi-family 1", "by-right", 35, N, 10, 10, 20, 1750, 10000, 1, R,
  APT.format(s=10, n=6, o=600) + " Min lot width 100 ft.")
r("RM-2", "Residential Multi-family 2", "by-right", 35, N, 10, 10, 10, 1100, 6000, 1, R,
  APT.format(s=10, n=6, o=200) + " Min lot width 50 ft.")
r("RM-3", "Residential Multi-family 3", "by-right", N, N, 10, 25, 20, 400, 24000, 1, R,
  APT.format(s=25, n=7, o="no") + " Table 5-3 sets no maximum height for RM-3. Min lot width 100 ft.")
r("RMH", "Residential Manufactured Housing", "no", 35, N, 25, 10, 15, N, 5500, 1, R,
  "Manufactured housing; Apartment/Condo prohibited.")

MX = "Tables 10-2, 10-4 to 10-8; Table 55-1"
HEIGHTS = {"35": 35, "45": 45, "55": 55, "65": 65, "U": None}
MX_CODES = ["MX1-P-35", "MX1-P-65", "MX1-P-U", "MX1-U-35", "MX1-U-45", "MX1-U-55", "MX1-U-U",
            "MX1-V-35", "MX1-V-55", "MX1-V-65", "MX1-V-U", "MX1-F-35", "MX2-P-35", "MX2-P-65",
            "MX2-P-U", "MX2-U-35", "MX2-U-45", "MX2-U-U", "MX2-V-35", "MX2-V-55", "MX2-V-65",
            "MX2-V-U", "MX2-F-65", "MX3-F-65", "MX3-V-55", "MX3-V-U", "MX3-U-U"]
USE = {"MX1": "Neighborhood Mixed-use", "MX2": "Community Mixed-use", "MX3": "Regional Mixed-use"}
CHAR = {"P": "Pedestrian", "U": "Urban", "V": "Variable", "F": "Flexible"}
for code in MX_CODES:
    u, c, h = code.split("-")
    hgt = HEIGHTS[h]
    front = 5 if c == "F" else 0
    min_lot = 3500 if c == "P" else 7500
    if c == "P":
        bt = ("-P allows only vertical mixed-use buildings, not the stand-alone Apartment/Condo"
              " building type: housing must sit over ground-floor non-residential space. Min lot"
              " 3,500 sf. ")
    else:
        bt = "Apartment/Condo building type permitted; min lot 7,500 sf, width 50 ft. "
    hs = "unlimited" if hgt is None else f"{hgt} ft"
    st = "5 (other buildings, Table 10-7)" if c == "F" else "0, with a build-to zone"
    note = (f"Household living P in {u} (Table 10-2). Character -{c} ({CHAR[c]}). " + bt
            + f"Height {hs} (Table 10-8); within the setback from an R-zoned lot, height is limited"
            " to 40 ft plus 1 ft per 6 in of extra setback (10.040-B). Setbacks: street " + st
            + "; abutting R district 10 (recorded as rear); abutting nonresidential 0 (recorded as"
            " side); alley 5. Min open space 100 sf/unit (not modeled). Parking 1.0/unit"
            " (Table 55-1).")
    r(code, f"{USE[u]}, {CHAR[c]} character, height {h}", "by-right", hgt, N, front, 0, 10, N,
      min_lot, 1, MX, note)

OC = "Tables 15-2, 15-2.5, 15-3; Table 55-1"
OCN = ("Three or more households P; Apartment/Condo building type P (Tables 15-2, 15-2.5)."
       " Table 15-3: street setback 10; setback from AG/AG-R/R districts 10 (recorded as rear; side"
       " recorded as 0 since none applies away from R){x}. No lot area per unit, open space or"
       " coverage limits. Parking 1.0/unit (Table 55-1).")
NEXT_R = "; next to RE/RS/RD, +2 ft setback per ft of height above 15 ft (Table 15-3 note 2)"
r("OL", "Office Low", "by-right", 35, 0.40, 10, 0, 10, N, N, 1, OC, OCN.format(x="; FAR 0.40; height 35 ft"))
r("OM", "Office Medium", "by-right", N, 0.50, 10, 0, 10, N, N, 1, OC, OCN.format(x="; FAR 0.50" + NEXT_R))
r("OMH", "Office Medium-High", "by-right", N, 2.00, 10, 0, 10, N, N, 1, OC, OCN.format(x="; FAR 2.00" + NEXT_R))
r("OH", "Office High", "by-right", N, 8.00, 10, 0, 10, N, 10000, 1, OC, OCN.format(x="; FAR 8.00; min lot 10,000 sf"))
r("CS", "Commercial Shopping", "by-right", N, 0.50, 10, 0, 10, N, N, 1, OC, OCN.format(x="; FAR 0.50" + NEXT_R))
r("CG", "Commercial General", "by-right", N, 0.75, 10, 0, 10, N, N, 1, OC, OCN.format(x="; FAR 0.75" + NEXT_R))
r("CH", "Commercial High", "by-right", N, N, N, N, N, N, N, 1, OC,
  "Apartment/Condo P. Table 15-3 sets no FAR, height, setback or coverage limit for CH."
  " Parking 1.0/unit (Table 55-1).")
r("CBD", "Central Business", "by-right", N, N, N, N, N, N, N, 0, OC,
  "Apartment/Condo P. Table 15-3 sets no FAR, height, setback or coverage limit for CBD."
  " Table 55-1 requires no parking in CBD (0.00).")
r("IL", "Industrial Light", "no", N, N, 10, N, 75, N, N, 1, OC,
  "Three+ households S, but Apartment/Condo building type prohibited (Table 15-2.5); mixed-use"
  " buildings by special exception only.")
r("IM", "Industrial Moderate", "no", N, N, 10, N, 75, N, N, 1, OC, "Household living of 2+ prohibited (Table 15-2).")
r("IH", "Industrial Heavy", "no", N, N, 10, N, 75, N, N, 1, OC, "Household living of 2+ prohibited (Table 15-2).")

r("AG", "Agricultural", "no", N, N, N, N, N, N, N, 1, "Table 25-1", "Single household only.")
r("AG-R", "Agricultural-Residential", "no", N, N, N, N, N, N, N, 1, "Table 25-1", "Single household only.")
r("PK", "Parking", "no", N, N, N, N, N, N, N, N, "Section 25.030", "Parking district; no household living.")
r("SR", "Scientific Research", "no", N, N, N, N, N, N, N, 1, "Table 25-5", "No household living (group living only).")
r("CO", "Corridor", "site-specific", N, N, N, N, N, N, N, N, "Section 25.040-B, -D, -E; Table 25-4.5",
  "Every use, Apartment/Condo included, is P* = allowed only if in the approved development plan"
  " (25.040-B, Table 25-4.5). Lot and building regulations are set at development plan approval"
  " by the city council (25.040-D); rezoning to CO needs a map amendment plus development plan"
  " (25.040-E1). Rules are set project by project, so no numbers.")
r("IMX", "Institutional Mixed-use", "by-right", N, N, 20, N, 5, N, 7500, 1,
  "Section 25.060; Tables 25-7, 25-7.5, 25-8",
  "Apartment/Condo P. No maximum height except transitions near HP/R/AG-R (25.060-E). Street:"
  " build-to zone 10/20 ft on arterials, 20/30 on other streets (20 recorded). No side setback;"
  " rear 5. Min district area 5 acres.")
for m in ["MPD-2", "MPD-4", "MPD-5", "MPD-6", "MPD-7", "MPD-8", "MPD-9"]:
    r(m, "Master Planned Development", "site-specific", N, N, N, N, N, N, N, N, "Section 25.070-D, -F",
      "Use regulations and lot and building standards are set by each MPD's development plan at"
      " approval by the city council (25.070-F). Rules are set project by project, so no numbers.")
r("MPD-FBC1", "Master Planned Development - Form-Based Code 1", "site-specific", N, N, N, N, N, N,
  N, N, "Section 1.110-B2; Title 42-B",
  "Former FBC district (Pearl District / Sixth Street). 1.110-B2b: the Title 42-B Chapter 3"
  " regulating plan (Section 302) serves as the development plan for MPD-FBC-1, with Title 42-B"
  " Chapters 4-6 as its building form, urban space and parking standards. Title 42-B is not in the"
  " Title 42 PDF (kept at the land use administrator's office, 1.110-B2d) and was not found online,"
  " so no numbers. Treated as an MPD with a fixed development plan.")

df = pd.DataFrame(rows, columns=COLS)
out = Path(__file__).resolve().parent / "zoning" / "rules.csv"
out.parent.mkdir(exist_ok=True)
df.to_csv(out, index=False)
print(len(df), "rows ->", out)
