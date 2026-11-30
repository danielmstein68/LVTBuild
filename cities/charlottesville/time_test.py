"""Backtest over time for Charlottesville: the model as of the 2021 roll vs what was built 2021-2025.

Runs the notebook's setup cells to get today's parcels (`parcels`), rules, config, costs and
rents, then builds the earlier roll from the city's 2021 assessments and calls the shared
`lvtbuild.timetest.time_backtest`.

Source (values only): OpenData_2 layer 2, "Real Estate (All Assessments)", the same table the
notebook reads for 2026, filtered to TaxYear='2021'. Fields ParcelNumber, LandValue,
ImprovementValue. Parcel IDs are normalized as in the notebook (strip, upper). Virginia assesses
at 100% of fair market value and the notebook applies no ratio conversion, so neither does this.
Everything else (lot, zone, use, units, year built) is today's, via `roll_from_earlier_values`.

    python time_test.py      (from cities/charlottesville)
"""

import json
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
START = 2021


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


def values_2021() -> pd.DataFrame:
    import cville_data
    a = cville_data.cached(f"assess_{START}.parquet",
                           lambda: cville_data.fetch_table(cville_data.OD2, 2, f"TaxYear='{START}'"))
    out = pd.DataFrame({
        "parcel_id": a["ParcelNumber"].astype("string").str.strip().str.upper(),
        "land_value": pd.to_numeric(a["LandValue"], errors="coerce"),
        "improvement_value": pd.to_numeric(a["ImprovementValue"], errors="coerce"),
    })
    return out.dropna(subset=["parcel_id"])


def main():
    sys.path.insert(0, str(HERE))
    os.chdir(HERE)
    ns = notebook_setup()
    from lvtbuild.timetest import roll_from_earlier_values, time_backtest, write_time_test

    parcels, config = ns["parcels"], ns["config"]
    vals = values_2021()
    print(f"{START} assessments: {len(vals)} records, {vals['parcel_id'].nunique()} parcel IDs")
    then, report = roll_from_earlier_values(parcels, vals, START)
    print("roll_from_earlier_values:", report)
    for name, df in ((str(START), then), (str(config.year), parcels)):
        print(f"  {name}: {len(df)} parcels, land ${df['land_value'].sum() / 1e9:.2f}B, "
              f"improvements ${df['improvement_value'].sum() / 1e9:.2f}B")

    end = config.year - 1
    tt = time_backtest(then, parcels, ns["rules"], config, ns["costs"], start_year=START,
                       end_year=end, zip_rents=ns["zip_rents"], bg_rents=ns["bg_rents"])
    out = write_time_test(tt, HERE / "outputs" / "time_test", title=config.name)
    (HERE / "outputs" / "time_test" / "earlier_roll_report.json").write_text(
        json.dumps({"source": "OpenData_2 layer 2, TaxYear='2021'", **report}, indent=2))
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
