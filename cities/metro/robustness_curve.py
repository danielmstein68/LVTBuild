"""Robustness of the conversion-curve slope: refit the metro panel under other reasonable
choices and see how much the slope moves.

Uses the saved panel (outputs/panel.parquet, written by fit_slope.py), so pricing is
unchanged; each variant changes which observations or which terms enter the fit:

- leave one year out (five fits);
- suburbs only (Minneapolis and St. Paul dropped) and the two core cities only;
- rents by block group or one flat city rent instead of ZIP-code rents (the panel's
  roc_bg / roc_flat, each with its own rent calibration);
- without the land-value term;
- parcels with a building only (no vacant lots).

    python robustness_curve.py      (from cities/metro; writes outputs/robustness_curve.json)
"""

import dataclasses
import json
import sys
import warnings
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from lvtbuild import metro  # noqa: E402
from lvtbuild.config import Sourced, load_config  # noqa: E402
from lvtbuild.run import assumptions_for  # noqa: E402

SAC = 2485.0
CORE = ("Minneapolis", "Saint Paul")


def variants(panel: pd.DataFrame):
    yield "base", panel
    for y in sorted(panel["year"].unique()):
        yield f"without {y}", panel[panel["year"] != y]
    yield "suburbs only", panel[~panel["city"].isin(CORE)]
    yield "Minneapolis and St. Paul only", panel[panel["city"].isin(CORE)]
    yield "block-group rents", panel.assign(roc=panel["roc_bg"])
    yield "one flat rent per city", panel.assign(roc=panel["roc_flat"])
    yield "no land-value term", panel.drop(columns=["land_value"])
    yield "lots with a building only", panel[panel["vacant"] == 0]


def main():
    template = dataclasses.replace(load_config("minneapolis"),
                                   fees_per_unit=Sourced(SAC, "Met Council SAC 2026"))
    a = assumptions_for(template)
    panel = pd.read_parquet(HERE / "outputs" / "panel.parquet")
    out = []
    for name, p in variants(panel):
        fit, facts = metro.fit_panel(p.reset_index(drop=True), a)
        row = {"variant": name, "slope": round(fit.slope, 3), "se": round(fit.se, 3),
               "built": facts["built"], "observations": facts["observations"],
               "cities": facts["cities"],
               **{k: round(v["coef"], 2) for k, v in fit.covariates.items()
                  if k in ("vacant", "log_size", "log_land_psf")}}
        out.append(row)
        print(json.dumps(row), flush=True)
    (HERE / "outputs" / "robustness_curve.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    main()
