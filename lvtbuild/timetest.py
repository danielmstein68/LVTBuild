"""Backtest over time: run the model as of an earlier year, then see what got built.

    tt = time_backtest(parcels_then, parcels_now, rules, config, base_costs,
                       start_year=2019, end_year=2025)

`parcels_then` is the assessment roll as of `start_year` (standardized and zoned
like any city run); `parcels_now` is today's roll. The model runs on the earlier
roll exactly as it would have then: calibrated on projects finished in the ten
years before `start_year`, under that year's taxes as given in `config`.

Feasible does not mean built: most feasible parcels stay unbuilt for years, so a
feasible parcel left empty is not an error. The test asks three questions:

1. Did building come from parcels the model called feasible? Of the market-rate
   projects finished from `start_year` to `end_year`, the share on parcels the
   model said penciled at the start.
2. Were feasible parcels built more often than infeasible ones? Build rates on
   each, and the ratio between them.
3. Do feasible parcels get built at the same rate? The headline assumes newly
   feasible parcels convert like today's feasible parcels. Rates are compared
   by how far a parcel clears the threshold, by whether it already has a
   building, and by zone. If barely-feasible parcels convert much more slowly
   than feasible parcels as a whole, the headline is overstated.

New projects are matched to earlier parcels by parcel ID, and, where both rolls
have geometry, by earlier parcels whose interior point falls inside a newly
built parcel (lots are often merged or split when rebuilt).

Zoning should be what was in force at the start: the start-year map joined to the
earlier roll and the start-year rules table (`zoning.load_rules(city, as_of=year)`),
passed with `zoning_as_of`. If the rules changed during the window, pass
`rules_until` (the year the change took effect) and the window is cut to end
`CONSTRUCTION_LAG_YEARS` later, so the test counts only projects likely permitted
under the start-year rules. Without start-year zoning, a test on today's rules
either leaves rezoned zones out (`zones_changed`) or is kept out of the shared
slope pool (`zoning_changed`). Rents and costs are the config's.
"""

import dataclasses
import fnmatch
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd

from .assumptions import DEFAULT, Assumptions
from .config import CityConfig
from .history import MIN_UNITS, _project_units, exclusions
from .rents import ZipRents
from .conversion import fit_slope, margin_points, site_covariates
from .run import CityResult, run_city

UNDER_CONSTRUCTION_SHARE = 0.5
"""A project whose earlier parcels already carried at least this share of today's
building value was under construction at the start: the decision to build came
before the test window, so it is set aside (not counted as built, and its parcels
left out of the rates). Chosen value."""

MIN_PROJECTS_FOR_SLOPE = 10
"""Fewest distinct built projects on candidate parcels needed to fit the city's own
slope; fewer give a slope (and a robust standard error) that can't be trusted."""

CONSTRUCTION_LAG_YEARS = 2
"""Years from a building permit to a finished apartment building. The Census Survey
of Construction reports roughly one and a half to two years from authorization to
completion for buildings with 5+ units in recent years; rounded up so projects
finished in the window were permitted before the rules changed."""

MARGIN_BANDS = [(-1.0, 0.0, "infeasible"), (0.0, 0.01, "barely (0-1 pt)"),
                (0.01, 0.02, "1-2 pt"), (0.02, 1.0, "over 2 pt")]
"""Return on cost minus the threshold, in bands. Upper bound exclusive."""


@dataclass
class TimeTest:
    start_year: int
    end_year: int
    run: CityResult                 # the model run on the earlier roll
    parcels: pd.DataFrame           # earlier candidates: feasible, margin, built
    projects: pd.DataFrame          # projects built in the window, matched back
    q1: dict = field(default_factory=dict)
    q2: dict = field(default_factory=dict)
    q3: dict = field(default_factory=dict)
    zones_changed: tuple = ()
    """Zone code patterns (shell-style, e.g. "RMF*") whose rules changed after the
    start year; their parcels, and projects built on them, are left out of the test."""
    zoning_changed: Optional[str] = None
    """Set when the city's zoning changed substantially after the start year (where or
    how big apartment buildings may be, by right, across much of the city) and the
    test used today's map and rules. Such a test assumes rules that weren't in force,
    so its slope is left out of the shared pool (conversion.pool_from_time_tests)."""
    zones_unknown: tuple = ()
    """With start-year zoning: zone code patterns whose rules in that year couldn't be
    found. Left out like rezoned zones, so the model isn't judged where it had no rules."""
    zoning_as_of: Optional[int] = None
    """Year of the map and rules used for the earlier roll, when they are the ones in
    force at the start (`zoning/as_of_<year>/`) rather than today's."""
    rules_until: Optional[int] = None
    """Year the start-year rules were replaced, if during the window."""
    end_year_requested: Optional[int] = None
    """The end year asked for, when `rules_until` cut the window short."""


