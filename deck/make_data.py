"""Collect every number the Twin Cities deck shows, from LVTBuild's outputs, and draw
its maps. Writes deck/data.json and deck/assets/map_<city>.png.

    python deck/make_data.py      (from the repo root)

Nothing here computes a new estimate: it reads the city runs (outputs/summary.md,
results.csv, backtest.json, permit_match.json), the metro fit and the robustness
outputs. The one derived figure is the split of each city's headline into "more
buildings" and "bigger buildings", from the per-parcel results:
  today_rate = units_per_year_today / units_baseline_net   (the parcel's yearly chance)
  bigger     = (units_net - units_baseline_net) x today_rate
  more       = extra_units_per_year - bigger
"""

import json
import re
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deck"
ASSETS = OUT / "assets"
CITIES = {"minneapolis": "Minneapolis", "st_paul": "St. Paul"}
PURPLE, GRAY = "#352977", "#EAE7E8"


def summary_numbers(city: str) -> dict:
    s = (ROOT / "cities" / city / "outputs" / "summary.md").read_text(encoding="utf-8")
    num = lambda pat: float(re.search(pat, s).group(1).replace(",", ""))
    rng = lambda pat: [float(x.replace(",", "")) for x in re.search(pat, s).groups()]
    rows = {m.group(1): [float(x.replace(",", "")) for x in m.groups()[1:]]
            for m in re.finditer(r"\| (hard costs [-+]15%|base costs|conversion slope [-+]1 s\.e\.) \| "
                                 r"([\d,.]+) \| ([\d,.]+) \| ([\d,.]+) \| ([\d,.]+) \|", s)}
    return {
        "units_per_year": num(r"Cost channel: about ([\d,]+) extra"),
        "range": rng(r"Cost channel: about [\d,]+ extra units per year\*\* \(range ([\d,]+)–([\d,]+)"),
        "todays_market": num(r"At today's market: about ([\d,]+) extra"),
        "todays_market_range": rng(r"At today's market: about [\d,]+ extra units per year\*\* \(range ([\d,]+)–([\d,]+)"),
        "recent_pace": num(r"permitted ([\d,]+) market-rate units a year in the zones the model covers"),
        "ten_year_pace": num(r"against ([\d,]+) a year over the last ten years"),
        "evidence_ceiling": num(r"Evidence ceiling: ([\d,]+) units/year"),
        "additional_capacity": num(r"- additional capacity: ([\d,]+)"),
        "on_candidates": num(r"- on candidate \(underbuilt\) parcels: ([\d,]+)"),
        "feasible_today": num(r"- feasible today: ([\d,]+)"),
        "newly_feasible": num(r"- newly feasible under the reform: ([\d,]+)"),
        "small_homes": (num(r"could hold about ([\d,]+) more homes") if "**Small homes:**" in s else 0.0),
        "small_home_lots": (num(r"\*\*Small homes:\*\*[^\n]*?([\d,]+) lots could") if "**Small homes:**" in s else 0.0),
        "rent_factor": num(r"Rent level: ([\d.]+) x"),
        "zillow_rent": num(r"new-build rent \(\$([\d,]+) ->"),
        "calibrated_rent": num(r"new-build rent \(\$[\d,]+ -> \$([\d,]+)\)"),
        "rent_projects": num(r"so that 50% of ([\d,]+) recent"),
        "assessed_ratio": num(r"assessed at ([\d.]+) x development cost"),
        "tax_current": num(r"- Current: ([\d.]+); reform"),
        "tax_land": num(r"reform: land ([\d.]+), buildings"),
        "tax_buildings": num(r"reform: land [\d.]+, buildings ([\d.]+)"),
        "release_parcels": num(r"([\d,]+) vacant or underused parcels sit in zones"),
        "release_vacant": num(r"\(([\d,]+) vacant\)"),
        "release_median_pct": num(r"by a median ([\d.]+)% of land value per year"),
        "cost_cases": rows,
        "slope_text": re.search(r"Conversion curve: slope ([\d.]+ ± [\d.]+)", s).group(1),
    }


def split_headline(city: str) -> dict:
    r = pd.read_csv(ROOT / "cities" / city / "outputs" / "results.csv", low_memory=False,
                    usecols=["units_net", "units_baseline_net", "units_per_year_today",
                             "extra_units_per_year", "zone_code", "prototype"])
    base = pd.to_numeric(r["units_baseline_net"], errors="coerce")
    today = pd.to_numeric(r["units_per_year_today"], errors="coerce").fillna(0)
    extra = pd.to_numeric(r["extra_units_per_year"], errors="coerce").fillna(0)
    rate = (today / base).where(base > 0, 0).fillna(0)
    bigger = ((pd.to_numeric(r["units_net"], errors="coerce").fillna(0) - base.fillna(0)) * rate)
    fam = r["zone_code"].astype(str).str.extract(r"^(?:[a-z_]+\|)?([A-Z]+)")[0].fillna("other")
    by_proto = extra.groupby(r["prototype"].fillna("none")).sum().sort_values(ascending=False)
    return {"total": float(extra.sum()), "bigger": float(bigger.sum()),
            "more": float(extra.sum() - bigger.sum()),
            "by_building": {k: round(float(v), 1) for k, v in by_proto.items() if v > 0.05}}


