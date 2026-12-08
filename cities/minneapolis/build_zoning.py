"""Build cities/minneapolis/zoning/ (rules.csv, zone_codes.csv) for LVTBuild.

UNREVIEWED: nobody has checked this table against the code yet.

Minneapolis zoning has two layers on every lot (Title 20, effective July 1, 2023):
- a primary zoning district (Chapter 530) that sets which USES are allowed
  (Table 545-1), e.g. UN2 Urban Neighborhood 2, CM3 Community Mixed Use; and
- a built form overlay district (Chapter 540) that sets the ENVELOPE: FAR
  (Table 540-2), height (Table 540-6), lot coverage (Table 540-23), yards
  (Tables 540-18/540-20, 540.880) and lot size (Tables 540-15/16/17).
Several envelope rules also depend on the primary district's category
(UN/RM vs CM/DT/PR/TR). LVTBuild takes one zone code per parcel, so the zone
code here is the pair: "<primary>_<built form>", e.g. "UN3_BFC6".

Run:  python build_zoning.py   (needs data/ caches from mpls_data.py)
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd

from mpls_data import zoning_layer

HERE = Path(__file__).resolve().parent
ZDIR = HERE / "zoning"

CODE_PDF = "https://minneapolis2040.com/media/1984/minneapolis-zoning-code-july-1-2023.pdf"
BF_HANDBOOK = ("https://www.minneapolismn.gov/media/-www-content-assets/documents/"
               "planning-and-zoning/Built-Form-Districts-Handbook.pdf")
LU_HANDBOOK = ("https://www.minneapolismn.gov/media/-www-content-assets/documents/"
               "planning-and-zoning/Land-Use-Handbook.pdf")

# Primary districts: name and whether a multiple-family dwelling of 4+ units is
# allowed (Table 545-1, row "Multiple-family dwelling, four (4) units or more":
# P in UN2-DT2, C in PR1, blank in UN1/PR2/TR1). Column positions checked
# against the PDF word coordinates on code page 180 and the March 2026 Land Use
# Handbook p.17.
PRIMARY = {
    "UN1": ("Urban Neighborhood 1", "no", "1-3 dwelling units only (single-, two-, three-family P; 4+ units not listed)."),
    "UN2": ("Urban Neighborhood 2", "by-right", ""),
    "UN3": ("Urban Neighborhood 3", "by-right", ""),
    "RM1": ("Residence Goods and Services", "by-right", ""),
    "RM2": ("Residence Office and Services", "by-right", ""),
    "RM3": ("Residence and Institutional", "by-right", ""),
    "CM1": ("Neighborhood Mixed Use", "by-right", ""),
    "CM2": ("Corridor Mixed Use", "by-right", ""),
    "CM3": ("Community Mixed Use", "by-right", "First floor must hold nonresidential uses (530.350): >=60% of street frontage x 20 ft deep, or 20% of footprint, or 5% of GFA (min 1,000 sq ft)."),
    "CM4": ("Destination Mixed Use", "by-right", "First floor must hold commercial uses (530.360), same size options as CM3."),
    "DT1": ("Downtown Center", "by-right", ""),
    "DT2": ("Downtown Destination", "by-right", "Commercial uses required at street level of all development (530 DT2 description)."),
    "PR1": ("Production Mixed Use", "conditional", "Multiple-family 4+ is a conditional use; residential only in mixed buildings with production space."),
    "PR2": ("Production and Processing", "no", "Residential uses not allowed."),
    "TR1": ("Transportation", "no", "Residential uses not allowed."),
}
UN_RM = {"UN1", "UN2", "UN3", "RM1", "RM2", "RM3"}
# 545.990(a): in UN3, residential mixed-use (RM), commercial mixed-use (CM) and downtown
# (DT) districts a building of 4+ units is permitted on any lot of record, whatever its
# area or width; elsewhere (UN2, PR, TR) the Table 540-16 minimum applies.
LOT_OF_RECORD_4PLUS = {"UN3", "RM1", "RM2", "RM3", "CM1", "CM2", "CM3", "CM4", "DT1", "DT2"}
# 545.990(a) and Table 545-1: single-, two- and three-family dwellings are permitted in
# the urban neighborhood and residential mixed-use districts on any lot of record.
THREE_HOMES = {"UN1", "UN2", "UN3", "RM1", "RM2", "RM3"}

# Built form overlay districts. Per district:
# height_ft, stories (Table 540-6; base, before premiums of Table 540-9),
# FAR for UN/RM and for all other primaries (Table 540-2, "all other buildings/uses"),
# lot coverage % UN/RM and other (Table 540-23),
# front yard in UN/RM (Table 540-18), interior side & rear yard in UN/RM at the
# district's maximum height (Table 540-20), min lot area for 4+ units (Table 540-16),
# max lot area (Table 540-17; not in the rules schema, kept in notes).
BUILT_FORM = {
    #        name            h_ft  st    far_unrm far_oth cov_unrm cov_oth front side  minlot  maxlot
    "BFI1":  ("Interior 1",   35,  2.5,  0.5,   1.4,   45,  100,  20,  5,  9000,  14000),
    "BFI2":  ("Interior 2",   35,  2.5,  0.8,   1.4,   45,  100,  20,  5,  7500,  14000),
    "BFI3":  ("Interior 3",   42,  3,    1.4,   1.6,   60,  100,  20,  7,  5000,  18000),
    "BFC3":  ("Corridor 3",   42,  3,    1.5,   1.9,   60,  100,  15,  7,  5000,  28000),
    "BFC4":  ("Corridor 4",   56,  4,    2.0,   2.4,   70,  100,  15,  9,  5000,  28000),
    "BFC6":  ("Corridor 6",   84,  6,    3.0,   3.4,   70,  100,  15, 13,  5000,  43560),
    "BFT10": ("Transit 10",  140, 10,    5.0,   5.4,   80,  100,  15, 20,  5000,  None),
    "BFT15": ("Transit 15",  210, 15,    6.0,   6.4,   80,  100,  15, 20,  5000,  None),
    "BFT20": ("Transit 20",  280, 20,    7.0,   7.4,   80,  100,  15, 20,  5000,  None),
    "BFT30A": ("Transit 30A", 420, 30,  10.0,  10.4,   80,  100,  15, 20,  5000,  None),
    "BFT30B": ("Transit 30B", 420, 30,  10.0,  10.4,   80,  100,  15, 20,  5000,  None),
    "BFC50": ("Core 50",     None, None, 16.0,  16.0,  100,  100, None, 20,  5000,  None),
    "BFPR":  ("Production",  140, 10,    3.0,   3.0,  100,  100, None, 20,  5000,  None),
    "BFPA":  ("Parks",        35,  2.5,  0.8,   2.0,   45,   45,  20,  5,  5000,  None),
}
SECTIONS = ("Primary: Table 545-1 (use), Ch. 530; Built form: Tables 540-2 (FAR), 540-6 (height), "
            "540-23 (coverage), 540-18/540-20 & 540.880 (yards), 540-16 (lot area); "
            "Ch. 555 (no parking minimums)")


def rule_row(code: str) -> dict:
    lu, bf = code.split("_", 1)
    lu_name, mf, lu_note = PRIMARY[lu]
    name, h, st, far_u, far_o, cov_u, cov_o, front, side, minlot, maxlot = BUILT_FORM[bf]
    unrm = lu in UN_RM
    notes = [f"{lu} {lu_name} (use) + {bf} {name} (envelope)."]
    if lu_note:
        notes.append(lu_note)
    if unrm:
        notes.append(f"Yards (UN/RM): front {front if front is not None else 'none listed in Table 540-18'} ft (10 ft on a goods & services corridor in Corridor 6/Transit); "
                     f"interior side and rear scale with building height per Table 540-20 "
                     f"(5 ft under 42 ft ... 20 ft at 120 ft+); value shown is for a building at the district "
                     f"maximum height (most restrictive). +2 ft side when building >75% of lot depth.")
    else:
        notes.append("Yards: none in CM/DT/PR/TR (540.880), except matching UN/RM yards along a shared "
                     "lot line or frontage and a 10 ft clearance from neighbouring residential windows.")
    if bf in ("BFI1", "BFI2", "BFPA"):
        notes.append("Height 2.5 stories / 35 ft: no 3-story prototype fits.")
    if bf == "BFC50":
        notes.append("Core 50: no height limit (Table 540-6); FAR 16 all primaries.")
    if bf in ("BFT30A", "BFT30B"):
        notes.append("Transit 30 split into 30A/30B after July 2023 (handbook March 2026); same FAR and height, "
                     "minimum height 6 stories (30A) / 10 stories (30B).")
    notes.append("FAR and height are base values; premiums (Tables 540-5, 540-9) can raise them "
                 "administratively. Minimum FAR/height apply in Corridor 6 and Transit/Core districts (Tables 540-4, 540-8).")
    if maxlot:
        notes.append(f"Max lot area {maxlot:,} sq ft for 4+ units (Table 540-17); larger lots need a cluster, "
                     f"common lot or PUD (540.740), not modelled.")
    if not unrm:
        notes.append("Mixed-use buildings may be exempt from lot dimension minimums (540.720(d)).")
    if lu in LOT_OF_RECORD_4PLUS:
        notes.append(f"No minimum lot area: 4+ units are permitted on any existing lot of record "
                     f"(545.990(a)); Table 540-16's {minlot:,} sq ft applies only to new lots.")
    if lu in THREE_HOMES and mf != "no":
        notes.append("Lots too small for an apartment building may still hold up to three homes "
                     "(545.990(a), Table 545-1).")
    return {
        "zone_code": code,
        "zone_name": f"{lu_name} / {name}",
        "multifamily_allowed": mf,
        "max_height_ft": h,
        "max_stories": st,
        "max_far": far_u if unrm else far_o,
        "max_lot_coverage_pct": cov_u if unrm else cov_o,
        "front_setback_ft": front if unrm else 0,
        "side_setback_ft": side if unrm else 0,
        "rear_setback_ft": side if unrm else 0,
        "min_lot_area_per_unit_sqft": None,
        "max_density_du_per_acre": None,
        "min_lot_size_sqft": minlot if mf != "no" and lu not in LOT_OF_RECORD_4PLUS else None,
        "parking_per_unit": 0,
        # Homes allowed by right where apartment buildings aren't (UN1: 4+ units not listed)
        # or don't fit the lot (UN2-RM3): single-, two- and three-family dwellings.
        "homes_per_lot_by_right": 3 if lu in THREE_HOMES else None,
        "source_section": SECTIONS,
        "source_url": f"{CODE_PDF} ; {BF_HANDBOOK} ; {LU_HANDBOOK}",
        "notes": "UNREVIEWED: " + " ".join(notes),
    }


def combined_layer() -> gpd.GeoDataFrame:
    """Union of the primary and built form layers, one zone_code per piece."""
    path = HERE / "data" / "zoning_combined.gpq"
    if path.exists():
        return gpd.read_parquet(path)
    lu = zoning_layer("primary")[["Land_Use_Code", "geometry"]].to_crs(26915)
    bf = zoning_layer("built_form")[["Abbrv", "geometry"]].to_crs(26915)
    lu["geometry"] = lu.geometry.make_valid()
    bf["geometry"] = bf.geometry.make_valid()
    both = gpd.overlay(lu, bf, how="intersection", keep_geom_type=True)
    both["zone_code"] = both["Land_Use_Code"].str.strip() + "_" + both["Abbrv"].str.strip()
    both = both[both.area > 1.0].reset_index(drop=True)
    both.to_parquet(path)
    return both


def write_rules(codes) -> pd.DataFrame:
    rows = [rule_row(c) for c in sorted(set(codes))
            if c.split("_", 1)[0] in PRIMARY and c.split("_", 1)[1] in BUILT_FORM]
    df = pd.DataFrame(rows)
    ZDIR.mkdir(exist_ok=True)
    df.to_csv(ZDIR / "rules.csv", index=False)
    return df


def write_zone_codes(parcel_codes: pd.Series, rules: pd.DataFrame) -> pd.DataFrame:
    counts = parcel_codes.value_counts(dropna=False)
    known = set(rules["zone_code"])
    rows = []
    for code, n in counts.items():
        code_s = "(none)" if pd.isna(code) else code
        if pd.isna(code):
            name, note = "", "parcel point outside both zoning layers (water, right-of-way slivers)"
        else:
            lu, bf = code.split("_", 1)
            name = f"{PRIMARY.get(lu, ('?',))[0]} / {BUILT_FORM.get(bf, ('?',))[0]}"
            note = PRIMARY.get(lu, ("", "", ""))[1]
            note = f"multifamily {note}" if note else "code not recognised"
        rows.append({"zone_code": code_s, "zone_name": name, "parcel_count": int(n),
                     "in_rules_table": code in known, "status_note": note})
    df = pd.DataFrame(rows)
    df.to_csv(ZDIR / "zone_codes.csv", index=False)
    return df


if __name__ == "__main__":
    layer = combined_layer()
    print(len(layer), "pieces;", layer["zone_code"].nunique(), "codes")
    print(write_rules(layer["zone_code"]).shape)
