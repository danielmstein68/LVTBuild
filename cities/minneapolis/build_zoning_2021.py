"""Build cities/minneapolis/zoning/as_of_2021/ (rules.csv, zone_codes.csv): the zoning in
force at the 2021 time test's start, for `load_rules("minneapolis", as_of=2021)`.

In 2021 every lot carried two districts, as today, but different ones:
- a primary district from the pre-2023 code (R1-R6, OR1-OR3, C1-C4, B4*, I1-I3;
  Chapters 546-550) that set which USES are allowed (Tables 546-1 ... 550-1); and
- a built form overlay district (Chapter 552, Ord. 2020-070, adopted 2020-12-18,
  effective 2021-01-01) that set the whole ENVELOPE: FAR (Table 552-2), height
  (552-6), lot dimensions for 4+ units (552-15), yards (552-18/552-20, 552.820) and
  coverage (552-25). Ord. 2020-070 struck the multiple-family lot area per unit, FAR
  and height from the primary-district tables, so the primary district no longer
  sized apartments; it only decided whether they were allowed.
The zone code is the pair "<primary>_<built form>", e.g. "C2_BFC6".

Sources (cached under data/code/):
- municode_2021-04-03/*.json: Municode's Title 20 as published 2021-04-03
  (api.municode.com CodesContent, jobId 377440), via web.archive.org snapshots
  20210403. Use tables and Chapter 552 values below were read from these.
- municode_2021-09-09/CH541_541.320.json: Chapter 541 after Ord. 2021-023
  (adopted 2021-05-14), which removed all minimum parking requirements.
- built-form-policies-ordinance-2020.pdf: Ord. 2020-070 as adopted (LIMS, via
  web.archive.org 20230201); built-form-handbook-2021.pdf: city handbook, Feb 2021.

Map: primary district from the 2021 assessor roll's ZONING field (assessment as of
January 2021), else the city's primary zoning layer archived 2023-06-30; built form
from the city's layer BuiltForm01052021 (2021-01-05). See zoning/as_of_2021/notes.md.

Run:  python build_zoning_2021.py
"""

from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
ZDIR = HERE / "zoning" / "as_of_2021"
DATA = HERE / "data"

MUNICODE = ("https://web.archive.org/web/20210403005544/https://api.municode.com/CodesContent"
            "?jobId=377440&nodeId=MICOOR_TIT20ZOCO_{node}&productId=11490")
NODE = {"R": "CH546REDI", "OR": "CH547OFREDI", "C": "CH548CODI", "B4": "CH549DODI"}
CH552 = MUNICODE.format(node="CH552BUFOOVDI")
CH541 = ("https://web.archive.org/web/20210909040236/https://api.municode.com/CodesContent"
         "?jobId=380046&nodeId=MICOOR_TIT20ZOCO_CH541OREPALOMO_ARTIIISPOREPARE_541.320BIPARE"
         "&productId=11490")
ORD_2020_070 = ("https://lims.minneapolismn.gov/Download/FileV2/23063/"
                "Built-Form-Policies-Ordinance.pdf")

