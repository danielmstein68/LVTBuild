"""Write a city's outputs: per-parcel CSV, summary, charts.

    write_outputs(result, config, outdir)

Files in `outdir` (normally `cities/<city>/outputs/`):
- results.csv              every parcel: screen reason, fit, ROC before/after, newly feasible
- summary.md               headline units per year, range, cap, counts, inputs and sources
- units_per_year.png       the headline with its range across hard-cost cases
- units_by_category.png    newly feasible units by property category
- units_by_zone.png        newly feasible units by zone
- map.png                  candidate and newly feasible parcels (when geometry is present)
"""

import math
from pathlib import Path
from typing import Optional

from .capacity import capacity_by_zone, small_homes, summarize_capacity

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .config import CityConfig  # noqa: E402
from .lvtshift import apply_style  # noqa: E402
from .run import CityResult  # noqa: E402

CASE_LABELS = {"low": "hard costs -15%", "base": "base costs", "high": "hard costs +15%",
               "slope_low": "conversion slope -1 s.e.", "slope_high": "conversion slope +1 s.e."}


def headline(result: CityResult) -> dict:
    annual = {k: v.annual for k, v in result.units_per_year.items()}
    return {
        "annual": annual["base"],
        "low": min(annual.values()),
        "high": max(annual.values()),
        "cap": result.units_per_year["base"].cap,
        "cap_binds": result.units_per_year["base"].cap_binds,
    }


def rent_line(result: CityResult) -> str:
    cal, a = result.calibration, result.assumptions
    base = cal.base_rent
    f = cal.rent_factor if cal.rent_factor is not None else 1.0
    if cal.rent_source == "measured":
        line = (f"- Rent level: {f:.2f} x the Zillow-based new-build rent "
                f"(${base:,.0f} -> ${base * f:,.0f}), so that {a.rent_calibration_share:.0%} of "
                f"{cal.rent_projects} recent market-rate projects, re-run as vacant lots, pencil today")
        if cal.rent_at_bound:
            line += (f". **The factor hit its bound ({a.rent_factor_bounds[0]}-"
                     f"{a.rent_factor_bounds[1]}): check costs, cap rate and the project data**")
        elif not 0.8 <= f <= 1.25:
            line += (". The factor is far from 1: rents, costs or the cap rate may be off, or "
                     "recent projects had help the data doesn't show (abatements, subsidy)")
        return line
    if cal.rent_source == "config":
        return f"- Rent level: {f:.2f} x the Zillow-based new-build rent (set in config)"
    return (f"- Rent level: not calibrated (fewer than {a.rent_calibration_min_projects} recent "
            f"projects fit the zoning rules); Zillow-based rent ${base:,.0f} used as is")


def planned_lines(result: CityResult) -> list[str]:
    p = with_planned_developments(result)
    if p is None:
        return []
    return [f"**Including planned developments: about {p['annual']:,.0f} extra units per year** "
            f"(range {p['low']:,.0f}–{p['high']:,.0f}). Planned developments (PUDs and similar) "
            f"held {p['share']:.0%} of recent building, but their rules are negotiated project by "
            "project, so the model can't size projects there. This second estimate assumes building "
            "in them responds to the reform like building in the zones the model covers, and is "
            "capped by the same evidence ceiling.", ""]


def todays_market(result: CityResult) -> Optional[dict]:
    """The second, labeled estimate: the same curve with its level set to the city's pace
    over the last `recent_pace_years` instead of ten years. Every parcel's chance scales
    with the level, so extra units scale by recent pace / ten-year pace (then capped by the
    same evidence ceiling). None when either pace is missing."""
    cal, a = result.calibration, result.assumptions
    pace, recent = cal.modeled_per_year, cal.recent_modeled_per_year
    if not pace or recent is None or not math.isfinite(result.units_per_year["base"].annual):
        return None
    ratio = recent / pace

    def scaled(u):
        v = u.uncapped * ratio
        return min(v, u.cap) if u.cap is not None and math.isfinite(u.cap) else v

    vals = {k: scaled(u) for k, u in result.units_per_year.items()}
    return {"annual": vals["base"], "low": min(vals.values()), "high": max(vals.values()),
            "recent_pace": recent, "pace": pace, "ratio": ratio,
            "years": cal.recent_years,
            "projects": cal.recent_projects}


