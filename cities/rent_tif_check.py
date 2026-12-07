"""How much of each city's rent factor comes from TIF projects?

The calibration counts projects in tax increment financing districts as market-rate
(they are, but TIF returns part of their property tax as public help the pro forma
can't see). This recalibrates the rent factor on non-TIF projects only. TIF flags:
St. Paul from the Ramsey County layer (TIFDistrict); Minneapolis from the Hennepin County
layer (TIF_PROJECT_NO, cached in data/hennepin_tc.parquet by the tax split check).

    python rent_tif_check.py        (from cities/)
"""

import json
import sys
import warnings
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rent_holdout import notebook_setup  # noqa: E402


def tif_ids(city: str, ns: dict) -> set:
    if city == "st_paul":
        raw = ns["raw"]
        t = raw["TIFDistrict"].astype("string").str.strip()
        return set(raw.loc[t.notna() & (t != "") & (t != "None"), "ParcelID"].astype(str))
    h = pd.read_parquet(HERE / "minneapolis" / "data" / "hennepin_tc.parquet")
    t = h["TIF_PROJECT_NO"].astype("string").str.strip()
    pids = set(h.loc[t.notna() & (t != ""), "PID"].astype(str))
    return pids | {"p" + p for p in pids}


def check(city: str) -> dict:
    from lvtbuild.history import city_history
    from lvtbuild.run import (assumptions_for, calibrate_city, factor_for_share, rent_lines,
                              tax_system)
    ns = notebook_setup(city)
    parcels, rules, config, costs = ns["parcels"], ns["rules"], ns["config"], ns["costs"]
    a = assumptions_for(config)
    taxes = tax_system(parcels, config)
    zr = ns["zip_rents"].for_city(parcels) if ns.get("zip_rents") is not None else None
    cal = calibrate_city(parcels, rules, config, costs, a, taxes, zip_rents=zr,
                         bg_rents=ns.get("bg_rents"))
    tif = tif_ids(city, ns)
    proj = city_history(parcels, config.year).projects
    in_tif = proj["parcel_id"].astype(str).isin(tif)
    out = {"city": city, "projects": int(len(proj)), "in_tif": int(in_tif.sum()),
           "tif_units": float(pd.to_numeric(proj.loc[in_tif, "existing_units"]).sum()),
           "factor_all": cal.rent_factor}
    for name, sel in (("factor_without_tif", ~in_tif), ("factor_tif_only", in_tif)):
        ln = rent_lines(proj[sel], rules, config, costs, a, taxes, cal, zr, ns.get("bg_rents"))
        out[name] = factor_for_share(ln, a)[0] if len(ln) >= a.rent_calibration_min_projects else None
        out[name.replace("factor", "projects")] = len(ln)
    return out


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    res = [check(c) for c in (sys.argv[1:] or ["minneapolis", "st_paul"])]
    (HERE / "rent_tif_check.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))
