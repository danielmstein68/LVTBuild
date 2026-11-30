"""Backtest over time for Cincinnati: the model as of the tax year 2020 values vs what was built 2021-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then builds the earlier roll and calls the shared `lvtbuild.timetest.time_backtest`.

Source (values only): Hamilton County Auditor yearly export TaxYear2020Pay2021Export.xlsx
(https://hcauditor.org/download/revalue/, listed on hcauditor.org/revalue.asp): tax year 2020
values (as of January 2020, payable 2021), so START = 2021. Filtered to Tax District Desc =
'CINTI CORP-CINTI CSD', the same district as today's roll. `Market Land Value` / `Market Impr
Value` are market (100%) values, the same basis as today's mapping (MKTLND / MKTIMP); the
notebook applies no ratio conversion. `Parcel Number` is the 13-digit id in the same format as
today's AUDPTYID. No 2020 building data is used: `roll_from_earlier_values` takes everything
else (year built, units, class, zoning, block group) from today's standardized, zoned parcels.

    python time_test.py      (from cities/cincinnati)
"""

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
START = 2021
URL = "https://hcauditor.org/download/revalue/TaxYear2020Pay2021Export.xlsx"
XLSX = HERE / "data" / "revalue" / "TaxYear2020Pay2021Export.xlsx"
CACHE = HERE / "data" / "revalue" / "values_ty2020.parquet"
CITY_TAX_DISTRICT = "CINTI CORP-CINTI CSD"
COLS = ["Parcel Number", "Property Class Code", "Deeded Acreage", "Tax District Desc",
        "Market Land Value", "Market Impr Value", "Total Market Value", "Active Flag"]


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


def _read_xlsx() -> pd.DataFrame:
    """Needed columns only, via openpyxl read-only (the full sheet is slow in pandas)."""
    import openpyxl
    if not XLSX.exists():
        import requests
        XLSX.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(URL, stream=True, timeout=600, headers={"User-Agent": "Mozilla/5.0"}) as r:
            r.raise_for_status()
            with open(XLSX, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    rows = wb[wb.sheetnames[0]].iter_rows(values_only=True)
    header = list(next(rows))
    idx = [header.index(c) for c in COLS]
    data = [[r[i] for i in idx] for r in rows]
    wb.close()
    a = pd.DataFrame(data, columns=COLS)
    a["Parcel Number"] = a["Parcel Number"].astype(str)
    a["Tax District Desc"] = a["Tax District Desc"].astype(str)
    a["Active Flag"] = a["Active Flag"].astype(str)
    for c in ["Property Class Code", "Deeded Acreage", "Market Land Value", "Market Impr Value",
              "Total Market Value"]:
        a[c] = pd.to_numeric(a[c], errors="coerce")
    return a


def values_then() -> pd.DataFrame:
    if CACHE.exists():
        a = pd.read_parquet(CACHE)
    else:
        a = _read_xlsx()
        a.to_parquet(CACHE)
    print("county export rows:", len(a))
    a = a[a["Tax District Desc"].str.strip().eq(CITY_TAX_DISTRICT)].copy()
    print("in the city tax district:", len(a), "| Active Flag:", a["Active Flag"].value_counts().to_dict())
    a["parcel_id"] = a["Parcel Number"].str.replace(r"\D", "", regex=True).str.zfill(13)
    print("id lengths:", a["parcel_id"].str.len().value_counts().to_dict(),
          "| duplicate ids:", int(a["parcel_id"].duplicated().sum()))
    a = a.drop_duplicates("parcel_id")
    out = pd.DataFrame({
        "parcel_id": a["parcel_id"],
        "land_value": a["Market Land Value"],
        "improvement_value": a["Market Impr Value"],
    })
    print("TY2020 parcels:", len(out), "| land $%.2fB, improvements $%.2fB"
          % (out["land_value"].sum() / 1e9, out["improvement_value"].sum() / 1e9))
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
    vals = values_then()
    then, report = roll_from_earlier_values(parcels, vals, START)
    print("roll_from_earlier_values:", report)
    print("earlier roll:", len(then), "parcels | land $%.2fB, improvements $%.2fB"
          % (then["land_value"].sum() / 1e9, then["improvement_value"].sum() / 1e9))
    print("share of today's parcels with a TY2020 value:", round(len(then) / len(parcels), 4))
    print("share of TY2020 parcels matched to today:",
          round(report["matched_today"] / report["earlier_parcels"], 4))

    end = ns["config"].year - 1
    tt = time_backtest(then, parcels, ns["rules"], ns["config"], ns["costs"],
                       start_year=START, end_year=end, zip_rents=ns["zip_rents"],
                       bg_rents=ns["bg_rents"])
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=ns["config"].name)
    (HERE / "outputs" / "time_test" / "earlier_roll_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
