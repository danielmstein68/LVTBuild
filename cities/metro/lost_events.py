"""Why do built parcels drop out of the metro panel, and could they come back?

For each roll year, screens every parcel in an apartment zone (not just candidates) and
compares built parcels with all parcels for the two largest drop-out reasons:
- exempt: are the built ones vacant public land (sold to developers), and how many
  exempt parcels of that kind never get built?
- not underbuilt: how much is the building worth against its land, built vs not?
Writes outputs/lost_events.json.

    python lost_events.py      (from cities/metro; needs the cached rolls and matches)
"""

import json
import sys
import warnings

import numpy as np
import pandas as pd

import fit_slope as F
from lvtbuild import metro
from lvtbuild.permits import fetch_permits
from lvtbuild.run import assumptions_for
from lvtbuild.screen import screen


def main():
    warnings.simplefilter("ignore")
    a = assumptions_for(F.load_config("minneapolis"))
    matches = metro.match_permits(fetch_permits(F.CACHE), metro.YEARS, 2, F.CACHE)
    matches["parcel_id"] = matches["county"] + ":" + matches["COUNTY_PIN"].astype("string").str.strip()
    plu = metro.fetch_plu(F.ROLLS)
    rows = []
    for y in metro.YEARS:
        p = metro.standardize_roll(metro.fetch_roll(y, F.ROLLS), y)
        code, rules = F.zone(p, plu, y)
        allowed = set(rules.loc[rules["multifamily_allowed"].astype(str).str.lower() == "by-right", "zone_code"])
        p["zone_code"] = code.astype("string")
        p = p[p["zone_code"].isin(allowed)]
        m = matches[(matches["roll_year"] == y) & (matches["permit_year"] == y)]
        built = set(m["parcel_id"].dropna())
        s = screen(p, rules, y, a)
        s["built"] = s["parcel_id"].isin(built)
        s["vacant"] = s["improvement_value"] <= 0
        s["ratio"] = s["improvement_value"] / s["land_value"].where(s["land_value"] > 0)
        s["year"] = y
        rows.append(s[s["exclude_reason"].isin(["exempt", "not_underbuilt"])]
                    [["year", "exclude_reason", "built", "vacant", "ratio", "property_category",
                      "existing_units", "lot_area_sqft"]])
        print(y, flush=True)
    d = pd.concat(rows, ignore_index=True)
    out = {}
    e = d[d["exclude_reason"] == "exempt"]
    out["exempt"] = {
        "parcel_years": int(len(e)), "built": int(e["built"].sum()),
        "vacant_parcel_years": int(e["vacant"].sum()), "vacant_built": int((e["vacant"] & e["built"]).sum()),
        "built_rate_vacant_per_1000": float(e.loc[e["vacant"], "built"].mean() * 1000),
        "built_rate_with_building_per_1000": float(e.loc[~e["vacant"], "built"].mean() * 1000),
        "built_classes": {str(k): int(v) for k, v in
                          e.loc[e["built"], "property_category"].value_counts().head(8).items()},
    }
    n = d[d["exclude_reason"] == "not_underbuilt"]
    bands = [0, 1, 1.5, 2, 3, 5, np.inf]
    g = n.assign(band=pd.cut(n["ratio"], bands)).groupby("band", observed=True)["built"].agg(["size", "sum"])
    out["not_underbuilt"] = {
        "parcel_years": int(len(n)), "built": int(n["built"].sum()),
        "units_known_share": float(n["existing_units"].notna().mean()),
        "by_building_to_land": {str(k): {"parcel_years": int(r["size"]), "built": int(r["sum"]),
                                         "per_1000": float(r["sum"] / r["size"] * 1000)}
                                for k, r in g.iterrows()},
        "built_classes": {str(k): int(v) for k, v in
                          n.loc[n["built"], "property_category"].value_counts().head(8).items()},
    }
    (F.OUT / "lost_events.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