def todays_market_lines(result: CityResult) -> list[str]:
    t = todays_market(result)
    if t is None:
        return []
    y0, y1 = t["years"]
    return [f"**At today's market: about {t['annual']:,.0f} extra units per year** "
            f"(range {t['low']:,.0f}–{t['high']:,.0f}). In {y0}–{y1} the city permitted "
            f"{t['recent_pace']:,.0f} market-rate units a year in the zones the model covers "
            f"({t['projects']} projects), against {t['pace']:,.0f} a year over the last ten years, "
            "the pace behind the headline above. Same curve and margins, level set to the "
            "recent pace. Few projects stand behind it, so read it as a low-market floor, "
            "not a forecast.", ""]


CAPACITY_GROUPS = {"candidate": "Underbuilt (candidates)",
                   "built_near_limit": "Built close to the limit",
                   "too_small": "Too small for any model building"}


def capacity_lines(result: CityResult) -> list[str]:
    """The developable-capacity section: zoned, existing and additional units in zones
    that allow apartments by right, and the funnel to the reform's newly feasible units."""
    c = summarize_capacity(result.parcels)
    lines = ["", "## Developable capacity (zones that allow apartments by right)", "",
             f"Zoning allows about **{c['additional_units']:,.0f} more homes** than are built "
             f"today on developable parcels ({c['zoned_units']:,.0f} zoned, "
             f"{c['existing_units']:,.0f} existing). Zoned capacity is the most units any model "
             "building fits within each parcel's zoning limits; by zone in `capacity_by_zone.csv`.",
             "", "| Parcels | Count | Zoned units | Existing units | Additional units |",
             "| --- | --- | --- | --- | --- |"]
    for k, label in CAPACITY_GROUPS.items():
        g = c["groups"][k]
        lines.append(f"| {label} | {g['parcels']:,} | {g['zoned_units']:,.0f} | "
                     f"{g['existing_units']:,.0f} | {g['additional_units']:,.0f} |")
    u = c["near_limit_units_unknown"]
    if u["parcels"]:
        lines += ["", f"Not counted as additional: {u['parcels']:,} parcels built close to the limit "
                  f"whose units are unknown (mostly commercial buildings worth more than their "
                  f"land); zoning allows {u['zoned_units']:,.0f} units there."]
    lines += ["", "From capacity to building (units, net of homes replaced):", ""]
    lines += [f"- {k}: {v:,.0f}" for k, v in c["funnel"].items()]
    nd = c["not_developable_parcels"]
    if nd:
        lines += ["", "Left out as not developable: " + ", ".join(
            f"{v:,} {k.replace('_', ' ')}" for k, v in nd.items()) + " parcels."]
    sh = small_homes(result.parcels, result.rules)
    if sh["parcels"]:
        lines += ["", f"**Small homes:** on lots that allow a few homes but can't take an "
                  f"apartment building (the zone doesn't allow one, or none fits the lot), "
                  f"{sh['parcels']:,} lots could hold about "
                  f"{sh['additional_homes']:,.0f} more homes than they do today (zoning's "
                  f"per-lot limit less the homes on each lot). The cost channel doesn't price "
                  f"these, so they aren't in the funnel."]
    if c["outside_apartment_zones_parcels"]:
        top = ", ".join(f"{z} ({n:,})" for z, n in c["outside_top_zones"].items())
        lines += [f"{c['outside_apartment_zones_parcels']:,} parcels are in zones without "
                  f"by-right apartments (most: {top}). Some allow a few homes per lot, which "
                  "the model's apartment buildings don't size, so they aren't counted above."]
    return lines


