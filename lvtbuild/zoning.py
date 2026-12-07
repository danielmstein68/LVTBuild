"""Per-city zoning setup: where it lives, its schema, and checks on it.

Each city keeps its zoning in `cities/<city>/zoning/`:
- `rules.csv`      one row per zone that matters for housing (schema below)
- `zone_codes.csv` every zone code on the map, with parcel counts and match status
- `notes.md`       sources, ordinance version and date, and known gaps

Backtests over time need the rules in force at their start year. Those live in
`cities/<city>/zoning/as_of_<year>/` with the same three files (the map they join is
named in that folder's notes.md and cached under the city's `data/`), loaded with
`load_rules(city, as_of=<year>)`.

The setup flow that fills these is in `.claude/skills/setup-zoning/SKILL.md`.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent

RULES_COLUMNS: tuple[str, ...] = (
    "zone_code",
    "zone_name",
    "multifamily_allowed",  # by-right / conditional / site-specific / no
    "max_height_ft",
    "max_stories",
    "max_far",
    "max_lot_coverage_pct",
    "front_setback_ft",
    "side_setback_ft",
    "rear_setback_ft",
    "min_lot_area_per_unit_sqft",
    "max_density_du_per_acre",
    "min_lot_size_sqft",
    "parking_per_unit",
    "source_section",
    "source_url",
)
"""Required columns. Extra columns (notes, building form, lot width) are allowed."""

NUMERIC_COLUMNS = (
    "max_height_ft", "max_stories", "max_far", "max_lot_coverage_pct",
    "front_setback_ft", "side_setback_ft", "rear_setback_ft",
    "min_lot_area_per_unit_sqft", "max_density_du_per_acre",
    "min_lot_size_sqft", "parking_per_unit",
)

OPTIONAL_NUMERIC_COLUMNS = (
    "max_units_per_lot",
    "density_applies_above_sqft",  # density limits apply only on lots larger than this
    "homes_per_lot_by_right",      # homes a lot may hold where apartment buildings aren't allowed
)
"""Optional columns; validated and converted like the numeric columns when present."""

CONFIDENCE_VALUES = {"confirmed", "inferred"}
"""Optional `confidence` column: `confirmed` when every number was read from the code
in force; `inferred` when some came from a summary, a later or earlier version, or a
neighbouring zone (say which in `notes`). Blank counts as confirmed."""

MULTIFAMILY_VALUES = {"by-right", "conditional", "site-specific", "no"}
"""`site-specific`: planned developments and similar zones whose rules are set project
by project (PUD, PD, specific plans). The model can't size projects there, but the
coverage check counts the building that happens in them."""


def zoning_dir(city: str, as_of: int | None = None) -> Path:
    d = REPO_ROOT / "cities" / city / "zoning"
    return d / f"as_of_{as_of}" if as_of is not None else d


def rules_years(city: str) -> list[int]:
    """Years with a start-year rules table (`zoning/as_of_<year>/rules.csv`)."""
    return sorted(int(p.parent.name.removeprefix("as_of_"))
                  for p in zoning_dir(city).glob("as_of_*/rules.csv")
                  if p.parent.name.removeprefix("as_of_").isdigit())


@dataclass(frozen=True)
class ZoningStatus:
    """Step 1 of the setup flow: what this city already has."""

    city: str
    has_rules: bool
    has_zone_codes: bool
    has_notes: bool

    @property
    def complete(self) -> bool:
        return self.has_rules and self.has_zone_codes and self.has_notes


def zoning_status(city: str) -> ZoningStatus:
    d = zoning_dir(city)
    return ZoningStatus(
        city=city,
        has_rules=(d / "rules.csv").exists(),
        has_zone_codes=(d / "zone_codes.csv").exists(),
        has_notes=(d / "notes.md").exists(),
    )


def validate_rules(df: pd.DataFrame) -> list[str]:
    """Problems with a rules table; an empty list means it passes."""
    problems = []
    missing = [c for c in RULES_COLUMNS if c not in df.columns]
    if missing:
        problems.append(f"missing columns: {', '.join(missing)}")
        return problems

    dupes = df["zone_code"][df["zone_code"].duplicated()].unique()
    if len(dupes):
        problems.append(f"duplicate zone codes: {', '.join(map(str, dupes))}")

    bad_mf = set(df["multifamily_allowed"].dropna().str.strip().str.lower()) - MULTIFAMILY_VALUES
    if bad_mf:
        problems.append(f"multifamily_allowed values not in {sorted(MULTIFAMILY_VALUES)}: {sorted(bad_mf)}")

    if "confidence" in df:
        bad = set(df["confidence"].dropna().astype(str).str.strip().str.lower()) - CONFIDENCE_VALUES
        if bad:
            problems.append(f"confidence values not in {sorted(CONFIDENCE_VALUES)}: {sorted(bad)}")

    for col in NUMERIC_COLUMNS + tuple(c for c in OPTIONAL_NUMERIC_COLUMNS if c in df):
        vals = pd.to_numeric(df[col], errors="coerce")
        non_numeric = df[col].notna() & vals.isna()
        if non_numeric.any():
            problems.append(f"{col}: non-numeric values in rows {list(df.index[non_numeric])}")
        if (vals < 0).any():
            problems.append(f"{col}: negative values")

    allowed = df["multifamily_allowed"].str.strip().str.lower() != "no"
    unsourced = allowed & (df["source_section"].isna() | df["source_url"].isna())
    if unsourced.any():
        problems.append(f"rules without a source: {list(df.loc[unsourced, 'zone_code'])}")
    return problems


SIZE_LIMIT_COLUMNS = ("max_height_ft", "max_stories", "max_far", "max_lot_coverage_pct",
                      "min_lot_area_per_unit_sqft", "max_density_du_per_acre", "max_units_per_lot")


def zones_without_size_limit(rules: pd.DataFrame) -> list[str]:
    """By-right zones with no height, stories, floor-area, coverage, density or
    units-per-lot limit. The model then puts its tallest building on every lot.
    That is right for some downtowns, but usually means a limit was missed: confirm
    each one against the code and say so in notes.md."""
    by_right = rules["multifamily_allowed"].astype(str).str.strip().str.lower().eq("by-right")
    cols = [c for c in SIZE_LIMIT_COLUMNS if c in rules]
    vals = rules[cols].apply(pd.to_numeric, errors="coerce")
    none = vals.isna().all(axis=1)
    return sorted(rules.loc[by_right & none, "zone_code"].astype(str))


def load_rules(city: str, as_of: int | None = None) -> pd.DataFrame:
    """Load and validate a city's rules table: today's, or with `as_of` the one in
    force in that year (for backtests over time). Raises if it fails validation."""
    path = zoning_dir(city, as_of) / "rules.csv"
    if as_of is not None and not path.exists():
        raise FileNotFoundError(f"{city}: no rules table as of {as_of} ({path}); "
                                f"available: {rules_years(city) or 'none'}")
    df = pd.read_csv(path)
    problems = validate_rules(df)
    if problems:
        raise ValueError(f"{city} {path.parent.name}/rules.csv failed validation:\n- "
                         + "\n- ".join(problems))
    for col in NUMERIC_COLUMNS + tuple(c for c in OPTIONAL_NUMERIC_COLUMNS if c in df):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["multifamily_allowed"] = df["multifamily_allowed"].str.strip().str.lower()
    if "confidence" in df:
        df["confidence"] = df["confidence"].astype("string").str.strip().str.lower()
    unlimited = zones_without_size_limit(df)
    if unlimited:
        import warnings
        warnings.warn(f"{city}: by-right zones with no size limit (check against the code): "
                      + ", ".join(unlimited), stacklevel=2)
    return df


def join_zoning(parcels, zoning_layer=None, zone_field: str = "zone_code"):
    """Give every parcel a zone code, recording how it was found.

    Parcels that already carry `zone_code` (from the assessor or an attribute
    join) keep it. The rest, when a zoning polygon layer is given, get the zone
    under a point inside the parcel. Adds `zone_source`: attribute / spatial / none.
    """
    out = parcels.copy()
    has = out["zone_code"].notna()
    out["zone_source"] = pd.Series(pd.NA, index=out.index, dtype="string")
    out.loc[has, "zone_source"] = "attribute"

    if zoning_layer is not None and (~has).any():
        import geopandas as gpd
        if not isinstance(out, gpd.GeoDataFrame):
            raise ValueError("a spatial join needs parcels with geometry")
        need = out.loc[~has]
        pts = gpd.GeoDataFrame(
            {"_idx": need.index}, index=need.index,
            geometry=need.geometry.representative_point(), crs=out.crs,
        )
        zones = zoning_layer[[zone_field, "geometry"]].to_crs(out.crs)
        hit = gpd.sjoin(pts, zones, how="left", predicate="within")
        hit = hit.drop_duplicates("_idx").set_index("_idx")[zone_field]
        hit = hit.dropna().astype("string").str.strip()
        out.loc[hit.index, "zone_code"] = hit
        out.loc[hit.index, "zone_source"] = "spatial"

    out["zone_source"] = out["zone_source"].fillna("none")
    return out


def apply_overlay(parcels, overlay_layer, code_field: str, as_code: str | None = None):
    """Overlay districts that replace the base zone's rules, typically planned
    developments drawn on top of a base zone (a PUD over RS-3). Parcels whose interior
    point falls in an overlay polygon get the overlay's code (or `as_code`, e.g. "PUD",
    when every overlay shares one rules row); the base zone moves to `base_zone_code`
    and `zone_source` becomes "overlay". Run after `join_zoning`."""
    import geopandas as gpd
    out = parcels.copy()
    if "base_zone_code" not in out:
        out["base_zone_code"] = out["zone_code"]
    pts = gpd.GeoDataFrame({"_idx": out.index}, index=out.index,
                           geometry=out.geometry.representative_point(), crs=out.crs)
    layer = overlay_layer[[code_field, "geometry"]].to_crs(out.crs)
    hit = gpd.sjoin(pts, layer, how="inner", predicate="within")
    hit = hit.drop_duplicates("_idx").set_index("_idx")[code_field].dropna()
    code = (pd.Series(as_code, index=hit.index, dtype="string") if as_code
            else hit.astype("string").str.strip())
    out.loc[code.index, "zone_code"] = code
    out.loc[code.index, "zone_source"] = "overlay"
    return out


def match_report(parcel_zone_codes: pd.Series, rules: pd.DataFrame) -> dict:
    """Step 4 of the setup flow: share of parcels whose zone has a rules row."""
    codes = parcel_zone_codes.astype("string").str.strip()
    known = set(rules["zone_code"].astype(str).str.strip())
    matched = codes.isin(known)
    unmatched_counts = codes[~matched].value_counts(dropna=False)
    return {
        "parcels": int(len(codes)),
        "matched": int(matched.sum()),
        "matched_share": float(matched.mean()) if len(codes) else 0.0,
        "top_unmatched": {("<missing>" if pd.isna(k) else str(k)): int(v)
                          for k, v in unmatched_counts.head(10).items()},
    }