def backtest(city: str) -> dict:
    b = json.loads((ROOT / "cities" / city / "outputs" / "backtest.json").read_text())["recall"]
    p = json.loads((ROOT / "cities" / city / "outputs" / "permit_match.json").read_text())
    return {"projects": b["projects"], "in_by_right_zone": b["share_in_by_right_zone"],
            "fit": b["share_fit"], "model_to_actual_units": b["median_model_to_actual_units"],
            "permit_units_per_year": p["units_per_year"]}


def draw_map(city: str):
    res = pd.read_csv(ROOT / "cities" / city / "outputs" / "results.csv", low_memory=False,
                      usecols=["parcel_id", "candidate", "extra_units_per_year"])
    if city == "minneapolis":
        g = gpd.read_parquet(ROOT / "cities" / city / "data" / "hennepin_parcels.gpq")
        g["parcel_id"] = "p" + g["PID"].astype(str)
        res["parcel_id"] = res["parcel_id"].astype(str)
    else:
        g = gpd.read_parquet(ROOT / "cities" / city / "data" / "ramsey_parcels_stpaul.gpq")
        g["parcel_id"] = pd.to_numeric(g["ParcelID"], errors="coerce")
        res["parcel_id"] = pd.to_numeric(res["parcel_id"], errors="coerce")
    g = g[["parcel_id", "geometry"]].to_crs(26915)
    g["geometry"] = g.geometry.force_2d() if hasattr(g.geometry, "force_2d") else g.geometry
    m = g.merge(res, on="parcel_id", how="left")
    extra = pd.to_numeric(m["extra_units_per_year"], errors="coerce").fillna(0)
    fig, ax = plt.subplots(figsize=(6, 7.5), dpi=200)
    m.plot(ax=ax, color=GRAY, linewidth=0)
    hit = m[extra > 0.01].assign(e=extra[extra > 0.01])
    cmap = LinearSegmentedColormap.from_list("cle", ["#B9B3D6", PURPLE])
    hit.plot(ax=ax, column=np.log10(hit["e"].clip(upper=hit["e"].quantile(0.99))), cmap=cmap,
             linewidth=0)
    ax.set_axis_off()
    fig.savefig(ASSETS / f"map_{city}.png", bbox_inches="tight", pad_inches=0.02,
                facecolor="white")
    plt.close(fig)
    return {"parcels_with_gain": int((extra > 0.01).sum()), "matched": int(m["extra_units_per_year"].notna().sum())}


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    data = {"cities": {}}
    for c, name in CITIES.items():
        cfg = yaml.safe_load((ROOT / "cities" / c / "config.yaml").read_text(encoding="utf-8"))
        d = summary_numbers(c)
        d.update(name=name, cap_rate=cfg["market"]["cap_rate"]["value"],
                 split=split_headline(c), backtest=backtest(c), map=draw_map(c))
        data["cities"][c] = d
    costs = pd.read_csv(ROOT / "data" / "twin_cities" / "base_costs.csv")
    data["costs_local"] = dict(zip(costs["construction"], costs["base_psf"]))
    nat = pd.read_csv(ROOT / "data" / "defaults" / "base_costs.csv")
    data["costs_old_minneapolis"] = {k: round(v * (1.177 if k == "wood walk-up" else 1.171))
                                     for k, v in zip(nat["construction"], nat["base_psf"])}
    fit = json.loads((ROOT / "cities" / "metro" / "outputs" / "slope_fit.json").read_text())
    data["metro_fit"] = {"slope": fit["fit"]["slope"], "se": fit["fit"]["se"],
                         **{k: v for k, v in fit["panel"].items() if k in ("observations", "built", "cities")}}
    data["oos"] = {n: json.loads((ROOT / "cities" / "metro" / "outputs" / f"oos_{n}.json").read_text())
                   for n in ("2021-2022_to_2023-2025", "2021-2023_to_2024-2025")}
    data["robust_curve"] = json.loads((ROOT / "cities" / "metro" / "outputs" / "robustness_curve.json").read_text())
    data["robust_city"] = json.loads((ROOT / "cities" / "robustness.json").read_text())
    data["rent_holdout"] = json.loads((ROOT / "cities" / "rent_holdout.json").read_text())
    (OUT / "data.json").write_text(json.dumps(data, indent=1, default=str))
    for c, d in data["cities"].items():
        print(c, {k: d[k] for k in ("units_per_year", "range", "todays_market", "split", "map")})


if __name__ == "__main__":
    main()
