"""Backtest over time for Spokane: the model as of the 2021 roll vs what was built 2021-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then builds the 2021 roll from the county's ValueComparison layer and calls the
shared `lvtbuild.timetest.time_backtest`.

Earlier values: Spokane County Assessor ValueComparison layer,
https://services1.arcgis.com/ozNll27nt9ZtPWOn/ArcGIS/rest/services/ValueComparison/FeatureServer/0
Every record has tax_year 2021 / asmt_year 2022, the same convention under which today's
Parcels layer shows 2026 / 2027 and the notebook treats as year 2026, so START = 2021.
Same schema as today's Parcels layer: values only (no year built or units), so the earlier
roll is `roll_from_earlier_values` on today's standardized parcels, re-zoned with the 2021
map and judged by the 2021 rules (`zoning/as_of_2021/`).

Value basis as in today's notebook (spokane_data.prepare_parcels): market value
(Washington assesses at 100%), land = min(land_value, assessed_amt), building =
assessed_amt - land, clipped at 0. City filter as in the notebook: parcels in the city's
bounding box whose representative point falls inside the city limits, one row per PID_NUM.

    python time_test.py      (from cities/spokane)
"""

import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CITY = "spokane"
START = 2021
RULES_UNTIL = 2022  # BOCA interim ordinance C36232, effective 2022-08-27
ZONING_2021 = "zoning_2021_reconstructed.parquet"  # see zoning/as_of_2021/notes.md
VALUES_URL = "https://services1.arcgis.com/ozNll27nt9ZtPWOn/ArcGIS/rest/services/ValueComparison/FeatureServer/0"


def notebook_setup() -> dict:
    """Execute the notebook's code cells up to (not including) the model run."""
    nb = json.loads((HERE / "model.ipynb").read_text(encoding="utf-8"))
    ns: dict = {}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if "run_city(" in src:
            break
        exec(compile(src, "model.ipynb", "exec"), ns)
    return ns


def values_2021(sd) -> tuple[pd.DataFrame, dict]:
    """The 2021 values for parcels inside the city, as parcel_id, land_value, improvement_value."""
    path = sd.DATA / "values_2021_bbox_raw.parquet"
    if path.exists():
        raw = gpd.read_parquet(path)
    else:
        b = sd.city_boundary().total_bounds
        env = {"xmin": b[0], "ymin": b[1], "xmax": b[2], "ymax": b[3], "spatialReference": {"wkid": 4326}}
        raw = sd._layer(VALUES_URL, geometry=env)
        raw.to_parquet(path)
    info = {"bbox_records": len(raw),
            "tax_year": raw["tax_year"].value_counts().to_dict(),
            "asmt_year": raw["asmt_year"].value_counts().to_dict()}
    city = sd.city_boundary().to_crs(raw.crs)
    has = raw.geometry.notna() & ~raw.geometry.is_empty
    inside = pd.Series(False, index=raw.index)
    inside[has] = raw.loc[has].geometry.representative_point().within(city.geometry.union_all())
    raw = raw[inside].sort_values("OBJECTID").drop_duplicates("PID_NUM")
    info["in_city"] = len(raw)
    info["tax_code_area_0010"] = int((raw["tax_code_area"].astype(str).str.strip() == "0010").sum())
    land = pd.to_numeric(raw["land_value"], errors="coerce").fillna(0)
    total = pd.to_numeric(raw["assessed_amt"], errors="coerce").fillna(0)
    land = np.minimum(land, total)
    vals = pd.DataFrame({"parcel_id": raw["PID_NUM"].astype(str).str.strip().astype("string"),
                         "land_value": land.to_numpy(),
                         "improvement_value": (total - land).clip(lower=0).to_numpy()})
    return vals, info


def main():
    sys.path.insert(0, str(HERE))
    import os
    os.chdir(HERE)
    ns = notebook_setup()
    from lvtbuild.timetest import roll_from_earlier_values, time_backtest, write_time_test
    from lvtbuild.zoning import join_zoning, load_rules, match_report
    sd = ns["sd"]
    parcels, config = ns["parcels"], ns["config"]
    end = config.year - 1

    vals, info = values_2021(sd)
    print("2021 values:", json.dumps(info, default=str))
    now_ids = parcels["parcel_id"].astype("string")
    print("today's parcels:", len(parcels), "| 2021 in-city parcels:", len(vals))
    print("land value totals ($bn): 2021", round(vals["land_value"].sum() / 1e9, 2),
          "| today", round(parcels["land_value"].sum() / 1e9, 2))
    print("building value totals ($bn): 2021", round(vals["improvement_value"].sum() / 1e9, 2),
          "| today", round(parcels["improvement_value"].sum() / 1e9, 2))
    print("today's IDs present in 2021:", round(now_ids.isin(vals["parcel_id"]).mean(), 4))

    then, rep = roll_from_earlier_values(parcels, vals, START)
    print("roll_from_earlier_values:", json.dumps(rep))

    # Start-year zoning: the 2021 map (zoning/as_of_2021/notes.md) and the code then in force.
    zmap = gpd.read_parquet(HERE / "data" / ZONING_2021)
    then = join_zoning(then.assign(zone_code=pd.NA), zmap, "zone_2021")
    rules_2021 = load_rules(CITY, as_of=START)
    rep_zone = match_report(then["zone_code"], rules_2021)
    print("2021 zoning match:", rep_zone)

    tt = time_backtest(then, parcels, rules_2021, config, ns["costs"],
                       start_year=START, end_year=end, zip_rents=ns["zip_rents"],
                       # Building Opportunity and Choices for All, interim Ord. C36232, effective
                       # 2022-08-27: fourplexes in RSF/RTF/RMF/RHD; center and corridor zones lost
                       # their FAR limit and gained height (55/70/150 ft) and parking relief.
                       zoning_as_of=START, rules_until=RULES_UNTIL,
                       # Hamilton Form Based Code context areas: 2021 standards not extracted.
                       zones_unknown=["CA1", "CA2", "CA3", "CA4"])
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=config.name)
    (HERE / "outputs" / "time_test" / "earlier_roll.json").write_text(
        json.dumps({"source": VALUES_URL, "start_year": START, "end_year": end, "values": info,
                    "roll_from_earlier_values": rep,
                    "zoning": {"map": "data/" + ZONING_2021, "rules": "zoning/as_of_2021/rules.csv",
                               "rules_until": RULES_UNTIL, "match": rep_zone}},
                   indent=1, default=str), encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
