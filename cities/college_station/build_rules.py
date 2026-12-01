"""Writes zoning/rules.csv for College Station. Run from cities/college_station.

Source: College Station Unified Development Ordinance (UDO). The official text is on Municode,
which blocks automated access, so the values are read from the Zoneomics copy (shows
amendments through Ord. 2023-4467, 9-14-2023) and cross-checked against the dimensional
attributes the city publishes on its zoning layer (gis.cstx.gov OpenData_PDS layer 17).
"""
import csv
from pathlib import Path

Z5 = "https://www.zoneomics.com/code/college-station-TX/chapter_5"
COLS = ["zone_code", "zone_name", "multifamily_allowed", "max_height_ft", "max_stories", "max_far",
        "max_lot_coverage_pct", "front_setback_ft", "side_setback_ft", "rear_setback_ft",
        "min_lot_area_per_unit_sqft", "max_density_du_per_acre", "min_lot_size_sqft",
        "parking_per_unit", "max_units_per_lot", "source_section", "source_url", "confidence", "notes"]
U = "UDO Sec. 6.3 Use Table (Multi-Family = P)"
PK = ("UDO Sec. 7.2 parking table: multi-family 1.5/bedroom for 1-BR units, 1/bedroom for 2+ BR; "
      "recorded 2.0 = a 2-BR unit (most restrictive common value for the model's 800 sq ft unit; "
      "a 1-BR unit needs 1.5).")
HP = ("No district height limit; the Low-Density Residential Height Protection (UDO Art. 7) limits "
      "height to 50% of the distance from a line shared with single-family/townhouse use or zoning, and "
      "Easterwood Airport zoning caps height near the airport; neither is a lot-level number.")
SRC = ("Read from the Zoneomics copy of the UDO (Municode, the official host, blocks automated access); "
       "agrees with the dimensional attributes on the city zoning layer where those exist. Confidence "
       "is 'inferred' because the copy may lag amendments after 2023.")

