"""Writes zoning/rules.csv for Phoenix. UNREVIEWED: values transcribed by an agent;
see zoning/notes.md for sources and caveats. Re-run to regenerate."""
import pandas as pd

SR = "https://web-prod.phoenix.gov/content/dam/phoenix/pddsite/documents/staffreports/z-ta-1-25-y-and-z-3-25-4-7-8-combined-staff-report.pdf"
ZO13 = "https://www.zoneomics.com/code/phoenix-AZ/chapter_13"
PRK = "702.C (1.5 spaces per dwelling unit, multi-family)"
rows = []

def add(code, name, mf, h=None, st=None, cov=None, f=None, s=None, r=None, dens=None, park=None,
        sec=None, url=None, notes=""):
    rows.append(dict(zone_code=code, zone_name=name, multifamily_allowed=mf, max_height_ft=h,
                     max_stories=st, max_far=None, max_lot_coverage_pct=cov, front_setback_ft=f,
                     side_setback_ft=s, rear_setback_ft=r, min_lot_area_per_unit_sqft=None,
                     max_density_du_per_acre=dens, min_lot_size_sqft=None, parking_per_unit=park,
                     source_section=sec, source_url=url, notes=notes))

# Single-family districts: multi-family 'np' in Table 608.D (RE-35..R1-6).
for code, name in [("RE-35", "Single-Family Residence RE-35"), ("R1-18", "Single-Family Residence R1-18"),
                   ("R1-10", "Single-Family Residence R1-10"), ("R1-8", "Single-Family Residence R1-8"),
                   ("R1-6", "Single-Family Residence R1-6")]:
    add(code, name, "no", sec="Table 608.D (Multi-Family: np)", url=SR,
        notes="Multi-family not permitted. Middle Housing overlay (Sec. 632, within 1 mile of Downtown) allows up to 4 units per lot, below the 5-unit threshold.")
for code, name in [("RE-43", "Single-Family Residence RE-43"), ("RE-24", "Single-Family Residence RE-24"),
                   ("R1-14", "Single-Family Residence R1-14"), ("S-1", "Ranch or Farm Residence")]:
    add(code, name, "no", sec="District name (single-family); not in Table 608.D excerpt", url=SR,
        notes="Classified as no multi-family from the district's name and purpose; section text not reviewed.")

# Multi-family districts: Planned Residential Development (PRD) option, the option used for apartment
# complexes (site plan review per Sec. 507, administrative). Perimeter setbacks used (street 20 / other 15).
PRD_NOTE = ("PRD option (Table {t}, column B). Multi-family 'pc7' in Table 608.D = permitted unless the site is platted as a "
            "single-family subdivision (608.E.7). Density {d} du/ac gross base, {b} with bonus (608.H). Height: {hn}. "
            "Coverage 60% total for development. Setbacks are the PRD development-perimeter building setbacks "
            "(perimeter street 20 ft, other property line 15 ft; landscape setback 15 ft); individual-lot setbacks are 10 ft front, none rear/side. "
            "15-ft max height within 10 ft of a single-family district, +1 ft per ft of setback. Standard option: {std}. "
            "Parking 1.5 spaces per unit (702.C). Text from Exhibit A of the Z-TA-1-25-Y staff report (Aug 29 2025); "
            "adoption as Ordinance G-7446 not confirmed.")
H30 = "3 stories and 30 ft within the first 150 ft of the development perimeter, +1 ft per 5 ft of further setback to 4 stories / 48 ft (most restrictive common value recorded: 30 ft / 3 stories)"
H40 = "3 stories and 40 ft within the first 150 ft of the development perimeter, +1 ft per 5 ft of further setback to 4 stories / 48 ft (most restrictive common value recorded: 40 ft / 3 stories)"
add("R-2", "Multifamily Residence R-2", "by-right", 30, 3, 60, 20, 15, 15, 10.5, 1.5, "614; Table 614.1; 608.D; " + PRK, SR,
    PRD_NOTE.format(t="614.1", d=10.5, b=12.0, hn=H30, std="10.0 du/ac, 2 stories / 30 ft, setbacks 20 front / 25 rear / 10 side"))
add("R-3", "Multifamily Residence R-3", "by-right", 30, 3, 60, 20, 15, 15, 15.5, 1.5, "615; Table 615.1; 608.D; " + PRK, SR,
    PRD_NOTE.format(t="615.1", d=15.5, b=17.5, hn=H30, std="14.5 du/ac, 2 stories / 30 ft, setbacks 25 front / 15 rear / 10 side"))
