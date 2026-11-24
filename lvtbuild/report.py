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

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from .config import CityConfig  # noqa: E402
from .lvtshift import apply_style  # noqa: E402
from .run import CityResult  # noqa: E402

CASE_LABELS = {"low": "hard costs -15%", "base": "base costs", "high": "hard costs +15%"}


def headline(result: CityResult) -> dict:
    annual = {k: v.annual for k, v in result.units_per_year.items()}
    return {
        "annual": annual["base"],
        "low": min(annual.values()),
        "high": max(annual.values()),
        "cap": result.units_per_year["base"].cap,
        "cap_binds": result.units_per_year["base"].cap_binds,
    }


def write_outputs(result: CityResult, config: CityConfig, outdir: Path) -> Path:
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    apply_style()

    table = pd.DataFrame(result.parcels.drop(columns="geometry", errors="ignore"))
    table.to_csv(outdir / "results.csv", index=False)
    (outdir / "summary.md").write_text(summary_markdown(result, config), encoding="utf-8")

    _units_chart(result, config, outdir / "units_per_year.png")
    newly = result.parcels[result.parcels["newly_feasible"].astype(bool)]
    for col, name in (("property_category", "units_by_category.png"), ("zone_code", "units_by_zone.png")):
        _breakdown_chart(newly, col, config, outdir / name)
    if "geometry" in result.parcels:
        _map(result.parcels, config, outdir / "map.png")
    return outdir


def summary_markdown(result: CityResult, config: CityConfig) -> str:
    h = headline(result)
    a, t = result.assumptions, result.taxes
    if h["cap"] is None:
        cap_line = ("**Not capped yet:** the split-rate evidence ceiling isn't set in "
                    "`assumptions.py`, so this is the newly feasible stock spread over "
                    f"{a.build_out_years} years.")
    else:
        cap_line = (f"Evidence ceiling: {h['cap']:,.0f} units/year "
                    f"({'binds' if h['cap_binds'] else 'does not bind'}).")
    lines = [
        f"# {config.name}: construction from a land value tax shift",
        "",
        f"**Cost channel: about {h['annual']:,.0f} extra units per year** "
        f"(range {h['low']:,.0f}–{h['high']:,.0f} across hard costs ±{a.cost_band:.0%}).",
        "",
        cap_line,
        "",
        "The range is not ordered by cost: lower costs make more projects pencil *already*, "
        "so fewer become *newly* feasible, while higher costs can push more parcels to just "
        "below the line, where the reform tips them over. A wide range means many parcels "
        "sit near the threshold and the answer is sensitive to costs.",
        "",
        "## Newly feasible units",
        "",
        "| Case | Newly feasible units | Units per year |",
        "| --- | --- | --- |",
    ]
    for case, upy in result.units_per_year.items():
        lines.append(f"| {CASE_LABELS[case]} | {upy.stock:,.0f} | {upy.annual:,.1f} |")

    lines += ["", "## Parcels screened", "", "| Result | Parcels |", "| --- | --- |"]
    for k, v in result.screen_counts.items():
        lines.append(f"| {k} | {v:,} |")

    cands = result.parcels[result.parcels["candidate"]]
    if len(cands):
        by_bg = (cands["rent_source"] == "block_group").mean()
        parked = cands["parking_spaces"].fillna(0) > 0
        surface = (cands["parking_type"] == "surface") & parked
        lines += [
            "",
            "## Rents and parking (candidate parcels)",
            "",
            f"- Rent: {by_bg:.0%} priced from block-group rents, the rest at the city rent; "
            f"median ${cands['rent_per_unit_month'].median():,.0f} per unit per month.",
            f"- Parking: {parked.mean():.0%} of candidates' best projects need parking; "
            f"{surface.sum():,} park on the surface (${a.surface_parking_cost_per_space:,.0f}/space), "
            f"{(parked & ~surface).sum():,} in structures (${a.parking_cost_per_space:,.0f}/space).",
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
        f"- New buildings assessed at {result.assessed_to_cost:.2f} x development cost"
        + (" (measured from recent buildings)" if config.assessed_to_cost is None else ""),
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
                 "rent_per_unit_month", *cost_inputs, "union_factor", "cap_rate",
                 "housing_units"):
        s = getattr(config, name)
        if s is not None:
            lines.append(f"| {name} | {s.value:,.4g} | {s.source} |")
    lines += [
        "",
        f"Sliders: θ = {a.theta}, feasibility threshold = {a.roc_threshold:.1%} return on cost.",
        "",
    ]
    return "\n".join(lines)


def _units_chart(result, config, path):
    h = headline(result)
    fig, ax = plt.subplots(figsize=(6, 2.4))
    ax.errorbar([h["annual"]], [0], xerr=[[h["annual"] - h["low"]], [h["high"] - h["annual"]]],
                fmt="o", capsize=6, markersize=9)
    ax.set_yticks([])
    ax.set_xlim(left=0, right=max(h["high"], 1) * 1.25)
    ax.set_xlabel("Extra units per year (cost channel)")
    ax.set_title(f"{config.name}: {h['annual']:,.0f} units/year (range {h['low']:,.0f}–{h['high']:,.0f})")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _breakdown_chart(newly, col, config, path):
    fig, ax = plt.subplots(figsize=(7, 4))
    if col in newly and newly[col].notna().any() and len(newly):
        s = newly.groupby(newly[col].astype(str))["units"].sum().sort_values()
        ax.barh(s.index, s.values)
        ax.set_xlabel("Newly feasible units (base costs)")
    else:
        ax.text(0.5, 0.5, "No newly feasible units" if not len(newly) else f"No {col} data",
                ha="center", va="center", transform=ax.transAxes)
        ax.set_axis_off()
    ax.set_title(f"{config.name}: newly feasible units by {col.replace('_', ' ')}")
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