def built_projects(parcels_now: pd.DataFrame, start_year: int, end_year: int,
                   min_units: int = MIN_UNITS) -> pd.DataFrame:
    """Today's parcels finished in [start_year, end_year] that belong to market-rate
    projects of `min_units`+ units. One row per parcel, with `project` and
    `project_units` (units counted once per project, see history._project_units)."""
    yb = pd.to_numeric(parcels_now.get("year_built"), errors="coerce")
    now = parcels_now[((yb >= start_year) & (yb <= end_year)).fillna(False)].copy()
    if not len(now):
        return now.assign(project=pd.Series(dtype="string"), project_units=pd.Series(dtype="float64"))
    pid = (now["project_id"].astype("string") if "project_id" in now
           else pd.Series(pd.NA, index=now.index, dtype="string"))
    now["project"] = pid.fillna(now["parcel_id"].astype("string"))
    now["project_units"] = now.groupby("project")["existing_units"].transform(_project_units)
    ex = exclusions(now)
    not_market = ex["not_housing"] | ex["exempt"] | ex["subsidized"]
    bad = now.loc[not_market, "project"].unique()
    units = pd.to_numeric(now["project_units"], errors="coerce")
    return now[(units >= min_units).fillna(False) & ~now["project"].isin(bad)]


def match_to_earlier(built: pd.DataFrame, parcels_then: pd.DataFrame) -> pd.DataFrame:
    """Pairs (project, then_index, matched_by) linking new projects to earlier parcels:
    by parcel ID, then spatially for new parcels whose ID is not in the earlier roll."""
    then_ids = pd.Series(parcels_then.index, index=parcels_then["parcel_id"].astype("string"))
    then_ids = then_ids[~then_ids.index.duplicated()]
    ids = built["parcel_id"].astype("string")
    by_id = ids.isin(then_ids.index)
    pairs = [pd.DataFrame({"project": built.loc[by_id, "project"].to_numpy(),
                           "then_index": then_ids.loc[ids[by_id]].to_numpy(),
                           "matched_by": "parcel_id"})]
    rest = built[~by_id]
    if len(rest) and "geometry" in rest and "geometry" in parcels_then:
        import geopandas as gpd
        new = gpd.GeoDataFrame(rest[["project"]], geometry=rest.geometry, crs=rest.crs)
        old = gpd.GeoDataFrame({"then_index": parcels_then.index},
                               geometry=parcels_then.geometry.representative_point(),
                               crs=parcels_then.crs, index=parcels_then.index)
        if old.crs is not None and new.crs is not None and old.crs != new.crs:
            old = old.to_crs(new.crs)
        hit = gpd.sjoin(old, new, predicate="within", how="inner")
        pairs.append(pd.DataFrame({"project": hit["project"].to_numpy(),
                                   "then_index": hit["then_index"].to_numpy(),
                                   "matched_by": "spatial"}))
    out = pd.concat(pairs, ignore_index=True)
    return out.drop_duplicates(["project", "then_index"])


def _band(margin) -> Optional[str]:
    if pd.isna(margin):
        return None
    for lo, hi, name in MARGIN_BANDS:
        if lo <= margin < hi:
            return name
    return MARGIN_BANDS[0][2] if margin < 0 else MARGIN_BANDS[-1][2]


