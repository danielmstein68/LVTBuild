"""Backtest over time for Fort Collins: the model as of the 2019 values vs what was built 2019-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then builds the 2019 roll and calls the shared `lvtbuild.timetest.time_backtest`.

Source (values only): two Larimer County Assessor layers published for the 2019 value notices
(tax year 2019, run April 2019), filtered to LOCCITY = 'FORT COLLINS':
  Value_Change_Parcels_to_AGO_2019_Final (single-family, townhouse, duplex, triplex)
  Parcels_to_AGO_2019_ParOwner_41219_..._ValChange2019_final (everything else)
VALLAND / VALIMPALL are actual (market) values, the same basis as today's mapping
(value-detail ACTUALVALUE). Accounts are keyed by schedule number (SCHEDNUM), zero-padded to
7 digits like today's `parcel_id`. No 2019 building data is used: `roll_from_earlier_values`
takes everything else from today's standardized, zoned parcels.

    python time_test.py      (from cities/fort_collins)
"""

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
START = 2019
BASE = "https://services.arcgis.com/4Y5FNypV9g2Wgf92/arcgis/rest/services/"
LAYERS = {
    "sfr": "Value_Change_Parcels_to_AGO_2019_Final",
    "other": "Parcels_to_AGO_2019_ParOwner_41219_LCRoam_not_sngfamtownhm_duplex_triplex_ValChange2019_final",
}
FIELDS_2019 = ["OBJECTID_12", "SCHEDNUM", "PARCELNO", "ACCOUNTNO", "ACCTTYPE", "APPRAISALT",
               "PROPTYPE", "YRBLT", "VALLAND", "VALIMPALL", "VALTOTAL", "ACTUAL2019"]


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


def _page(layer: str) -> pd.DataFrame:
    url = BASE + layer + "/FeatureServer/0/query"
    rows, offset = [], 0
    while True:
        q = urllib.parse.urlencode({
            "where": "LOCCITY='FORT COLLINS'", "outFields": ",".join(FIELDS_2019),
            "returnGeometry": "false", "orderByFields": "OBJECTID_12",
            "resultOffset": offset, "resultRecordCount": 2000, "f": "json"})
        with urllib.request.urlopen(url + "?" + q, timeout=120) as r:
            d = json.load(r)
        if "error" in d:
            raise RuntimeError(d["error"])
        feats = [f["attributes"] for f in d.get("features", [])]
        rows += feats
        if not feats or not d.get("exceededTransferLimit"):
            break
        offset += len(feats)
    return pd.DataFrame(rows)


def values_2019() -> pd.DataFrame:
    path = HERE / "data" / "values_2019.parquet"
    if path.exists():
        a = pd.read_parquet(path)
    else:
        a = pd.concat([_page(l).assign(layer=k) for k, l in LAYERS.items()], ignore_index=True)
        a.to_parquet(path)
    print("2019 records:", len(a), a["layer"].value_counts().to_dict())
    a = a[a["APPRAISALT"].fillna("Real").eq("Real")].copy()
    sched = pd.to_numeric(a["SCHEDNUM"], errors="coerce")
    a = a[sched.notna()].copy()
    a["parcel_id"] = sched[sched.notna()].astype(int).astype(str).str.zfill(7)
    dup = a["parcel_id"].duplicated(keep=False)
    print("duplicate schedule numbers:", int(dup.sum()),
          "| same values among them:",
          bool(a[dup].groupby("parcel_id")[["VALLAND", "VALIMPALL"]].nunique().le(1).all().all()))
    # Values are account-level, so repeated rows (one per improvement) repeat them: keep one.
    a = a.drop_duplicates("parcel_id")
    out = pd.DataFrame({
        "parcel_id": a["parcel_id"],
        "land_value": pd.to_numeric(a["VALLAND"], errors="coerce"),
        "improvement_value": pd.to_numeric(a["VALIMPALL"], errors="coerce"),
    })
    print("2019 accounts:", len(out), "| land $%.2fB, improvements $%.2fB"
          % (out["land_value"].sum() / 1e9, out["improvement_value"].sum() / 1e9))
    print("ACCTTYPE:", a["ACCTTYPE"].value_counts().to_dict())
    return out


def main():
    sys.path.insert(0, str(HERE))
    import os
    os.chdir(HERE)
    ns = notebook_setup()
    from lvtbuild.timetest import roll_from_earlier_values, time_backtest, write_time_test

    parcels = ns["parcels"]
    print("today:", len(parcels), "parcels | land $%.2fB, improvements $%.2fB"
          % (parcels["land_value"].sum() / 1e9, parcels["improvement_value"].sum() / 1e9))
    vals = values_2019()
    then, report = roll_from_earlier_values(parcels, vals, START)
    print("roll_from_earlier_values:", report)
    print("earlier roll:", len(then), "parcels | land $%.2fB, improvements $%.2fB"
          % (then["land_value"].sum() / 1e9, then["improvement_value"].sum() / 1e9))
    print("share of today's parcels with a 2019 value:", round(len(then) / len(parcels), 4))

    end = ns["config"].year - 1
    tt = time_backtest(then, parcels, ns["rules"], ns["config"], ns["costs"],
                       start_year=START, end_year=end, zip_rents=ns["zip_rents"])
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=ns["config"].name)
    (HERE / "outputs" / "time_test" / "earlier_roll_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