# Primary districts in force 2021: name, family, multiple-family dwelling of 5+ units
# (4+ in R districts) from the district's principal-use table as codified 2021-04-03:
# Table 546-1 "Multiple-family dwelling, four (4) units or more": P in R3-R6, blank in
# R1-R2B (which allow up to three units); Table 547-1 "five (5) units or more": P in
# OR1-OR3; Table 548-1: P in C1, C2, C3A, C3S, C4; Table 549-1: P in B4, B4S, B4C, B4N.
# Industrial (Table 550-1) allows no dwellings, but the IL Industrial Living overlay
# (Ch. 551) allowed housing on some I1/I2 land and neither its 2021 map nor its 2021
# use text was found: industrial zones are left out of this table (zones_unknown).
PRIMARY = {
    "R1": ("Single-family Multiple-family", "R", "no"),
    "R1A": ("Single-family Multiple-family", "R", "no"),
    "R2": ("Two-family Multiple-family", "R", "no"),
    "R2B": ("Two-family Multiple-family", "R", "no"),
    "R3": ("Multiple-family (medium density)", "R", "by-right"),
    "R4": ("Multiple-family (medium density)", "R", "by-right"),
    "R5": ("Multiple-family (high density)", "R", "by-right"),
    "R6": ("Multiple-family (high density)", "R", "by-right"),
    "OR1": ("Neighborhood Office Residence", "OR", "by-right"),
    "OR2": ("High Density Office Residence", "OR", "by-right"),
    "OR3": ("Institutional Office Residence", "OR", "by-right"),
    "C1": ("Neighborhood Commercial", "C", "by-right"),
    "C2": ("Neighborhood Corridor Commercial", "C", "by-right"),
    "C3A": ("Community Activity Center", "C", "by-right"),
    "C3S": ("Community Shopping Center", "C", "by-right"),
    "C4": ("General Commercial", "C", "by-right"),
    "B4-1": ("Downtown Business", "B4", "by-right"),
    "B4-2": ("Downtown Business", "B4", "by-right"),
    "B4S-1": ("Downtown Service", "B4", "by-right"),
    "B4S-2": ("Downtown Service", "B4", "by-right"),
    "B4C-1": ("Downtown Commercial", "B4", "by-right"),
    "B4C-2": ("Downtown Commercial", "B4", "by-right"),
    "B4N": ("Downtown Neighborhood", "B4", "by-right"),
}
INDUSTRIAL = ("I1", "I2", "I3")
USE_TABLE = {"R": "Table 546-1", "OR": "Table 547-1", "C": "Table 548-1", "B4": "Table 549-1"}

# Built form overlay districts, Chapter 552 as codified 2021-04-03.
# height_ft, stories (Table 552-6, base before premiums), FAR R/OR and other primaries
# (Table 552-2, "all other buildings/uses"), lot coverage R/OR and other (552-25),
# front yard in R/OR (552-18), interior side/rear yard in R/OR at the district's
# maximum height (552-20), min lot area 4+ units (552-15), max lot area 4+ (552-15).
BUILT_FORM = {
    #        name           h_ft  st    far_ror far_oth cov_ror cov_oth front side  minlot  maxlot
    "BFI1": ("Interior 1",   35,  2.5,  0.5,   1.4,    45,  100,   20,   5,  9000,  14000),
    "BFI2": ("Interior 2",   35,  2.5,  0.8,   1.4,    45,  100,   20,   5,  7500,  14000),
    "BFI3": ("Interior 3",   42,  3,    1.4,   1.6,    60,  100,   20,   7,  5000,  18000),
    "BFC3": ("Corridor 3",   42,  3,    1.5,   1.9,    60,  100,   15,   7,  5000,  28000),
    "BFC4": ("Corridor 4",   56,  4,    2.0,   2.4,    70,  100,   15,   9,  5000,  28000),
    "BFC6": ("Corridor 6",   84,  6,    3.0,   3.4,    70,  100,   15,  13,  5000,  43560),
    "BFT10": ("Transit 10", 140, 10,    5.0,   5.4,    80,  100,   15,  20,  5000,  None),
    "BFT15": ("Transit 15", 210, 15,    6.0,   6.4,    80,  100,   15,  20,  5000,  None),
    "BFT20": ("Transit 20", 280, 20,    7.0,   7.4,    80,  100,   15,  20,  5000,  None),
    "BFT30": ("Transit 30", 420, 30,   10.0,  10.4,    80,  100,   15,  20,  5000,  None),
    "BFC50": ("Core 50",    None, None, 16.0,  16.0,  100,  100, None,  20,  5000,  None),
    "BFPR": ("Production",  140, 10,    3.0,   3.0,   100,  100, None,  20,  5000,  None),
    "BFPA": ("Parks",        35,  2.5,  0.5,   0.5,    45,   45,   20,   5,  5000,  None),
}
SECTIONS = ("Use: {table} (Ch. {ch}); built form: Ch. 552 Tables 552-2 (FAR), 552-6 (height), "
            "552-15 (lot area, 4+ units), 552-18/552-20 & 552.820 (yards), 552-25 (coverage); "
            "Ch. 541 after Ord. 2021-023 (no parking minimums)")