def curve_line(result: CityResult) -> str:
    cal, a = result.calibration, result.assumptions
    if cal.conversion_slope is None:
        return "- Conversion curve: not set"
    own = (f"{cal.conversion_weight_own:.0%} weight on the city's own estimate"
           if cal.conversion_weight_own else "shared slope; no city estimate")
    return (f"- Conversion curve: slope {cal.conversion_slope:.2f} ± {cal.conversion_slope_se:.2f} "
            f"per point of margin ({own}; responsiveness {a.responsiveness:g}), level set to "
            "the city's pace")


RENT_SOURCES = {"zip": "ZIP-code rent (Zillow ZORI)",
                "block_group": "block-group rent (ACS)", "city": "the city rent"}


def method_line(result: CityResult) -> str:
    u = result.units_per_year["base"]
    cal = result.calibration
    if u.method == "no pace":
        if cal.built_per_year:
            return ("**Headline not computed:** none of the city's recent market-rate building "
                    "happened in zones the model covers (see coverage below), so the conversion "
                    "curve can't be set. Add rules for the zones where building happens.")
        return ("**Headline not computed:** there is no record of recent market-rate building, "
                "so the conversion curve can't be set to the city's pace. Check `year_built` and "
                "`existing_units` in the parcel data.")
    line = (f"Method: every candidate parcel gets a yearly chance of being built that rises with "
            f"how well its best project pencils (each extra point of return on cost makes "
            f"building {math.exp(cal.conversion_slope):.2f}x as likely), set so that today the "
            f"chances add up to the city's actual pace in the zones the model covers, "
            f"{cal.modeled_per_year:,.0f} units a year. "
            "The headline is how much the reform raises those chances, times the units.")
    idle = idle_capacity_share(result.parcels, cal)
    if idle is not None and idle > IDLE_CAPACITY_WARN:
        line += (f" **{idle:.0%} of today's feasible units are in zones where no apartments were "
                 "built in the last 10 years.** If those zones were upzoned recently, the city's "
                 "past pace doesn't reflect the new capacity yet, and the headline may be low.")
    share = coverage_share(cal)
    if share is not None and share < COVERAGE_WARN:
        line += (f" **It covers only {share:.0%} of the city's recent building;** the rest happened "
                 "in zones without rules, planned developments or zones where apartments aren't "
                 "allowed by right, and would likely respond to the reform too, so the headline "
                 "understates the citywide effect.")
    return line


COVERAGE_WARN = 0.8
"""Below this share of recent units in modeled zones, the summary warns that the headline
understates the citywide effect."""

COVERAGE_LABELS = {"modeled": "in zones the model covers", "site_specific": "planned developments",
                   "not_by_right": "zones where apartments aren't allowed by right",
                   "not_in_rules": "zones with no rules", "no_zone": "no zone"}


def coverage_share(cal) -> float | None:
    if not cal.coverage:
        return None
    return cal.coverage["share_by_status"]["modeled"]


def with_planned_developments(result: CityResult) -> dict | None:
    """A second, citywide estimate that adds planned developments (`site_specific`
    zones), whose rules are negotiated project by project so the model can't size
    projects there. Assumes building there responds to the reform like building in
    modeled zones: every case is scaled by (modeled + planned units) / modeled units,
    then capped by the same evidence ceiling. None when the city has no recent
    planned-development building."""
    c = result.calibration.coverage
    if not c:
        return None
    by = c["units_by_status"]
    if not by.get("site_specific") or not by.get("modeled"):
        return None
    factor = (by["modeled"] + by["site_specific"]) / by["modeled"]
    vals = {}
    for case, u in result.units_per_year.items():
        if not math.isfinite(u.uncapped):
            return None
        v = u.uncapped * factor
        vals[case] = min(v, u.cap) if u.cap is not None else v
    return {"factor": factor, "share": c["share_by_status"]["site_specific"],
            "annual": vals["base"], "low": min(vals.values()), "high": max(vals.values())}


