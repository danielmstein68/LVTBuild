"""Robustness of each city's headline: rerun the city under other reasonable choices and
compare units per year (normal market and today's market).

Each variant changes one choice and recalibrates the rest as the model always does (rent
factor, assessed-to-cost, curve level):

- hard costs: the national defaults with HUD's local index (the costs before the
  Twin Cities file);
- capitalization share theta 0 and 1 (default 0.5);
- cap rate -0.25 and +0.25 points (the threshold moves with it);
- underbuilt cutoff 1.0x land value (default 1.5x);
- the curve's slope at the low and high ends of the leave-one-year-out refits and at
  the block-group-rent refit (metro/outputs/robustness_curve.json), via the
  responsiveness slider (site terms held at the base fit).

    python robustness.py      (from cities/; writes robustness.json)
"""

import dataclasses
import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rent_holdout import notebook_setup  # noqa: E402

HUD_INDEX = {"minneapolis": (1.177, 1.171), "st_paul": (1.160, 1.161)}
"""Walk-up and elevator indexes the cities used with the national costs
(HUD 2024 TDC limits, data/defaults/hud_cost_index.csv)."""


def slope_variants() -> dict:
    rows = json.loads((HERE / "metro" / "outputs" / "robustness_curve.json").read_text())
    years = [r for r in rows if r["variant"].startswith("without ")]
    lo = min(years, key=lambda r: r["slope"])
    hi = max(years, key=lambda r: r["slope"])
    bg = next(r for r in rows if r["variant"] == "block-group rents")
    return {f"slope {lo['slope']} ({lo['variant']})": lo["slope"],
            f"slope {hi['slope']} ({hi['variant']})": hi["slope"],
            f"slope {bg['slope']} (block-group rents)": bg["slope"]}


def check(city: str) -> list:
    from lvtbuild.assumptions import DEFAULT
    from lvtbuild.config import Sourced
    from lvtbuild.inputs import load_base_costs
    from lvtbuild.report import todays_market
    from lvtbuild.run import run_city
    ns = notebook_setup(city)
    parcels, rules, config, costs = ns["parcels"], ns["rules"], ns["config"], ns["costs"]
    walk, elev = HUD_INDEX[city]
    cr = config.cap_rate.value
    runs = {
        "base": (config, costs, DEFAULT),
        "national costs x HUD index": (
            dataclasses.replace(config, cost_file=None,
                                cost_index=Sourced(walk, "HUD 2024"),
                                cost_index_elevator=Sourced(elev, "HUD 2024")),
            load_base_costs(), DEFAULT),
        "theta 0": (dataclasses.replace(config, sliders={**config.sliders, "theta": 0.0}), costs, DEFAULT),
        "theta 1": (dataclasses.replace(config, sliders={**config.sliders, "theta": 1.0}), costs, DEFAULT),
        "cap rate -0.25 pt": (dataclasses.replace(config, cap_rate=Sourced(cr - 0.0025, "test")), costs, DEFAULT),
        "cap rate +0.25 pt": (dataclasses.replace(config, cap_rate=Sourced(cr + 0.0025, "test")), costs, DEFAULT),
        "underbuilt cutoff 1.0x": (config, costs, dataclasses.replace(DEFAULT, max_improvement_to_land=1.0)),
    }
    for name, s in slope_variants().items():
        r = max(s, 0.0) / DEFAULT.conversion_slope
        runs[name] = (dataclasses.replace(config, sliders={**config.sliders, "responsiveness": r}),
                      costs, DEFAULT)
    out = []
    for name, (cfg, c, base) in runs.items():
        r = run_city(parcels, rules, cfg, c, base=base, bg_rents=ns.get("bg_rents"),
                     zip_rents=ns.get("zip_rents"))
        u = r.units_per_year
        t = todays_market(r)
        out.append({"city": city, "variant": name, "units_per_year": round(u["base"].annual, 1),
                    "range": [round(min(x.annual for x in u.values()), 1),
                              round(max(x.annual for x in u.values()), 1)],
                    "todays_market": round(t["annual"], 1) if t else None,
                    "rent_factor": r.calibration.rent_factor,
                    "newly_feasible": r.stock["base"]})
        print(json.dumps(out[-1], default=str), flush=True)
    return out


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    cities = sys.argv[1:] or ["minneapolis", "st_paul"]
    path = HERE / "robustness.json"
    kept = [r for r in (json.loads(path.read_text()) if path.exists() else [])
            if r["city"] not in cities]
    res = kept + [row for c in cities for row in check(c)]
    path.write_text(json.dumps(res, indent=1, default=str))
