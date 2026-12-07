"""The standard parcel table every city is converted to.

A city notebook loads its parcels (reusing LVTShift's data steps), then calls
`standardize(raw, fields)` with a mapping from standard column to the city's
column. Only `parcel_id`, `land_value` and `improvement_value` are required;
`lot_area_sqft` is computed from geometry when the assessor doesn't carry it.
"""

from typing import Mapping, Optional

import numpy as np
import pandas as pd

REQUIRED = ("parcel_id", "land_value", "improvement_value")
OPTIONAL = (
    "lot_area_sqft", "land_use", "property_category", "year_built",
    "existing_units", "is_exempt", "is_condo", "zone_code", "block_group",
    "tax_class", "project_id", "is_subsidized", "units_estimated", "affordable_share",
)
NUMERIC = ("land_value", "improvement_value", "lot_area_sqft", "year_built", "existing_units",
           "affordable_share")
FLAGS = ("is_exempt", "is_condo", "is_subsidized", "units_estimated")
"""`units_estimated`: True where `existing_units` is an estimate (e.g. from floor area,
`units_from_floor_area`) rather than the assessor's count. The summary reports the
share of recent units that were estimated.

`affordable_share`: share of a rental building's value on an income-restricted tax
class (Minnesota class 4d), 0-1 (`history.affordable_share_from_rate`). When present,
the recent-building history uses it instead of `is_subsidized` to tell market-rate
projects from income-restricted ones; the candidate screen still uses `is_subsidized`."""
SQFT_PER_SQM = 10.763910416709722

NOT_HOUSING = ("hotel", "motel", "nursing", "assisted", "care", "hospital")
"""`property_category` words marking buildings with units that are not apartments."""


def lot_dimensions(gdf) -> pd.DataFrame:
    """Lot width and depth in feet from each parcel polygon: the sides of its minimum
    rotated rectangle (width the shorter), scaled by sqrt(lot area / rectangle area) so
    width x depth equals the lot's area. Irregular lots are treated as the rectangle of
    their own area and proportions. Non-polygon geometry (points) gets NaN, and the
    prototype fit falls back to a square lot."""
    import shapely
    if gdf.crs is None:
        raise ValueError("geometry has no CRS; can't measure lot dimensions")
    metres = gdf.crs.is_projected and all(
        (ax.unit_name or "").lower() in ("metre", "meter") for ax in gdf.crs.axis_info)
    geom = gdf.geometry if metres else gdf.geometry.to_crs(gdf.estimate_utm_crs())
    poly = geom.geom_type.isin(["Polygon", "MultiPolygon"]).to_numpy() & geom.notna().to_numpy()
    width = np.full(len(geom), np.nan)
    depth = np.full(len(geom), np.nan)
    if poly.any():
        g = geom[poly].to_numpy()
        rect = shapely.oriented_envelope(g)
        coords = [np.asarray(r.exterior.coords) if r.geom_type == "Polygon" else None for r in rect]
        a = np.array([np.hypot(*(c[1] - c[0])) if c is not None else np.nan for c in coords])
        b = np.array([np.hypot(*(c[2] - c[1])) if c is not None else np.nan for c in coords])
        short, long_ = np.minimum(a, b), np.maximum(a, b)
        area = shapely.area(g)
        with np.errstate(invalid="ignore", divide="ignore"):
            k = np.sqrt(area / (short * long_))
        ft = np.sqrt(SQFT_PER_SQM)
        width[poly] = short * k * ft
        depth[poly] = long_ * k * ft
    ok = np.isfinite(width) & np.isfinite(depth) & (width > 0)
    return pd.DataFrame({"lot_width_ft": np.where(ok, width, np.nan),
                         "lot_depth_ft": np.where(ok, depth, np.nan)}, index=gdf.index)


def lot_area_from_geometry(gdf) -> pd.Series:
    """Parcel area in square feet, measured in a local projected CRS."""
    if gdf.crs is None:
        raise ValueError("geometry has no CRS; can't measure lot area")
    projected = gdf.geometry.to_crs(gdf.estimate_utm_crs())
    return projected.area * SQFT_PER_SQM


def standardize(raw: pd.DataFrame, fields: Mapping[str, Optional[str]]) -> pd.DataFrame:
    """Rename and type the city's columns into the standard table.

    `fields` maps standard names to the city's column names (None or absent =
    not available). Geometry is kept when `raw` is a GeoDataFrame.
    """
    missing = [k for k in REQUIRED if not fields.get(k)]
    if missing:
        raise ValueError(f"field mapping lacks required: {missing}")
    unknown = set(fields) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        raise ValueError(f"unknown standard fields: {sorted(unknown)}")
    absent = [c for c in fields.values() if c and c not in raw.columns]
    if absent:
        raise ValueError(f"columns not in parcel data: {absent}")

    out = pd.DataFrame(index=raw.index)
    for std in REQUIRED + OPTIONAL:
        src = fields.get(std)
        out[std] = raw[src] if src else np.nan

    out["parcel_id"] = out["parcel_id"].astype("string").str.strip()
    for col in NUMERIC:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out["land_value"] = out["land_value"].fillna(0).clip(lower=0)
    out["improvement_value"] = out["improvement_value"].fillna(0).clip(lower=0)
    for col in FLAGS:
        out[col] = out[col].map(_to_bool).astype("boolean")
    out["zone_code"] = out["zone_code"].astype("string").str.strip().replace("", pd.NA)

    if hasattr(raw, "geometry") and "geometry" in raw:
        import geopandas as gpd
        if raw.crs is not None and raw.geometry.notna().any():
            dims = lot_dimensions(raw)
            out["lot_width_ft"] = dims["lot_width_ft"]
            out["lot_depth_ft"] = dims["lot_depth_ft"]
        out = gpd.GeoDataFrame(out, geometry=raw.geometry, crs=raw.crs)
        if out["lot_area_sqft"].isna().all():
            out["lot_area_sqft"] = lot_area_from_geometry(out)
    return out


def units_from_floor_area(floor_area_sqft, a=None) -> pd.Series:
    """Units estimated from a building's gross floor area, for assessors that publish
    no unit counts: area / (the model's unit size / efficiency), rounded down, at
    least 1 where there is floor area. Same gross area per unit the prototypes use, so
    estimated and modeled units are on one basis. Overcounts buildings with small
    units or rented by the bed (student housing); mark them `units_estimated`."""
    from .assumptions import DEFAULT
    a = a or DEFAULT
    area = pd.to_numeric(pd.Series(floor_area_sqft), errors="coerce")
    units = np.floor(area / (a.unit_size_sqft / a.efficiency))
    units = units.where(~(area > 0) | (units >= 1), 1.0)
    return units.where(area > 0).astype("Int64")


def _to_bool(v):
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA:
        return pd.NA
    if isinstance(v, str):
        s = v.strip().lower()
        if s in {"1", "true", "t", "yes", "y"}:
            return True
        if s in {"0", "false", "f", "no", "n", ""}:
            return False
        return pd.NA
    return bool(v)


def coverage(parcels: pd.DataFrame) -> dict:
    """Share of parcels with each optional field filled, for the run summary."""
    return {c: float(parcels[c].notna().mean()) for c in OPTIONAL if c in parcels}
