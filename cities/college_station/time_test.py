"""Backtest over time for College Station: the model as of the 2019 roll vs what was built 2019-2025.

Earlier roll: BCAD's November 2019 parcel shapefile (geometry, state code, year built, living area:
the same building fields as today's roll) joined to the 2019 certified values from BCAD's 2019
appraisal export, prepared exactly like today's roll (`prep_data.build_2019`). Zoning: the 2019
setup in zoning/as_of_2019/ (`build_zoning_2019.py`): today's map with polygons rezoned in 2020 or
later left out (zones_unknown), and today's rules, marked inferred (2019 text not found).

    python time_test.py      (from cities/college_station)
"""
import json
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
START = 2019
ZONES_UNKNOWN = ["REZONED_SINCE_2019"]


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


def main():
    sys.path.insert(0, str(HERE))
    os.chdir(HERE)
    ns = notebook_setup()
    import geopandas as gpd
    import build_zoning_2019 as bz
    import prep_data as cs
    from lvtbuild.parcels import standardize
    from lvtbuild.timetest import time_backtest, write_time_test
    from lvtbuild.zoning import join_zoning, load_rules, match_report
    from lvt.census_utils import match_to_census_blockgroups

    raw = cs.build_2019()
    print("2019 roll:", len(raw), "parcels in today's city limits; with a 2019 value:",
          int(raw["Land_Val"].notna().sum()))
    then = standardize(raw, ns["FIELDS"])
    then["zone_code"] = pd.NA
    then = join_zoning(then, bz.zoning_layer_2019(), zone_field="zone_code")
    rules_then = load_rules("college_station", as_of=START)
    print("2019 zone match:", round(match_report(then["zone_code"], rules_then)["matched_share"], 4),
          "| rezoned since 2019:", int(then["zone_code"].eq(bz.UNKNOWN).sum()))
    bg = ns["bg"]
    pts = gpd.GeoDataFrame(geometry=then.geometry.representative_point(), crs=then.crs)
    j = match_to_census_blockgroups(pts, bg.to_crs(then.crs))
    j = j[~j.index.duplicated()]
    then["block_group"] = j["std_geoid"].reindex(then.index).astype("string")

    end = ns["config"].year - 1
    tt = time_backtest(then, ns["parcels"], rules_then, ns["config"], ns["costs"],
                       start_year=START, end_year=end, zip_rents=ns["zip_rents"],
                       zoning_as_of=START, zones_unknown=ZONES_UNKNOWN)
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=ns["config"].name)
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