rows = [
    dict(zone_code="MF", zone_name="Multi-Family", multifamily_allowed="by-right", front_setback_ft=15,
         side_setback_ft=7.5, rear_setback_ft=20, max_density_du_per_acre=30, parking_per_unit=2.0,
         source_section=f"UDO 5.2.A Non-Clustered table (MF); {U}; 7.2", confidence="inferred",
         notes=f"Max height N/A in the table. {HP} Side 7.5 ft per building or group of contiguous "
               f"buildings (note h). Impervious cover set by drainage study (note m), not a number. "
               f"Min 12 du/acre. {PK} {SRC}"),
    dict(zone_code="R - 6", zone_name="High Density Multi-Family (retired district)",
         multifamily_allowed="by-right", front_setback_ft=25, side_setback_ft=7.5, rear_setback_ft=20,
         max_density_du_per_acre=30, parking_per_unit=2.0,
         source_section=f"UDO 5.6.A Retired Residential Districts (R-6); {U}; 7.2", confidence="inferred",
         notes=f"Retired district (no new rezonings) but in force where mapped. Height N/A. {HP} Front "
               f"may drop to 15 ft with rear access (note b); 25 recorded. {PK} {SRC}"),
    dict(zone_code="NG - 1", zone_name="Core Northgate", multifamily_allowed="by-right", parking_per_unit=1.5,
         source_section=f"UDO 5.8 NG Northgate Districts; 5.9 Design District table; {U}; 5.8 off-street parking 6.c",
         confidence="inferred",
         notes=f"No max height (airport zoning only), no density or FAR maximum, no property-line setbacks "
               f"(build 10-20 ft from back of curb). Min 2 stories and min FAR 1:1 (minimums, not modeled). "
               f"Exempt from the height protection. Residential parking is 75% of the Article 7 minimum: "
               f"0.75 x 2.0 = 1.5 per 2-BR unit; the Design Review Board may waive it. Recent towers here "
               f"reach 15-20 stories. {SRC}"),
    dict(zone_code="NG - 2", zone_name="Transitional Northgate", multifamily_allowed="by-right", parking_per_unit=1.5,
         source_section=f"UDO 5.8 NG Northgate Districts; 5.9 Design District table; {U}; 5.8 off-street parking 6.c",
         confidence="inferred",
         notes=f"As NG-1 (may develop under NG-1 standards); max setback from curb 25 ft; min FAR 0.75:1. "
               f"No height, density or FAR maximum. Parking 75% of Article 7 = 1.5 per 2-BR unit. {SRC}"),
    dict(zone_code="NG - 3", zone_name="Residential Northgate", multifamily_allowed="by-right", parking_per_unit=1.5,
         source_section=f"UDO 5.8 NG Northgate Districts; 5.9 Design District table; {U}; 5.8 off-street parking 6.c",
         confidence="inferred",
         notes=f"As NG-1: no height, density or FAR maximum, no property-line setbacks; min 2 stories, min "
               f"FAR 1:1. Parking 75% of Article 7 = 1.5 per 2-BR unit. {SRC}"),
    dict(zone_code="MU", zone_name="Mixed-Use", multifamily_allowed="by-right", rear_setback_ft=20, parking_per_unit=2.0,
         source_section=f"UDO 5.1.K and 5.2.A (MU); {U}; 7.2 (mixed-use structure residential area 1/bedroom)",
         confidence="inferred",
         notes=f"No min front/side setback (max front and side street 15 ft), no height or density maximum; "
               f"min 2 stories, min FAR 1:1, at least 30% residential floor area, ground-floor non-residential "
               f"along named corridors (not modeled). {HP} {SRC}"),
    dict(zone_code="MH", zone_name="Middle Housing", multifamily_allowed="by-right", max_height_ft=35,
         front_setback_ft=15, side_setback_ft=10, rear_setback_ft=40, min_lot_area_per_unit_sqft=800,
         max_density_du_per_acre=24, min_lot_size_sqft=8000, parking_per_unit=2.0, max_units_per_lot=12,
         source_section=f"UDO 5.2.B MH Middle Housing Product Types table (Medium Multiplex); {U} (Multiplex, Medium = P)",
         confidence="inferred",
         notes=f"Only 5+ unit form allowed is the Medium Multiplex: max 12 attached units per building, recorded "
               f"as 12 per lot (most restrictive: one building per lot). Min lot width 80 ft, depth 100 ft "
               f"(8,000 sq ft recorded as min lot size). Rear setback 40 ft, reducible to 20 with an alley or "
               f"front/side parking (40 recorded). Setback between structures 20 ft. Impervious cover by "
               f"drainage study. Parking rear only, at the Article 7 multi-family rate (2.0 per 2-BR unit). "
               f"{SRC} The city layer carries no MH dimensions."),
    dict(zone_code="WPC", zone_name="Wolf Pen Creek Development Corridor", multifamily_allowed="conditional",
         front_setback_ft=25, rear_setback_ft=15, min_lot_size_sqft=2400,
         source_section=f"UDO 5.8.A, 5.9 (WPC); {U} (Multi-Family = C (a))", confidence="inferred",
         notes=f"Multi-family is a conditional use (note a); only multi-family built before January 2002 is "
               f"permitted by right. No height limit (scale reviewed by Design Review Board). {SRC}"),
    dict(zone_code="PDD", zone_name="Planned Development District", multifamily_allowed="site-specific",
         source_section="UDO 5.7 Planned Districts", confidence="confirmed",
         notes='Rules set by each PDD ordinance (the city layer names a base district in Comments, e.g. "Base '
               'zoning district R-4 Multi-Family"). The model cannot size projects here; coverage counts the building.'),
    dict(zone_code="P-MUD", zone_name="Planned Mixed-Use Development", multifamily_allowed="site-specific",
         source_section=f"UDO 5.7 Planned Districts; {U}", confidence="confirmed",
         notes="Multi-family permitted; standards set by each concept plan."),
    dict(zone_code="RDD", zone_name="Redevelopment District", multifamily_allowed="site-specific",
         source_section="UDO 5.10 RDD Redevelopment District", confidence="confirmed",
         notes="Rezoning by site plan on commercial property; standards set case by case."),
    dict(zone_code="C - U", zone_name="College and University", multifamily_allowed="no", source_section=U,
         confidence="confirmed", notes="Use table: multi-family not permitted (educational facility district)."),
]
NO = [("GS", "General Suburban"), ("RS", "Restricted Suburban"), ("R", "Rural"), ("E", "Estate"),
      ("WRS", "Wellborn Restricted Suburban"), ("R - 1B", "Single Family Residential (retired)"),
      ("T", "Townhouse"), ("D", "Duplex"), ("MHP", "Manufactured Home Park"), ("GC", "General Commercial"),
      ("O", "Office"), ("SC", "Suburban Commercial"), ("WC", "Wellborn Commercial"),
      ("CI", "Commercial Industrial"), ("BP", "Business Park"), ("BPI", "Business Park Industrial"),
      ("C - 3", "Light Commercial (retired)"), ("M - 1", "Light Industrial (retired)"),
      ("M - 2", "Heavy Industrial (retired)"), ("R & D", "Research and Development (retired)"),
      ("NAP", "Natural Areas Protected")]
for code, name in NO:
    rows.append(dict(zone_code=code, zone_name=name, multifamily_allowed="no", source_section=U,
                     confidence="confirmed", notes="Use table: multi-family and dormitories not permitted."))
for r in rows:
    r.setdefault("source_url", Z5)

out = Path(__file__).resolve().parent / "zoning" / "rules.csv"
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", out, len(rows), "rows")