IDLE_CAPACITY_WARN = 0.5
"""Above this share of today's feasible units in zones with no recent market-rate
building, the summary warns that the city's pace may predate its zoning."""


def idle_capacity_share(parcels, cal) -> float | None:
    """Share of today's feasible units (base costs, net) in zones where no recent
    market-rate project was built. A high share often means a recent upzoning: the
    capacity is new, so the city's past pace of building doesn't reflect it yet."""
    if not cal.coverage or "units_by_zone" not in cal.coverage:
        return None
    feas = parcels[parcels["candidate"].astype(bool) & parcels["feasible_baseline"].astype(bool)]
    units = feas["units_baseline_net"].astype("float64").fillna(0)
    if not len(feas) or units.sum() <= 0:
        return None
    built_zones = set(cal.coverage["units_by_zone"])
    idle = ~feas["zone_code"].astype("string").fillna("<none>").isin(built_zones)
    return float(units[idle].sum() / units.sum())


def estimated_units_line(cal) -> str:
    return (f"- **{cal.estimated_unit_share:.0%} of recent units are estimates**, not the "
            "assessor's counts (e.g. from floor area), so the pace of building, the largest "
            "project and the rent calibration are approximate. Buildings with small units or "
            "rented by the bed are overcounted.")


def coverage_line(cal) -> str:
    c = cal.coverage
    if not c or not c["units"]:
        return "- Coverage: no recent building to check"
    parts = [f"{v:.0%} {COVERAGE_LABELS[k]}" for k, v in c["share_by_status"].items() if v]
    top = ", ".join(f"{z} ({u:,.0f})" for z, u in list(c["top_unseen_zones"].items())[:5])
    return ("- Coverage of recent building (units): " + "; ".join(parts)
            + (f". Most units outside covered zones: {top}" if top else ""))


def write_outputs(result: CityResult, config: CityConfig, outdir: Path) -> Path:
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    apply_style()

    table = pd.DataFrame(result.parcels.drop(columns="geometry", errors="ignore"))
    table.to_csv(outdir / "results.csv", index=False)
    capacity_by_zone(result.parcels).to_csv(outdir / "capacity_by_zone.csv", index=False)
    (outdir / "summary.md").write_text(summary_markdown(result, config), encoding="utf-8")

    _units_chart(result, config, outdir / "units_per_year.png")
    for col, name in (("property_category", "units_by_category.png"), ("zone_code", "units_by_zone.png")):
        _breakdown_chart(result.parcels, col, config, outdir / name)
    if "geometry" in result.parcels:
        _map(result.parcels, config, outdir / "map.png")
    return outdir