def _rates(df: pd.DataFrame, by: str, years: int) -> dict:
    """Per group: parcels, share built over the window, and units built per year
    per 100 feasible units (the conversion rate the headline relies on)."""
    out = {}
    for key, g in df.groupby(by, dropna=True, sort=True):
        units = float(g["units_baseline_net"].fillna(0).sum())
        built_units = float(g.loc[g["built"], "units_built"].fillna(0).sum())
        out[str(key)] = {
            "parcels": int(len(g)),
            "built": int(g["built"].sum()),
            "share_built": float(g["built"].mean()),
            "model_units": units,
            "built_units": built_units,
            "units_per_year_per_100": (100 * built_units / units / years) if units else None,
        }
    return out


def time_backtest(parcels_then: pd.DataFrame, parcels_now: pd.DataFrame, rules: pd.DataFrame,
                  config: CityConfig, base_costs: dict[str, float], start_year: int,
                  end_year: int, zip_rents: Optional[ZipRents] = None,
                  bg_rents: Optional[pd.Series] = None, min_units: int = MIN_UNITS,
                  base: Assumptions = DEFAULT, zoning_changed: Optional[str] = None,
                  zones_changed=(), zoning_as_of: Optional[int] = None,
                  rules_until: Optional[int] = None, zones_unknown=()) -> TimeTest:
    """Start-year zoning (preferred): `rules` from `load_rules(city, as_of=year)` and
    `parcels_then` joined to that year's map; pass `zoning_as_of=year`. If those
    rules were replaced during the window, `rules_until` is the year the change took
    effect, and the window ends `CONSTRUCTION_LAG_YEARS` after it. `zones_unknown`:
    zone code patterns whose start-year rules couldn't be found; their parcels, and
    projects built on them, are left out.

    Zoning after the start year, when `rules` and the zone join are today's:
    - `zones_changed`: zone code patterns (shell-style: "H1", "RMF*") whose rules
      changed after `start_year` for apartment buildings. Their parcels, and projects
      built on them, are left out, so the test judges the rest of the city under rules
      that were in force. Use this when the change touched some zones.
    - `zoning_changed`: a short description (change, ordinance, effective date) when
      it touched most of the city. The test still runs, but its slope stays out of
      the shared pool."""
    if end_year < start_year:
        raise ValueError("end_year is before start_year")
    if zoning_as_of is not None and (zoning_changed or zones_changed):
        raise ValueError("zoning_as_of means the rules were in force at the start; "
                         "zoning_changed and zones_changed are for tests on today's rules")
    if zones_unknown and zoning_as_of is None:
        raise ValueError("zones_unknown is for start-year zoning (zoning_as_of)")
    if zoning_as_of is not None and zoning_as_of > start_year:
        raise ValueError("zoning_as_of is after start_year: those rules weren't in force yet")
    end_requested = None
    if rules_until is not None:
        if rules_until <= start_year:
            raise ValueError("rules_until is at or before start_year: use that year's rules")
        cut = rules_until + CONSTRUCTION_LAG_YEARS
        if cut < end_year:
            end_requested, end_year = end_year, cut
    years = end_year - start_year + 1
    config_then = dataclasses.replace(config, year=start_year)
    run = run_city(parcels_then, rules, config_then, base_costs, bg_rents=bg_rents,
                   base=base, zip_rents=zip_rents)
    a = run.assumptions
    out = run.parcels

    built = built_projects(parcels_now, start_year, end_year, min_units)
    pairs = match_to_earlier(built, parcels_then) if len(built) else pd.DataFrame(
        columns=["project", "then_index", "matched_by"])
    project_units = built.groupby("project")["project_units"].first().astype("float64")

    # Projects already under construction at the start: set aside.
    imp_then = pd.to_numeric(parcels_then["improvement_value"], errors="coerce").fillna(0)
    then_imp = pairs.assign(v=pairs["then_index"].map(imp_then)).groupby("project")["v"].sum()
    now_imp = pd.to_numeric(built["improvement_value"], errors="coerce").fillna(0) \
        .groupby(built["project"]).sum()
    started = then_imp[then_imp >= UNDER_CONSTRUCTION_SHARE * now_imp.reindex(then_imp.index)]
    started = set(started.index[started > 0])
    set_aside = pairs.loc[pairs["project"].isin(started), "then_index"].unique()
    pairs = pairs[~pairs["project"].isin(started)]
    built = built[~built["project"].isin(started)]
    out = out.drop(index=[i for i in set_aside if i in out.index])

    # Parcels in zones whose rules changed after the start, or whose start-year rules are
    # unknown: left out, with any project on them.
    def leave_out(patterns):
        nonlocal pairs, built, out
        if not patterns:
            return set()
        zc = out["zone_code"].astype("string").fillna("")
        hit = zc.map(lambda z: any(fnmatch.fnmatchcase(z, p) for p in patterns)).astype(bool)
        idx = out.index[hit]
        gone = set(pairs.loc[pairs["then_index"].isin(idx), "project"])
        pairs = pairs[~pairs["project"].isin(gone)]
        built = built[~built["project"].isin(gone)]
        out = out.drop(index=idx)
        return gone

    rezoned = leave_out(zones_changed)
    unknown = leave_out(zones_unknown)

    # Earlier parcels: built if any project landed on them; a project's units are
    # split evenly across the earlier parcels it covers.
    share = pairs.groupby("project")["then_index"].transform("count")
    pairs = pairs.assign(units=pairs["project"].map(project_units).astype("float64")
                         / share.astype("float64"))
    units_on = pairs.groupby("then_index")["units"].sum()
    project_on = pairs.groupby("then_index")["project"].first()
    out["built"] = out.index.isin(units_on.index)
    out["units_built"] = units_on.reindex(out.index)
    out["margin"] = out["roc_baseline"] - a.roc_threshold
    out["margin_band"] = out["margin"].map(_band)
    imp = pd.to_numeric(out["improvement_value"], errors="coerce").fillna(0)
    out["site"] = imp.gt(0).map({True: "has a building", False: "vacant"})

    # 1. Where building came from.
    p = pairs.assign(candidate=pairs["then_index"].map(out["candidate"]).fillna(False),
                     feasible=pairs["then_index"].map(out["feasible_baseline"]).fillna(False),
                     reason=pairs["then_index"].map(out["exclude_reason"]))
    proj = built.groupby("project").agg(year_built=("year_built", "min"),
                                        units=("project_units", "first"),
                                        zone_code=("zone_code", "first")).reset_index()
    per = p.groupby("project").agg(then_parcels=("then_index", "count"),
                                   candidate=("candidate", "any"), feasible=("feasible", "any"),
                                   matched_by=("matched_by", "first"),
                                   reason=("reason", lambda s: s.dropna().mode().iloc[0]
                                           if s.notna().any() else pd.NA))
    proj = proj.merge(per, left_on="project", right_index=True, how="left")
    proj["matched"] = proj["then_parcels"].fillna(0) > 0
    proj["feasible"] = proj["feasible"].fillna(False).astype(bool)
    proj["candidate"] = proj["candidate"].fillna(False).astype(bool)
    m = proj[proj["matched"]]
    q1 = {
        "under_construction_at_start": len(started),
        "in_rezoned_zones": len(rezoned),
        "in_zones_unknown": len(unknown),
        "projects": int(len(proj)),
        "units": float(proj["units"].sum()),
        "matched": int(len(m)),
        "share_on_feasible": float(m["feasible"].mean()) if len(m) else None,
        "units_share_on_feasible": (float(m.loc[m["feasible"], "units"].sum() / m["units"].sum())
                                    if len(m) and m["units"].sum() else None),
        "share_on_candidates": float(m["candidate"].mean()) if len(m) else None,
        "units_share_in_inferred_rules": _inferred_share(pairs, out, rules),
        "not_candidate_reasons": {str(k): int(v) for k, v in
                                  m.loc[~m["candidate"], "reason"].fillna("unknown").value_counts().items()},
    }

    # 2 and 3. Build rates on earlier candidates.
    cands = out[out["candidate"]].copy()
    feas = cands["feasible_baseline"].astype(bool)
    rate_f = float(cands.loc[feas, "built"].mean()) if feas.any() else None
    rate_i = float(cands.loc[~feas, "built"].mean()) if (~feas).any() else None
    q2 = {
        "candidates": int(len(cands)),
        "feasible": int(feas.sum()),
        "share_built_feasible": rate_f,
        "share_built_infeasible": rate_i,
        "ratio": (rate_f / rate_i) if rate_f is not None and rate_i else None,
    }

    f = cands[feas]
    all_f = _rates(f.assign(all="all feasible"), "all", years).get("all feasible", {})
    barely = _rates(f, "margin_band", years).get("barely (0-1 pt)", {})
    q3 = {
        "all_feasible": all_f,
        "by_margin": _rates(cands, "margin_band", years),
        "by_site": _rates(f, "site", years),
        "by_zone": _rates(f, "zone_code", years),
        "barely_vs_all": (barely["units_per_year_per_100"] / all_f["units_per_year_per_100"]
                          if barely.get("units_per_year_per_100") is not None
                          and all_f.get("units_per_year_per_100") else None),
    }
    # The city's own conversion slope (all candidates), for its config;
    # parcels of one project form one cluster in the standard error.
    clusters = project_on.reindex(cands.index).astype("object")
    clusters = clusters.where(clusters.notna(), pd.Series(cands.index.astype(str), index=cands.index))
    n_projects = int(project_on.reindex(cands.index).dropna().nunique())
    # Per parcel (built or not), with the curve's site terms, as run_city applies it.
    fit = fit_slope(margin_points(cands["roc_baseline"], a.roc_threshold, a),
                    np.ones(len(cands)), cands["built"].astype("float64"), years,
                    clusters=clusters.to_numpy(),
                    covariates=site_covariates(cands["improvement_value"],
                                               cands["units_baseline_net"],
                                               cands["land_value"], cands["lot_area_sqft"]))
    q3["built_projects_on_candidates"] = n_projects
    q3["slope_fit"] = (dataclasses.asdict(fit) if fit is not None
                       and n_projects >= MIN_PROJECTS_FOR_SLOPE else None)
    return TimeTest(start_year, end_year, run, out, proj, q1, q2, q3,
                    tuple(zones_changed), zoning_changed, tuple(zones_unknown), zoning_as_of,
                    rules_until, end_requested)