def rule_row(code: str) -> dict:
    lu, bf = code.split("_", 1)
    lu_name, fam, mf = PRIMARY[lu]
    name, h, st, far_r, far_o, cov_r, cov_o, front, side, minlot, maxlot = BUILT_FORM[bf]
    ror = fam in ("R", "OR")
    notes = [f"{lu} {lu_name} (use, {USE_TABLE[fam]}) + {bf} {name} (envelope, Ch. 552)."]
    if mf == "no":
        notes.append("Up to three units only: 'Multiple-family dwelling, four (4) units or more' "
                     "is not listed for R1, R1A, R2, R2B in Table 546-1.")
    if ror:
        notes.append(f"Yards (R/OR): front {front if front is not None else 'none listed in Table 552-18'} ft; "
                     "interior side and rear scale with building height per Table 552-20 "
                     "(5 ft under 42 ft ... 20 ft at 120 ft+); value shown is at the district "
                     "maximum height (most restrictive).")
    else:
        notes.append("Yards: none in C, B4 and I districts (552.820) except matching R/OR yards "
                     "along a shared lot line or frontage and a 10 ft clearance from "
                     "neighbouring residential windows.")
    if bf in ("BFI1", "BFI2", "BFPA"):
        notes.append("Height 2.5 stories / 35 ft: no 3-story prototype fits.")
    if bf == "BFC50":
        notes.append("Core 50: no height limit (Table 552-6); FAR 16 all primaries.")
    if bf == "BFPA":
        notes.append("Parks: FAR 0.5 for all primaries in 2021 (Table 552-2); 0.8/2.0 after 2023.")
    notes.append("FAR and height are base values; premiums (Tables 552-5, 552-9, 552-12 to "
                 "552-14) can raise them. Minimum FAR/height apply in Corridor 6, Transit and "
                 "Core 50 (Tables 552-4, 552-8).")
    if maxlot:
        notes.append(f"Max lot area {maxlot:,} sq ft for 4+ units (Table 552-15); larger lots "
                     "need a PUD or cluster development (552.770), not modelled.")
    notes.append("Parking: minimums in Table 541-1 were in force at the start of 2021 and "
                 "removed by Ord. 2021-023 (adopted 2021-05-14); a start-year change, so 0 here.")
    return {
        "zone_code": code,
        "zone_name": f"{lu_name} / {name}",
        "multifamily_allowed": mf,
        "max_height_ft": h,
        "max_stories": st,
        "max_far": far_r if ror else far_o,
        "max_lot_coverage_pct": cov_r if ror else cov_o,
        "front_setback_ft": front if ror else 0,
        "side_setback_ft": side if ror else 0,
        "rear_setback_ft": side if ror else 0,
        "min_lot_area_per_unit_sqft": None,
        "max_density_du_per_acre": None,
        "min_lot_size_sqft": minlot if mf != "no" else None,
        "parking_per_unit": 0,
        "source_section": SECTIONS.format(table=USE_TABLE[fam], ch=NODE[fam][2:5]),
        "source_url": f"{MUNICODE.format(node=NODE[fam])} ; {CH552} ; {CH541} ; {ORD_2020_070}",
        "confidence": "confirmed",
        "notes": " ".join(notes),
    }


def layers():
    """Primary (archived 2023-06-30, fallback only) and built form (2021-01-05) layers."""
    prim = gpd.read_parquet(DATA / "zoning_primary_archive_20230630.gpq")[["ZONE_CODE", "geometry"]]
    bf = gpd.read_parquet(DATA / "zoning_built_form_20210105.gpq")[["Abbrv", "geometry"]]
    return prim, bf