def summary_markdown(result: CityResult, config: CityConfig) -> str:
    h = headline(result)
    a, t = result.assumptions, result.taxes
    if h["cap"] is None:
        cap_line = ("**Not capped:** the split-rate evidence ceiling isn't set in "
                    "`assumptions.py`.")
    else:
        cap_line = (f"Evidence ceiling: {h['cap']:,.0f} units/year "
                    f"({'binds' if h['cap_binds'] else 'does not bind'}).")
    lines = [
        f"# {config.name}: construction from a land value tax shift",
        "",
        (f"**Cost channel: about {h['annual']:,.0f} extra units per year** "
         f"(range {h['low']:,.0f}–{h['high']:,.0f} across hard costs ±{a.cost_band:.0%} and "
         f"the conversion slope ±1 standard error)."
         if math.isfinite(h["annual"]) else "**Cost channel: not computed** (see method below)."),
        "",
        cap_line,
        "",
        *planned_lines(result),
        *todays_market_lines(result),
        method_line(result),
        "",
        "The range covers two uncertainties. Costs: the same curve at hard costs ±15% "
        "(this can move the reform's boost either way: cheaper building raises every "
        "parcel's chance of being built, but the curve stops rising 4 points above the "
        "threshold). The conversion slope: how sharply building responds to margin, ±1 "
        "standard error of its estimate; the larger of the two.",
        "",
        "## By cost case (units net of homes replaced)",
        "",
        "| Case | Feasible today | Newly feasible | Extra units per year (uncapped) | "
        "Units per year |",
        "| --- | --- | --- | --- | --- |",
    ]
    for case, upy in result.units_per_year.items():
        lines.append(f"| {CASE_LABELS[case]} | {result.baseline_stock.get(case, result.baseline_stock["base"]):,.0f} | "
                     f"{upy.stock:,.0f} | {upy.uncapped:,.1f} | {upy.annual:,.1f} |")
    lines += capacity_lines(result)
    cal = result.calibration
    lines += [
        "",
        "## Calibration from the city's own recent building",
        "",
        (f"- Market-rate units permitted per year (last 10 years, Met Council permit survey): "
         if cal.history_source == "permits" else
         f"- Market-rate units built per year (last 10 years): ")
        + (f"{cal.built_per_year:,.0f}, of which {cal.modeled_per_year or 0:,.0f} in zones the "
           "model covers (the pace the headline is set to)" if cal.built_per_year else "none on record"),
        coverage_line(cal),
        *([estimated_units_line(cal)] if cal.estimated_unit_share else []),
        f"- Largest recent project: "
        + (f"{cal.max_project_units:,} units ({cal.max_project_source}); no model project is larger"
           if cal.max_project_units else "none on record; project size not limited"),
        f"- New buildings assessed at {cal.assessed_to_cost:.2f} x development cost "
        f"({cal.assessed_source}" + (f", {cal.assessed_projects} projects)"
                                     if cal.assessed_source == "measured" else ")"),
        rent_line(result),
        curve_line(result),
        f"- Recent projects left out as not market-rate: {cal.left_out['not_housing']} not housing, "
        f"{cal.left_out['exempt']} exempt, {cal.left_out['subsidized']} subsidized"
        + (f" (plus {cal.left_out['no_unit_count']} with no unit count)"
           if cal.left_out.get("no_unit_count") else ""),
    ]

    lines += ["", "## Parcels screened", "", "| Result | Parcels |", "| --- | --- |"]
    for k, v in result.screen_counts.items():
        lines.append(f"| {k} | {v:,} |")

    cands = result.parcels[result.parcels["candidate"]]
    if len(cands):
        src = cands["rent_source"].value_counts(normalize=True)
        priced = ", ".join(f"{v:.0%} by {RENT_SOURCES.get(k, k)}" for k, v in src.items())
        parked = cands["parking_spaces"].fillna(0) > 0
        surface = (cands["parking_type"] == "surface") & parked
        lines += [
            "",
            "## Rents and parking (candidate parcels)",
            "",
            f"- Rent: {priced}; "
            f"median ${cands['rent_per_unit_month'].median():,.0f} per unit per month.",
            f"- Parking: {parked.mean():.0%} of candidates' best projects need parking; "
            f"{surface.sum():,} park on the surface (${a.surface_parking_cost_per_space:,.0f}/space), "
            f"{(parked & ~surface).sum():,} in structures (${a.parking_cost_per_space:,.0f}/space).",
            *([f"- Stairs: {(cands['stairs'] == 1).sum():,} candidates' best projects are small "
               f"enough for a single exit stair (up to {a.single_stair_max_stories} stories, "
               f"{a.single_stair_max_units_per_story} units a story), which frees about "
               f"{a.second_stair_sqft:,.0f} sq ft a floor."] if "stairs" in cands else []),
        ]

    lr = result.land_release
    lines += [
        "",
        "## Land release channel (descriptive, no unit estimate)",
        "",
        f"{lr['parcels']:,} vacant or underused parcels sit in zones that allow housing "
        f"({lr['vacant']:,} vacant). The reform raises the tax on {lr['tax_rises']:,} of them, "
        f"by a median {lr['median_change_pct_of_land_value']:.2f}% of land value per year.",
        "",
        "## Taxes (per $1,000 of value)",
        "",
        f"- Current: {t.current_millage:.2f}; reform: land {t.land_millage:.2f}, "
        f"buildings {t.improvement_millage:.2f}",
        f"- Cap: {t.cap_pct}% of value" if t.cap_pct else "- Cap: none",
        *([f"- Caps by class: " + ", ".join(f"{k} {v}%" for k, v in t.class_cap_pct.items())]
          if t.class_cap_pct else []),
        *([f"- Rates by class: " + ", ".join(f"{k} {v:.2f}" for k, v in t.class_millage.items())]
          if t.class_millage else []),
        f"- Levies outside the cap: {t.outside_cap_millage:.2f}",
        "",
        "## Inputs",
        "",
        "| Input | Value | Source |",
        "| --- | --- | --- |",
    ]
    cost_inputs = (("cost_index", "cost_index_elevator") if config.cost_index is not None
                   else ("wage_index",))
    for name in ("current_millage", "reform_ratio", "cap_pct", "outside_cap_millage",
                 "land_millage", "improvement_millage", "assessed_to_cost", "abatement_share",
                 "rent_per_unit_month", *cost_inputs, "union_factor", "fees_per_unit", "cap_rate",
                 "housing_units"):
        s = getattr(config, name)
        if s is not None:
            lines.append(f"| {name} | {s.value:,.4g} | {s.source} |")
    if config.cost_file:
        lines.append(f"| cost_file | {config.cost_file} | hard costs by construction type; "
                     "sources in the file |")
    lines += [
        "",
        f"Sliders: θ = {a.theta}, responsiveness = {a.responsiveness:g}. "
        f"Feasibility threshold (for reporting) = {a.roc_threshold:.1%} return on cost.",
        "",
    ]
    return "\n".join(lines)