def _inferred_share(pairs: pd.DataFrame, out: pd.DataFrame, rules: pd.DataFrame) -> Optional[float]:
    """Share of matched units whose earlier parcel's zone has `confidence = inferred`."""
    if "confidence" not in rules or pairs.empty or not pairs["units"].sum():
        return None if "confidence" not in rules else 0.0
    inferred = set(rules.loc[rules["confidence"].eq("inferred").fillna(False), "zone_code"])
    zone = pairs["then_index"].map(out["zone_code"]).astype("string")
    return float(pairs.loc[zone.isin(inferred).fillna(False).to_numpy(), "units"].sum()
                 / pairs["units"].sum())


def _pct(v) -> str:
    return "–" if v is None else f"{v:.0%}"


def _rate_rows(groups: dict, limit: Optional[int] = None) -> list[str]:
    items = sorted(groups.items(), key=lambda kv: -kv[1]["model_units"])[:limit]
    rows = ["| Group | Parcels | Built | Share built | Model units | Units built | "
            "Built per year per 100 model units |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for k, g in items:
        r = g["units_per_year_per_100"]
        rows.append(f"| {k} | {g['parcels']:,} | {g['built']:,} | {g['share_built']:.1%} | "
                    f"{g['model_units']:,.0f} | {g['built_units']:,.0f} | "
                    f"{'–' if r is None else f'{r:.2f}'} |")
    return rows


def time_test_markdown(tt: TimeTest, title: str = "") -> str:
    q1, q2, q3 = tt.q1, tt.q2, tt.q3
    bva = q3["barely_vs_all"]
    lines = [
        f"# Backtest over time{': ' + title if title else ''}",
        "",
        f"The model was run on the {tt.start_year} assessment roll, calibrated on projects finished "
        f"before {tt.start_year}, and compared with the market-rate projects finished "
        f"{tt.start_year}–{tt.end_year}. Feasible does not mean built: most feasible parcels stay "
        "unbuilt for years, so a feasible parcel left empty is not an error.",
        "",
        _zoning_line(tt),
        "",
        "## 1. Did building come from parcels the model called feasible?",
        "",
        f"- {q1['projects']:,} projects ({q1['units']:,.0f} units) built; {q1['matched']:,} matched "
        "to parcels in the earlier roll. Set aside as already under construction at the start: "
        f"{q1['under_construction_at_start']}"
        + (f"; on parcels in zones rezoned since the start ({', '.join(tt.zones_changed)}), "
           f"left out with those parcels: {q1['in_rezoned_zones']}" if tt.zones_changed else "")
        + ".",
        f"- On a parcel the model called feasible: {_pct(q1['share_on_feasible'])} of projects, "
        f"{_pct(q1['units_share_on_feasible'])} of units.",
        f"- On a candidate parcel at all: {_pct(q1['share_on_candidates'])}. "
        "Projects on non-candidates, by reason: "
        + (", ".join(f"{k} {v}" for k, v in q1["not_candidate_reasons"].items()) or "none") + ".",
        "",
        "## 2. Were feasible parcels built more often?",
        "",
        f"- Share built over the period: feasible {_pct(q2['share_built_feasible'])}, "
        f"infeasible {_pct(q2['share_built_infeasible'])} "
        f"({q2['feasible']:,} of {q2['candidates']:,} candidates were feasible).",
        "- Feasible parcels were built "
        + (f"{q2['ratio']:.1f} times as often." if q2["ratio"] else "– (no comparison possible)."),
        "",
        "## 3. Do feasible parcels get built at the same rate?",
        "",
        "The headline's conversion curve assumes building gets more likely the more a parcel "
        "clears the threshold.",
        "",
        "- Barely-feasible parcels converted at "
        + (f"**{bva:.2f}x** the rate of all feasible parcels." if bva is not None else "– (too few)."),
        "- " + (f"This city's own slope: **{q3['slope_fit']['slope']:.2f} per point of margin** "
                f"(robust standard error {q3['slope_fit']['se']:.2f}; "
                f"{q3['slope_fit']['built_parcels']} built parcels). To use it, add to the city's "
                f"config: `conversion_slope: {{value: {q3['slope_fit']['slope']:.3f}, source: ...}}` and "
                f"`conversion_slope_se: {{value: {q3['slope_fit']['se']:.3f}, source: ...}}`; it is "
                "blended with the shared slope by precision."
                if q3["slope_fit"] else
                (f"Too little building to fit the city's own slope ({q3['built_projects_on_candidates']} "
                 f"projects on candidate parcels; at least {MIN_PROJECTS_FOR_SLOPE} needed)."
                 if q3["built_projects_on_candidates"] < MIN_PROJECTS_FOR_SLOPE else
                 f"The city's own slope couldn't be fitted ({q3['built_projects_on_candidates']} "
                 "projects on candidate parcels, but fewer than 2 built parcels or the fit didn't "
                 "converge).")),
        "",
        "By how far the parcel cleared the threshold (all candidates):",
        "",
        *_rate_rows(q3["by_margin"]),
        "",
        "Feasible parcels, vacant or with a building:",
        "",
        *_rate_rows(q3["by_site"]),
        "",
        "Feasible parcels by zone (largest 15 by feasible units):",
        "",
        *_rate_rows(q3["by_zone"], 15),
        "",
        ("**Zoning changed after the start year:** " + tt.zoning_changed + " This test used "
         "today's rules, so its slope is left out of the shared pool.\n\n" if tt.zoning_changed else "")
        + ("Caveats: rents and costs are the config's." if tt.zoning_as_of is not None else
           "Caveats: zoning is today's map and rules (later upzonings would make parcels look "
           "feasible too early); rents and costs are the config's."),
    ]
    return "\n".join(lines) + "\n"


def _zoning_line(tt: TimeTest) -> str:
    if tt.zoning_as_of is None:
        return ("Zoning: today's map and rules, not those in force at the start"
                + (f"; zones rezoned since ({', '.join(tt.zones_changed)}) left out."
                   if tt.zones_changed else "."))
    line = f"Zoning: the map and rules in force in {tt.zoning_as_of}."
    if tt.zones_unknown:
        line += (f" Zones whose {tt.zoning_as_of} rules couldn't be found ({', '.join(tt.zones_unknown)})"
                 f" are left out, with {tt.q1.get('in_zones_unknown', 0)} projects on them.")
    inf = tt.q1.get("units_share_in_inferred_rules")
    if inf:
        line += (f" {inf:.0%} of the matched units are in zones whose rules were inferred rather "
                 "than read from the code in force (`confidence` in the rules table).")
    if tt.rules_until is not None:
        line += (f" They were replaced in {tt.rules_until}, so the window ends in {tt.end_year} "
                 f"({CONSTRUCTION_LAG_YEARS} years later, the time from permit to finished "
                 "building)"
                 + (f" instead of {tt.end_year_requested}" if tt.end_year_requested else "") + ".")
    return line


def write_time_test(tt: TimeTest, outdir, title: str = ""):
    """time_test.md, time_test.json, time_test_projects.csv, time_test_parcels.csv."""
    import json
    from pathlib import Path
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "time_test.md").write_text(time_test_markdown(tt, title), encoding="utf-8")
    (outdir / "time_test.json").write_text(json.dumps(
        {"start_year": tt.start_year, "end_year": tt.end_year,
         "zoning_changed_since_start": tt.zoning_changed, "zones_changed": list(tt.zones_changed),
         "zoning_as_of": tt.zoning_as_of, "zones_unknown": list(tt.zones_unknown), "rules_until": tt.rules_until,
         "end_year_requested": tt.end_year_requested,
         "q1": tt.q1, "q2": tt.q2, "q3": tt.q3},
        indent=2, default=float), encoding="utf-8")
    tt.projects.to_csv(outdir / "time_test_projects.csv", index=False)
    cols = [c for c in ("parcel_id", "zone_code", "site", "roc_baseline", "margin", "margin_band",
                        "feasible_baseline", "units_baseline_net", "built", "units_built")
            if c in tt.parcels]
    tt.parcels.loc[tt.parcels["candidate"], cols].to_csv(outdir / "time_test_parcels.csv", index=False)
    return outdir / "time_test.md"


