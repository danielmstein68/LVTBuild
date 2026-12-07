"""Holdout test of the rent calibration: calibrate on one cohort of projects, test on another.

Each city's rent level is set so half of its recent market-rate projects, re-run as
vacant lots, pencil today. Judged on those same projects, half pencil by construction.
This script splits the projects by permit year, calibrates on one cohort and reports
the share of the other cohort that pencils at that factor (and the reverse). If the
calibration captures something stable about the city (rents, costs, cap rate), the
held-out share should land near half.

Runs the city notebook's setup cells (everything before `run_city`) for the parcels,
rules, config, costs and rents, then uses the shared `lvtbuild.run` helpers.

    python rent_holdout.py minneapolis st_paul      (from cities/)
"""

import json
import os
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

COHORTS = {"2016-2020": (2021, 5), "2021-2025": (2026, 5)}
"""Name -> (year passed to city_history, window): permits issued in [year - window, year)."""


def notebook_setup(city: str) -> dict:
    os.chdir(HERE / city)
    sys.path.insert(0, str(HERE / city))
    nb = json.loads((HERE / city / "model.ipynb").read_text(encoding="utf-8"))
    ns: dict = {}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        if "run_city(" in src:
            break
        exec(compile(src, "model.ipynb", "exec"), ns)
    return ns


def holdout(city: str) -> dict:
    from lvtbuild.history import city_history
    from lvtbuild.run import (assumptions_for, calibrate_city, factor_for_share, pencil_share,
                              rent_lines, tax_system)
    ns = notebook_setup(city)
    parcels, rules, config, costs = ns["parcels"], ns["rules"], ns["config"], ns["costs"]
    zip_rents = ns.get("zip_rents")
    bg_rents = ns.get("bg_rents")
    a = assumptions_for(config)
    taxes = tax_system(parcels, config)
    zr = zip_rents.for_city(parcels) if zip_rents is not None else None
    cal = calibrate_city(parcels, rules, config, costs, a, taxes, zip_rents=zr, bg_rents=bg_rents)
    lines = {name: rent_lines(city_history(parcels, year, window_years=w).projects, rules, config,
                              costs, a, taxes, cal, zr, bg_rents)
             for name, (year, w) in COHORTS.items()}
    out = {"city": city, "all_projects_factor": cal.rent_factor, "cohorts": {}}
    for name, ln in lines.items():
        f, at_bound = factor_for_share(ln, a)
        other = [k for k in lines if k != name][0]
        out["cohorts"][name] = {
            "projects": len(ln), "factor": f, "at_bound": at_bound,
            f"share_of_{other}_penciling_at_this_factor": pencil_share(lines[other], f, a.roc_threshold),
        }
    return out


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    results = [holdout(c) for c in (sys.argv[1:] or ["minneapolis", "st_paul"])]
    (HERE / "rent_holdout.json").write_text(json.dumps(results, indent=1, default=str))
    print(json.dumps(results, indent=1, default=str))