add("R-3A", "Multifamily Residence R-3A", "by-right", 40, 3, 60, 20, 15, 15, 23.0, 1.5, "616; Table 616.1; 608.D; " + PRK, SR,
    PRD_NOTE.format(t="616.1", d=23.0, b=26.5, hn=H40, std="22.0 du/ac, 2 stories / 30 ft, setbacks 25 front / 15 rear / 10 side"))
add("R-4", "Multifamily Residence R-4", "by-right", 40, 3, 60, 20, 15, 15, 30.0, 1.5, "617; Table 617.1; 608.D; " + PRK, SR,
    PRD_NOTE.format(t="617.1", d=30.0, b=35.0, hn=H40, std="29.0 du/ac, 3 stories / 40 ft, setbacks 20 front / 15 rear / 10 side"))
add("R-5", "Multifamily Residence R-5", "by-right", 48, 4, 60, 20, 15, 15, 45.5, 1.5, "618; Table 618.1; 608.D; " + PRK, SR,
    PRD_NOTE.format(t="618.1", d=45.5, b=52.5, hn="4 stories and 48 ft in both options", std="43.5 du/ac, 4 stories / 48 ft, setbacks 20 front / 15 rear / 10 side"))

# Commercial districts: residential other than single-family 'as permitted in the R-5 district', built to R-3 standards.
for code, name, sec in [("C-1", "Neighborhood Retail C-1", "622.C.2; 622.E.1"),
                        ("C-2", "Intermediate Commercial C-2", "623.C.2; 623.E.1"),
                        ("C-3", "General Commercial C-3", "624.E.1")]:
    add(code, name, "by-right", 30, 3, 60, 20, 15, 15, 15.5, 1.5, sec + "; Table 615.1; " + PRK, SR,
        "Multi-family 'shall conform to the yard, height, area and density requirements set forth in Section 615 for the R-3 district "
        "except as otherwise provided herein'; R-3 PRD values used (see R-3 row). Sub-items b-c of E.1 are elided ('***') in the staff "
        "report and were not reviewed; they may allow more. Inside the downtown redevelopment area (Resolution 15143) R-5 standards apply "
        "instead; not mapped here.")

# Walkable Urban (WU) Code, Chapter 13. Transect sets height and coverage; no density cap; frontage setbacks are maximums.
WU_NOTE = ("Walkable Urban Code transect {t}. Height and coverage from Sec. 1303 (Zoneomics copy; official text blocked). Primary frontage "
           "setback is a maximum (build-to), so the minimum is 0; side and rear 0 ft minimum. No density limit in Sec. 1303. Multi-family "
           "permitted in T4-T6 (Sec. 1306). Parking 0.75 spaces/unit: Zoneomics Table 1307.1 shows 0.75 for T4 (T5/T6 cells illegible) and the "
           "Z-TA-8-23-Y amendment summary (Quarles) states 0.75 per unit for WU multifamily; T5/T6 not verified. Stories not limited by the code.")
for t, h, cov in [("T4:2", 30, 70), ("T4:3", 40, 70), ("T5:2", 30, 80), ("T5:3", 48, 80), ("T5:5", 56, 80),
                  ("T5:6", 80, 80), ("T5:7", 100, 80), ("T6:7", 100, 90), ("T6:15", 180, 90), ("T6:22", 250, 90)]:
    add(f"WU {t}", f"Walkable Urban {t}", "by-right", h, None, cov, 0, 0, 0, None, 0.75,
        "1303 (transect lot standards); 1306; 1307 Table 1307.1", ZO13, WU_NOTE.format(t=t))
add("WU T3:2", "Walkable Urban T3:2", "no", 30, None, 60, 20, 3, 20, None, None, "1303; 1306 (Multi-family NP in T3)", ZO13,
    "T3 transect: multi-family not permitted (Sec. 1306).")
add("WU T6:HWR", "Walkable Urban T6 Height Waiver", "conditional", None, None, 90, 0, 0, 0, None, 0.75, "1303 (T6 height waiver)", ZO13,
    "Height set by the zoning case that approved the waiver; no numeric height in Sec. 1303. Not modeled.")

df = pd.DataFrame(rows)
df.to_csv("zoning/rules.csv", index=False)
print(len(df))