def roll_from_earlier_values(parcels_now: pd.DataFrame, values_then: pd.DataFrame,
                             start_year: int) -> tuple[pd.DataFrame, dict]:
    """An earlier roll for counties that publish old values but not old building data.

    `values_then`: parcel_id, land_value, improvement_value as of `start_year`.
    Today's parcels (standardized, zoned) supply everything else. Parcels whose
    building was finished in or after `start_year` didn't have it then: their year
    built, units, property category, condo flag, project and subsidy flags are set
    unknown, so the screen judges them by the earlier land and building values.

    Limits, returned in the report: earlier parcels whose ID no longer exists (lots
    merged or split since, often exactly the ones rebuilt) are dropped, and other
    building data is today's.
    """
    then_vals = values_then.drop_duplicates("parcel_id").set_index(
        values_then["parcel_id"].astype("string").drop_duplicates())
    ids_now = parcels_now["parcel_id"].astype("string")
    keep = ids_now.isin(then_vals.index)
    then = parcels_now[keep].copy()
    key = then["parcel_id"].astype("string")
    for col in ("land_value", "improvement_value"):
        then[col] = pd.to_numeric(key.map(then_vals[col]), errors="coerce").to_numpy()
    yb = pd.to_numeric(then.get("year_built"), errors="coerce")
    since = (yb >= start_year).fillna(False)
    for col, empty in (("year_built", pd.NA), ("existing_units", pd.NA),
                       ("property_category", pd.NA), ("project_id", pd.NA)):
        if col in then:
            then.loc[since, col] = empty
    for col in ("is_condo", "is_subsidized"):
        if col in then:
            then.loc[since, col] = False
    report = {
        "earlier_parcels": int(then_vals.shape[0]),
        "matched_today": int(keep.sum()),
        "earlier_ids_gone": int((~then_vals.index.isin(ids_now)).sum()),
        "built_since_start": int(since.sum()),
    }
    return then, report