def zone_codes(points: gpd.GeoDataFrame, roll_zoning: pd.Series) -> pd.DataFrame:
    """Zone code for each earlier-roll parcel point: primary from the 2021 roll's ZONING
    (archived 2023 map where blank), built form from the 2021-01-05 layer.
    Returns columns zone_code, primary_source."""
    prim, bf = layers()
    has = points.geometry.notna() & ~points.geometry.is_empty
    pts = points.loc[has, ["geometry"]]
    j_bf = gpd.sjoin(pts, bf.to_crs(pts.crs), how="left", predicate="within")
    j_bf = j_bf[~j_bf.index.duplicated()]["Abbrv"]
    j_pr = gpd.sjoin(pts, prim.to_crs(pts.crs), how="left", predicate="within")
    j_pr = j_pr[~j_pr.index.duplicated()]["ZONE_CODE"]
    roll = roll_zoning.astype("string").str.strip().replace("", pd.NA)
    primary = roll.fillna(j_pr.reindex(points.index).astype("string"))
    src = pd.Series("roll", index=points.index, dtype="string")
    src[roll.isna() & primary.notna()] = "map_2023"
    src[primary.isna()] = pd.NA
    code = primary + "_" + j_bf.reindex(points.index).astype("string")
    return pd.DataFrame({"zone_code": code, "primary_source": src})


def write_rules() -> pd.DataFrame:
    rows = [rule_row(f"{lu}_{bf}") for lu in PRIMARY for bf in BUILT_FORM]
    df = pd.DataFrame(rows)
    ZDIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(ZDIR / "rules.csv", index=False)
    return df


def roll_points() -> tuple[gpd.GeoDataFrame, pd.Series]:
    """2021 roll parcels located by today's county polygon for the same PID."""
    a = pd.read_parquet(DATA / "assessor_2021.parquet").drop_duplicates("PIN")
    a["pid"] = a["PIN"].str.strip().str.lstrip("pP")
    g = gpd.read_parquet(DATA / "hennepin_parcels.gpq")[["PID", "geometry"]]
    m = a.merge(g, left_on="pid", right_on="PID", how="left")
    pts = gpd.GeoDataFrame(m[["pid"]], geometry=m["geometry"], crs=g.crs)
    pts["geometry"] = pts.geometry.representative_point()
    return pts, m["ZONING"]


def write_zone_codes(codes: pd.Series, rules: pd.DataFrame) -> pd.DataFrame:
    known = set(rules["zone_code"])
    rows = []
    for code, n in codes.value_counts(dropna=False).items():
        if pd.isna(code):
            rows.append({"zone_code": "(none)", "zone_name": "", "parcel_count": int(n),
                         "in_rules_table": False,
                         "status_note": "no zoning or no location (no county polygon for the PID)"})
            continue
        lu, bf = code.split("_", 1)
        if lu in INDUSTRIAL:
            note = "industrial: start-year rules unknown (IL overlay), left out (zones_unknown)"
        elif lu in PRIMARY:
            note = f"multifamily {PRIMARY[lu][2]}"
        else:
            note = "code not recognised"
        name = f"{PRIMARY.get(lu, (lu,))[0]} / {BUILT_FORM.get(bf, (bf,))[0]}"
        rows.append({"zone_code": code, "zone_name": name, "parcel_count": int(n),
                     "in_rules_table": code in known, "status_note": note})
    df = pd.DataFrame(rows)
    df.to_csv(ZDIR / "zone_codes.csv", index=False)
    return df


if __name__ == "__main__":
    rules = write_rules()
    pts, zoning = roll_points()
    zc = zone_codes(pts, zoning)
    print(rules.shape, zc["primary_source"].value_counts(dropna=False).to_dict())
    zcodes = write_zone_codes(zc["zone_code"], rules)
    print(zcodes.head(30).to_string())
