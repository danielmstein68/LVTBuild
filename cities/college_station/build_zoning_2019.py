"""Start-year (2019) zoning for the backtest over time: zoning/as_of_2019/ and its map.

Map. No archived College Station zoning layer exists (the city ArcGIS server holds only the
current layer; no year-named or legacy services). The current layer records, per polygon, the
ordinance that zoned it (ORD_Number, Date_Signed). Polygons signed before 2020-01-01 are taken as
in force in 2019 (rezonings signed during 2019 count: people deciding that year knew them).
Polygons signed in 2020 or later were rezoned after the start year; their 2019 district is not
on the layer, so they get the code REZONED_SINCE_2019 and the time test leaves them out
(zones_unknown). Polygons with no date (C-U, M-2, MHP and others) are kept.

Rules. The UDO text in force in 2019 was not found: Municode (which keeps dated versions) blocks
automated access, the city hosts only the 2011-2012 article PDFs and the current text is the
post-2023 reorganization (Ord. 2023-4453). Rows therefore copy today's rules table and are marked
`inferred`. Support: R-6 in the 2012 Article 5 has the same density (30 du/acre), setbacks and no
height limit as today, and NG districts had no height or density limit then and now. MH (Middle
Housing) did not exist in 2019 (created 2023; all its polygons are signed 2023+ and so recoded).

    python build_zoning_2019.py   (from cities/college_station)
"""
from pathlib import Path

import pandas as pd

import prep_data as cs

HERE = Path(__file__).resolve().parent
YEAR = 2019
CUTOFF = pd.Timestamp("2020-01-01")
UNKNOWN = "REZONED_SINCE_2019"


def zoning_layer_2019():
    z = cs.zoning_layer()
    signed = pd.to_datetime(z["Date_Signed"], unit="ms")
    z["zone_code_today"] = z["zone_code"]
    z.loc[(signed >= CUTOFF).fillna(False).astype(bool), "zone_code"] = UNKNOWN
    return z


def main():
    out = HERE / "zoning" / f"as_of_{YEAR}"
    out.mkdir(parents=True, exist_ok=True)
    today = pd.read_csv(HERE / "zoning" / "rules.csv")
    r = today[today["zone_code"] != "MH"].copy()
    r["confidence"] = "inferred"
    r["notes"] = ("2019 rules: copied from today's table (the 2019 UDO text was not found; see "
                  "notes.md). " + r["notes"].fillna(""))
    r.to_csv(out / "rules.csv", index=False)

    z = zoning_layer_2019()
    z = z.to_crs(2277)
    z["acres"] = z.area / 43560
    zc = z.groupby("zone_code").agg(zone_name=("Description", "first"), polygons=("acres", "size"),
                                    acres=("acres", "sum")).reset_index()
    zc["in_rules_table"] = zc["zone_code"].isin(set(r["zone_code"]))
    zc["status_note"] = zc["zone_code"].map(r.set_index("zone_code")["multifamily_allowed"]) \
        .map(lambda v: f"multifamily {v}" if isinstance(v, str) else "")
    zc.loc[zc["zone_code"] == UNKNOWN, "status_note"] = "rezoned 2020 or later; 2019 district unknown (zones_unknown)"
    zc["acres"] = zc["acres"].round(1)
    zc.sort_values("acres", ascending=False).to_csv(out / "zone_codes.csv", index=False)
    rez = z[z["zone_code"] == UNKNOWN].groupby("zone_code_today")["acres"].sum().round(1)
    print(zc.sort_values("acres", ascending=False).to_string())
    print("rezoned since 2019 by today's district (acres):", rez.sort_values(ascending=False).to_dict())


if __name__ == "__main__":
    main()