def _units_chart(result, config, path):
    h = headline(result)
    fig, ax = plt.subplots(figsize=(6, 2.4))
    if not math.isfinite(h["annual"]):
        ax.text(0.5, 0.5, "Headline not computed: no record of recent building",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return
    ax.errorbar([h["annual"]], [0], xerr=[[h["annual"] - h["low"]], [h["high"] - h["annual"]]],
                fmt="o", capsize=6, markersize=9)
    ax.set_yticks([])
    ax.set_xlim(left=0, right=max(h["high"], 1) * 1.25)
    ax.set_xlabel("Extra units per year (cost channel)")
    ax.set_title(f"{config.name}: {h['annual']:,.0f} units/year (range {h['low']:,.0f}–{h['high']:,.0f})")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _breakdown_chart(parcels, col, config, path):
    fig, ax = plt.subplots(figsize=(7, 4))
    has = "extra_units_per_year" in parcels and parcels["extra_units_per_year"].notna().any()
    if has and col in parcels and parcels[col].notna().any():
        s = (parcels.groupby(parcels[col].astype(str))["extra_units_per_year"].sum()
             .sort_values().tail(15))
        ax.barh(s.index, s.values)
        ax.set_xlabel("Extra units per year, uncapped (base costs)")
    else:
        ax.text(0.5, 0.5, "No headline computed" if not has else f"No {col} data",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
    ax.set_title(f"{config.name}: extra units per year by {col.replace('_', ' ')}")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


MAP_POLYGON_LIMIT = 100_000


def _map(parcels, config, path):
    """Parcel map. Large cities are drawn as points to stay within memory."""
    fig, ax = plt.subplots(figsize=(7, 7))
    layer = parcels
    if len(parcels) > MAP_POLYGON_LIMIT:
        layer = parcels.set_geometry(parcels.geometry.representative_point())
    kw = dict(markersize=0.3) if layer is not parcels else dict(linewidth=0)
    layer.plot(ax=ax, color="#dddddd", **kw)
    layer[layer["candidate"]].plot(ax=ax, color="#9ab", **kw)
    layer[layer["newly_feasible"].astype(bool)].plot(ax=ax, color="#d1495b", **kw)
    ax.set_axis_off()
    ax.set_title(f"{config.name}: candidates (blue) and newly feasible (red)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
