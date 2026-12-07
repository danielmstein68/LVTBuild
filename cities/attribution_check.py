"""Does it matter which input the rent factor is standing in for?

Each city's rent level is calibrated so half its recent projects pencil; the factor
(1.2 in Minneapolis, 1.33 in St. Paul) absorbs whatever is off in rents, hard costs or
the cap rate together. This reruns each city with hard costs lowered (the cost index
scaled down) and the rent factor recalibrated, and compares the headline: if the result
barely moves, the attribution doesn't matter for the reform's effect.

    python attribution_check.py      (from cities/)
"""

import dataclasses
import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rent_holdout import notebook_setup  # noqa: E402

COST_SCALES = (1.0, 0.85, 0.75)


def check(city: str) -> list:
    from lvtbuild.config import Sourced
    from lvtbuild.report import todays_market
    from lvtbuild.run import run_city
    ns = notebook_setup(city)
    parcels, rules, config, costs = ns["parcels"], ns["rules"], ns["config"], ns["costs"]
    out = []
    for k in COST_SCALES:
        cfg = config
        for name in ("cost_index", "cost_index_elevator"):
            s = getattr(config, name)
            if s is not None:
                cfg = dataclasses.replace(cfg, **{name: Sourced(s.value * k, f"{s.source} x {k}")})
        r = run_city(parcels, rules, cfg, costs, bg_rents=ns.get("bg_rents"),
                     zip_rents=ns.get("zip_rents"))
        u = r.units_per_year
        t = todays_market(r)
        out.append({"city": city, "hard_cost_scale": k, "rent_factor": r.calibration.rent_factor,
                     "feasible_today": r.baseline_stock["base"], "newly_feasible": r.stock["base"],
                     "units_per_year": u["base"].annual,
                     "range": [min(x.annual for x in u.values()), max(x.annual for x in u.values())],
                     "todays_market": t["annual"] if t else None})
        print(json.dumps(out[-1], default=str), flush=True)
    return out


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    res = [row for c in (sys.argv[1:] or ["minneapolis", "st_paul"]) for row in check(c)]
    (HERE / "attribution_check.json").write_text(json.dumps(res, indent=1, default=str))
