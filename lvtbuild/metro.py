"""Metro-wide conversion-curve slope from yearly parcel rolls, 2021-2025.

The headline's main uncertainty is the conversion slope: how much more often a
parcel gets built per point of margin. Fitted on Minneapolis and St. Paul alone
it rests on a few dozen built parcels. This module fits it on the whole
seven-county Twin Cities region, one observation per candidate parcel per year:

    built in year Y ~ exp(city + year + slope x margin + vacant + log size)

- Parcels: the Metropolitan Council's regional parcel points for each year Y
  (`Parcel_Points_<Y>`, all seven counties), priced as they stood in that roll.
- Built: a new 5+ unit permit issued on the parcel in year Y (Met Council
  permit survey, `lvtbuild.permits`), matched to the parcel polygon of that
  year's roll (`Parcels_<Y>`). Parcels with such a permit in the two years
  before are left out of year Y (already under way).
- Zoning: Minneapolis and St. Paul use their own rules (2021 rules for rolls
  2021-2023, today's for 2024-2025, when both cities' rezonings took effect);
  other cities use the Met Council's planned land use (2040 comprehensive
  plans): apartments allowed in its high, very high and urban density ranges,
  units capped at the planned maximum density.
- City and year terms absorb anything that moves every parcel in a city, or
  every parcel in a year, alike: errors in a city's rent or tax level, interest
  rates. The slope is measured from parcels within a city and year that pencil
  better or worse than each other.

Only the slope and the site terms are used by the city runs; the city and year
terms are not (each city's level is still set to its own pace).
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

BASE = "https://arcgis.metc.state.mn.us/data1/rest/services"
POINTS = BASE + "/parcels/Parcel_Points_{year}/FeatureServer/{layer}"
POLYGONS = BASE + "/parcels/Parcels_{year}/FeatureServer/{layer}"
PLU = BASE + "/planning/PLU/FeatureServer/0"
COUNTIES = {0: "Anoka", 1: "Carver", 2: "Dakota", 3: "Hennepin", 4: "Ramsey",
            5: "Scott", 6: "Washington"}
YEARS = (2021, 2022, 2023, 2024, 2025)
ROLL_FIELDS = ("COUNTY_PIN", "CO_CODE", "CTU_NAME", "ZIP", "EMV_LAND", "EMV_BLDG",
               "EMV_TOTAL", "TAX_CAPAC", "TOTAL_TAX", "USECLASS1", "DWELL_TYPE",
               "YEAR_BUILT", "NUM_UNITS", "ACRES_POLY", "ACRES_DEED", "HOMESTEAD",
               "TAX_EXEMPT", "MKT_YEAR")


def _get(url: str, params: dict, tries: int = 5) -> dict:
    import requests
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, timeout=180)
            r.raise_for_status()
            d = r.json()
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    return {}


def _page(url: str, where: str, fields: str, offset: int, n: int, geometry: bool) -> list[dict]:
    d = _get(url + "/query", {"where": where, "outFields": fields, "outSR": 4326,
                              "orderByFields": "OBJECTID", "resultOffset": offset,
                              "resultRecordCount": n, "returnGeometry": str(geometry).lower(),
                              "f": "json"})
    out = []
    for f in d.get("features", []):
        a = dict(f["attributes"])
        if geometry:
            g = f.get("geometry") or {}
            a["lon"], a["lat"] = g.get("x"), g.get("y")
        out.append(a)
    return out


def fetch_roll(year: int, cache_dir, refresh: bool = False, page: int = 2000,
               workers: int = 8) -> pd.DataFrame:
    """Every parcel point in the seven counties for one year, with `ROLL_FIELDS`,
    `county`, `lon`, `lat`. Cached as `cache_dir/roll_<year>.parquet` and reused."""
    cache_dir = Path(cache_dir)
    path = cache_dir / f"roll_{year}.parquet"
    if path.exists() and not refresh:
        return pd.read_parquet(path)
    frames = []
    for layer, county in COUNTIES.items():
        url = POINTS.format(year=year, layer=layer)
        n = _get(url + "/query", {"where": "1=1", "returnCountOnly": "true", "f": "json"})["count"]
        offsets = range(0, n, page)
        with ThreadPoolExecutor(workers) as ex:
            pages = list(ex.map(lambda o: _page(url, "1=1", ",".join(ROLL_FIELDS), o, page, True),
                                offsets))
        df = pd.DataFrame([r for p in pages for r in p])
        df["county"] = county
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)
    cache_dir.mkdir(parents=True, exist_ok=True)
    out.to_parquet(path, index=False)
    (cache_dir / f"roll_{year}.json").write_text(json.dumps(
        {"source": POINTS.format(year=year, layer="<0-6>"), "downloaded": time.strftime("%Y-%m-%d"),
         "records": len(out)}))
    return out


def fetch_plu(cache_dir, refresh: bool = False):
    """Met Council planned land use polygons (2040 comprehensive plans), cached."""
    import geopandas as gpd
    path = Path(cache_dir) / "planned_land_use.gpq"
    if path.exists() and not refresh:
        return gpd.read_parquet(path)
    d = _get(PLU + "/query", {"where": "1=1", "returnCountOnly": "true", "f": "json"})
    feats, off = [], 0
    while off < d["count"]:
        g = _get(PLU + "/query", {"where": "1=1", "outFields": "OBJECTID,CTU_NAME,METC_DESC,"
                                  "METC_MIND,METC_MAXD,HSGDEN_RNG,BENCHMARK", "outSR": 4326,
                                  "orderByFields": "OBJECTID", "resultOffset": off,
                                  "resultRecordCount": 1000, "f": "geojson"})
        feats += g.get("features", [])
        off += 1000
    gdf = gpd.GeoDataFrame.from_features(feats, crs="EPSG:4326")
    path.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_parquet(path)
    return gdf


# --- Standardizing a roll -------------------------------------------------------------

EXEMPT_WORDS = ("EXEMPT", "5E ", "MUNICIPAL", "MUNI SRVC", "PUBLIC SERVICE", "CHURCH",
                "SCHOOL", "T E MISC", "STATE ACQUIRED", "COMMON AREA", "RAILROAD",
                "TAX FORFEIT", "SPECIAL TAXING", "CEMETERY", "HOSPITAL")
"""Use-class words marking exempt or public land (county wording varies)."""
AFFORDABLE_WORDS = ("4D", "LOW INC", "LOW INCOME")
NOT_HOUSING_WORDS = ("HOTEL", "MOTEL", "NURSING", "ASSISTED")
CLASS_UNITS = ((("TRIPLEX",), 3), (("DOUBLE BUNGALOW", "DUPLEX", "2-3 UNIT", "1-3 UNIT",
                                     "1 TO 3 UNIT"), 2),
               (("1 UNIT", "SINGLE UNIT", "TOWNHOUSE", "TOWNHOME", "ZERO LOT"), 1))
"""Units for small homes where the roll has no count (four of seven counties)."""


def _has(s: pd.Series, words) -> pd.Series:
    up = s.fillna("").astype(str).str.upper()
    out = pd.Series(False, index=s.index)
    for w in words:
        out |= up.str.contains(w, regex=False)
    return out


def standardize_roll(raw: pd.DataFrame, year: int):
    """The standard parcel table (lvtbuild.parcels) from one year's regional points:
    parcel_id (county + COUNTY_PIN), values, lot area, year built, units, flags, city,
    ZIP, `roll_year`, and point geometry (EPSG:26915)."""
    import geopandas as gpd
    num = lambda c: pd.to_numeric(raw[c], errors="coerce")
    cls = raw["USECLASS1"].fillna("").astype(str)
    land, bldg, total = num("EMV_LAND"), num("EMV_BLDG"), num("EMV_TOTAL")
    bldg = bldg.where(bldg.notna(), (total - land).clip(lower=0))
    acres = num("ACRES_POLY").where(num("ACRES_POLY") > 0, num("ACRES_DEED"))
    yb = num("YEAR_BUILT")
    units = num("NUM_UNITS").where(num("NUM_UNITS") > 0)
    for words, n in CLASS_UNITS:
        units = units.fillna(pd.Series(np.where(_has(cls, words), n, np.nan), index=raw.index))
    exempt = raw["TAX_EXEMPT"].astype(str).str.upper().isin(["Y", "YES", "TRUE"]) | _has(cls, EXEMPT_WORDS)
    tax = num("TOTAL_TAX")
    out = pd.DataFrame({
        "parcel_id": raw["county"].astype(str) + ":" + raw["COUNTY_PIN"].astype(str).str.strip(),
        "county": raw["county"], "city": raw["CTU_NAME"].astype("string"),
        "zip_code": raw["ZIP"].astype("string"),
        "land_value": land.fillna(0.0), "improvement_value": bldg.fillna(0.0),
        "lot_area_sqft": acres * 43_560.0,
        "year_built": yb.where(yb > 1800),
        "existing_units": units,
        "is_exempt": exempt.astype("boolean"),
        "is_condo": _has(cls, ("CONDO",)).astype("boolean"),
        "is_subsidized": _has(cls, AFFORDABLE_WORDS).astype("boolean"),
        "property_category": np.where(_has(cls, NOT_HOUSING_WORDS), "hotel or care", cls),
        "is_apartment": (_has(cls, ("APART", "APT")) & ~_has(cls, ("VACANT", "CONDO"))).to_numpy(),
        "tax_rate": (tax / total.where(total > 0) * 1000).to_numpy(),
        "roll_year": year,
    })
    out = out[raw["COUNTY_PIN"].notna().to_numpy() & raw["lon"].notna().to_numpy()]
    geo = gpd.points_from_xy(raw.loc[out.index, "lon"], raw.loc[out.index, "lat"], crs=4326)
    g = gpd.GeoDataFrame(out, geometry=geo).to_crs(26915)
    return g[~g["parcel_id"].duplicated()]


def apartment_rates(parcels: pd.DataFrame, min_parcels: int = 5) -> tuple[pd.Series, pd.Series, float]:
    """Observed tax per $1,000 of value on market-rate apartment parcels: by city, by
    county, and metro-wide (medians; cities with fewer than `min_parcels` fall back to
    their county). Stands in for each city's rate on a new apartment building."""
    ok = parcels["is_apartment"] & ~parcels["is_subsidized"].fillna(False).astype(bool) \
        & parcels["tax_rate"].between(5, 60)
    a = parcels[ok]
    by_city = a.groupby("city")["tax_rate"].agg(["median", "size"])
    by_city = by_city.loc[by_city["size"] >= min_parcels, "median"]
    return by_city, a.groupby("county")["tax_rate"].median(), float(a["tax_rate"].median())


# --- Zoning ----------------------------------------------------------------------------

PLU_APARTMENT_RANGES = ("HIGH", "VERYHIGH", "URBAN")
"""Planned land use areas in these Met Council housing density ranges (HSGDEN_RNG)
count as allowing apartments (medians of the planned range: HIGH 8-19 units an acre,
VERYHIGH 12-34, URBAN 25-60). A plain maximum-density cut doesn't work: some cities
guide single-family land at up to 12 units an acre (Bloomington's "Low Density
Residential (SFD)", range LOW). Of the 380 suburban new 5+ unit permits in 2021-2025,
295 (78%) sat in these ranges; most of the rest were in commercial or business-campus
areas with no planned housing density (built after a rezoning or as a planned
development, which the model can't see in any city)."""


def plu_zone(parcels, plu) -> tuple[pd.Series, pd.DataFrame]:
    """Zone codes from planned land use ("PLU:<id>") and a rules table: apartments by
    right in `PLU_APARTMENT_RANGES`, units capped at the planned maximum density, no
    other limits."""
    import geopandas as gpd
    z = plu.to_crs(parcels.crs)[["OBJECTID", "METC_MAXD", "geometry"]]
    hit = gpd.sjoin(parcels[["geometry"]], z, how="left", predicate="within")
    hit = hit[~hit.index.duplicated()]
    code = ("PLU:" + hit["OBJECTID"].astype("Int64").astype("string")).where(hit["OBJECTID"].notna())
    maxd = pd.to_numeric(plu["METC_MAXD"], errors="coerce")
    ok = plu["HSGDEN_RNG"].astype("string").str.strip().str.upper().isin(PLU_APARTMENT_RANGES)
    rules = pd.DataFrame({
        "zone_code": "PLU:" + plu["OBJECTID"].astype(int).astype(str),
        "multifamily_allowed": np.where(ok, "by-right", "no"),
        "max_density_du_per_acre": maxd.where(ok & (maxd > 0)),
    })
    return code.reindex(parcels.index), rules


def city_zone(parcels, layer, rules: pd.DataFrame, prefix: str) -> tuple[pd.Series, pd.DataFrame]:
    """Zone codes from a city's own zoning map (`layer` with `zone_code`) and its rules
    table, prefixed with `prefix` so codes from different cities can't collide."""
    import geopandas as gpd
    hit = gpd.sjoin(parcels[["geometry"]], layer[["zone_code", "geometry"]].to_crs(parcels.crs),
                    how="left", predicate="within")
    hit = hit[~hit.index.duplicated()]
    code = (prefix + hit["zone_code"].astype("string").str.strip()).where(hit["zone_code"].notna())
    r = rules.copy()
    r["zone_code"] = prefix + r["zone_code"].astype(str).str.strip()
    return code.reindex(parcels.index), r


CO_LAYER = {"003": 0, "019": 1, "037": 2, "053": 3, "123": 4, "139": 5, "163": 6}
"""Permit-survey county code (CO_CODE) -> parcel layer id."""


def _parcel_at(year: int, layer: int, lon: float, lat: float, max_m: float) -> tuple:
    """(COUNTY_PIN, how) of the year's parcel polygon at a point: the polygon containing it
    (non-condo, then largest, where polygons are stacked), else the nearest within max_m."""
    from shapely.geometry import Point, shape
    url = POLYGONS.format(year=year, layer=layer) + "/query"
    base = {"geometry": f"{lon},{lat}", "geometryType": "esriGeometryPoint", "inSR": 4326,
            "spatialRel": "esriSpatialRelIntersects", "outFields": "COUNTY_PIN,USECLASS1,ACRES_POLY",
            "returnGeometry": "false", "f": "json"}
    feats = _get(url, base).get("features", [])
    how = "inside"
    if not feats:
        d = _get(url, {**base, "distance": max_m, "units": "esriSRUnit_Meter",
                       "returnGeometry": "true", "outSR": 26915, "f": "geojson"})
        feats = d.get("features", [])
        if not feats:
            return None, "unmatched"
        import pyproj
        x, y = pyproj.Transformer.from_crs(4326, 26915, always_xy=True).transform(lon, lat)
        p = Point(x, y)
        feats = sorted(feats, key=lambda f: shape(f["geometry"]).distance(p))
        pin = feats[0]["properties"].get("COUNTY_PIN")
        return pin, "nearest"
    attrs = [f["attributes"] for f in feats]
    attrs.sort(key=lambda a: ("CONDO" in str(a.get("USECLASS1") or "").upper(),
                              -(a.get("ACRES_POLY") or 0)))
    return attrs[0].get("COUNTY_PIN"), how


def match_permits(permits: pd.DataFrame, years=YEARS, lookback: int = 2, cache_dir=None,
                  max_m: float = 25.0, workers: int = 8) -> pd.DataFrame:
    """Each new 5+ unit permit matched to the parcel it sits on in every roll year it
    matters to: its own year (built) and the `lookback` years after (under way).
    Permits from before the first roll are matched to the first roll.

    Returns one row per (permit, roll_year): permit_key, permit_year, roll_year,
    county, COUNTY_PIN, how (inside / nearest / unmatched), UNITS, and the permit's
    flags. Cached in `cache_dir/permit_matches.parquet` (only new pairs are queried)."""
    from .permits import NEW_MULTIFAMILY
    p = permits[(permits["HOUSING_TYPE"] == NEW_MULTIFAMILY["HOUSING_TYPE"])
                & (permits["RES_PERMIT_TYPE"] == NEW_MULTIFAMILY["RES_PERMIT_TYPE"])
                & (pd.to_numeric(permits["UNITS"], errors="coerce").fillna(0) > 0)
                & permits["lon"].notna() & permits["CO_CODE"].isin(list(CO_LAYER))].copy()
    p["permit_key"] = (p["CO_CODE"].astype(str) + "|" + p["YEAR"].astype(str) + "|"
                       + p["ADDRESS"].astype(str) + "|" + p["UNITS"].astype(str) + "|"
                       + p["lon"].round(6).astype(str) + "|" + p["lat"].round(6).astype(str))
    pairs = [(k, int(t), y) for k, t in zip(p["permit_key"], p["YEAR"])
             for y in years if int(t) <= y <= int(t) + lookback]
    pairs = pd.DataFrame(pairs, columns=["permit_key", "permit_year", "roll_year"]).drop_duplicates()
    cache = Path(cache_dir) / "permit_matches.parquet" if cache_dir else None
    done = pd.read_parquet(cache) if cache and cache.exists() else pd.DataFrame(
        columns=["permit_key", "roll_year", "COUNTY_PIN", "how"])
    todo = pairs.merge(done[["permit_key", "roll_year"]], how="left", indicator=True)
    todo = todo[todo["_merge"] == "left_only"].drop(columns="_merge")
    info = p.set_index("permit_key")
    if len(todo):
        def one(row):
            r = info.loc[row.permit_key]
            if isinstance(r, pd.DataFrame):
                r = r.iloc[0]
            pin, how = _parcel_at(row.roll_year, CO_LAYER[r["CO_CODE"]], r["lon"], r["lat"], max_m)
            return {"permit_key": row.permit_key, "roll_year": row.roll_year,
                    "COUNTY_PIN": pin, "how": how}
        with ThreadPoolExecutor(workers) as ex:
            new = pd.DataFrame(list(ex.map(one, todo.itertuples(index=False))))
        done = pd.concat([done, new], ignore_index=True)
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            done.to_parquet(cache, index=False)
    out = pairs.merge(done, on=["permit_key", "roll_year"], how="left")
    keep = ["CO_CODE", "CTU_NAME", "UNITS", "PUBLIC_FUNDS", "ASSISTED", "MEMORY_CARE", "NAME"]
    out = out.merge(info[keep].reset_index().drop_duplicates("permit_key"), on="permit_key")
    out["county"] = out["CO_CODE"].map({k: COUNTIES[v] for k, v in CO_LAYER.items()})
    return out


# --- Land values for untaxed land --------------------------------------------------

IMPUTE_NEIGHBORS = 10
IMPUTE_RADIUS_M = 300.0
"""Untaxed (exempt) land usually carries no assessed land value. It gets the median land
value per square foot of its `IMPUTE_NEIGHBORS` nearest taxable parcels within
`IMPUTE_RADIUS_M`, times its own lot area. Chosen values: close enough to share a
land market, enough parcels for a stable median."""


def impute_land_values(parcels, targets: pd.Series, k: int = IMPUTE_NEIGHBORS,
                       radius_m: float = IMPUTE_RADIUS_M) -> pd.Series:
    """Imputed land value for each target parcel (NaN where it has no lot area or no
    taxable neighbor within the radius). Donors: taxable parcels with land value and a lot
    of at least 500 sq ft. Distances in the parcels' projected CRS (metres)."""
    import geopandas as gpd
    out = pd.Series(np.nan, index=parcels.index[targets.reindex(parcels.index).fillna(False)])
    if out.empty:
        return out
    lot = pd.to_numeric(parcels["lot_area_sqft"], errors="coerce")
    land = pd.to_numeric(parcels["land_value"], errors="coerce")
    donor = (~parcels["is_exempt"].fillna(False).astype(bool) & (land > 0) & (lot >= 500)).to_numpy()
    d = gpd.GeoDataFrame({"psf": (land / lot)[donor].to_numpy()},
                         geometry=parcels.geometry[donor].to_numpy(), crs=parcels.crs)
    t = gpd.GeoDataFrame({"tid": out.index}, geometry=parcels.geometry.loc[out.index].buffer(radius_m),
                         crs=parcels.crs)
    j = gpd.sjoin(t, d, how="inner", predicate="contains")
    j["dist"] = parcels.geometry.loc[j["tid"]].distance(d.geometry.loc[j["index_right"]], align=False).to_numpy()
    j = j.sort_values(["tid", "dist"]).groupby("tid").head(k)
    psf = j.groupby("tid")["psf"].median()
    out.loc[psf.index] = psf * lot.loc[psf.index]
    return out


# --- Pricing a year --------------------------------------------------------------------

def _configs(cities, by_city, by_county, metro_rate, county_of, template):
    """One config per city: the template (costs, cap rate, fees) with the city's own
    observed apartment tax rate."""
    import dataclasses
    from .config import Sourced
    out = {}
    for c in cities:
        rate = by_city.get(c)
        src = "observed apartment bills, city median"
        if rate is None or not np.isfinite(rate):
            rate = by_county.get(county_of.get(c), metro_rate)
            src = "observed apartment bills, county median"
        out[c] = dataclasses.replace(template, city=str(c), name=str(c),
                                     current_millage=Sourced(float(rate), src),
                                     class_millage={}, new_building_class=None)
    return out


def price(parcels: pd.DataFrame, configs: dict, base_costs: dict, a, assessed_to_cost: float,
          rent_factor: float) -> pd.DataFrame:
    """Each candidate's best project under today's taxes, as `lvtbuild.run` picks it:
    `roc` (its return on cost) and `model_units`. Needs `fits`, `rent_per_unit_month`
    (before the factor) and `city` on each row."""
    from .run import _price, best_option
    from .taxes import TaxSystem
    taxes = {c: TaxSystem(cfg.current_millage.value, cfg.current_millage.value * 2,
                          cfg.current_millage.value / 2) for c, cfg in configs.items()}
    rows = {}
    for i, p in parcels.iterrows():
        cfg = configs[p["city"]]
        q = p.copy()
        q["rent_per_unit_month"] = p["rent_per_unit_month"] * rent_factor
        q["tax_class"] = None
        priced = [(f, _price(q, f, 1.0, cfg, base_costs, taxes[p["city"]], a, assessed_to_cost))
                  for f in p["fits"]]
        fb, rb = best_option(priced, "baseline", a.roc_threshold)
        rows[i] = (rb.roc_baseline, fb.units)
    out = pd.DataFrame.from_dict(rows, orient="index", columns=["roc", "model_units"])
    return out.reindex(parcels.index)


def calibrate_rent(sites: pd.DataFrame, configs, base_costs, a, assessed_to_cost,
                   share: float = 0.5, bounds=(0.5, 2.0)) -> tuple[float, int]:
    """Metro rent factor at which `share` of the permitted sites (as vacant lots) clear
    the threshold: the same rule each city's run uses (`run.measure_rent_factor`).
    Returns (factor, sites used)."""
    if not len(sites):
        return 1.0, 0
    def frac(f):
        r = price(sites, configs, base_costs, a, assessed_to_cost, f)["roc"]
        return float((r >= a.roc_threshold).mean())
    lo, hi = bounds
    if frac(lo) >= share:
        return lo, len(sites)
    if frac(hi) < share:
        return hi, len(sites)
    while hi - lo > 1e-3:
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if frac(mid) >= share else (mid, hi)
    return round(hi, 3), len(sites)


def year_panel(parcels, zone_code: pd.Series, rules: pd.DataFrame, built_ids: set,
               underway_ids: set, year: int, configs: dict, base_costs: dict, a,
               zip_rents, assessed_to_cost: float, rent_factor: Optional[float] = None,
               city_rent_premium: float = 1.10, bg_rents: Optional[pd.Series] = None,
               variants: bool = False, public_land: bool = True) -> tuple[pd.DataFrame, dict]:
    """One year's observations: candidate parcels (lvtbuild.screen) not already under
    way, with `roc`, `model_units`, `vacant`, `built` (a new market-rate 5+ unit permit
    that year), `city` and the inputs behind the margin. `underway_ids`: parcels with a
    permit in the two years before, or a non-market-rate permit this year; left out.
    When `rent_factor` is None it is calibrated on that year's permitted sites.

    `variants`: also price every candidate with two other rent measures, each with its
    own calibrated factor, for checking how much noise is in the margin: `roc_flat`
    (one metro rent, no neighborhood variation) and, with `bg_rents` (median gross rent
    by block group; parcels need `block_group`), `roc_bg`. Returns (observations, facts);
    facts include why built parcels in apartment zones were not candidates.

    `public_land`: vacant exempt parcels (mostly public land, some later sold for
    development) are screened like other parcels instead of being left out, and marked
    `public_land` so the fit gives them their own term. In 2021-2025, 50 of the 54
    permits on exempt parcels in apartment zones were on vacant ones."""
    from .run import area_rents
    from .rents import parcel_rents
    from .screen import screen
    p = parcels.copy()
    p["zone_code"] = zone_code.astype("string")
    allowed = set(rules.loc[rules["multifamily_allowed"].astype(str).str.lower() == "by-right",
                            "zone_code"])
    in_roll = set(p["parcel_id"]) & built_ids
    p = p[p["zone_code"].isin(allowed) & ~p["parcel_id"].isin(underway_ids)]
    p = p[p["city"].isin(list(configs))]
    p["public_land"] = False
    p["land_imputed"] = False
    if public_land:
        pl = p["is_exempt"].fillna(False).astype(bool) & (p["improvement_value"] <= 0)
        p["public_land"] = pl
        # Untaxed land usually has no assessed land value: impute it from taxable neighbors
        # (searched in the whole roll, not just apartment zones).
        need = pl & ~(p["land_value"] > 0)
        if need.any():
            imputed = impute_land_values(parcels, need.reindex(parcels.index).fillna(False))
            got = imputed.dropna()
            p.loc[got.index, "land_value"] = got
            p.loc[got.index, "land_imputed"] = True
        p.loc[pl, "is_exempt"] = False
    # The roll values parcels as of January, before that year's permits: every parcel,
    # built or not, is priced as it stood (unlike a city run's recent projects, which
    # are seen after construction and re-run as vacant lots).
    screened = screen(p, rules, year, a)
    b = screened[screened["parcel_id"].isin(built_ids)]
    s = screened[screened["candidate"]].copy()
    city_rent = zip_rents.reference * city_rent_premium
    s["rent_per_unit_month"], _ = area_rents(s, city_rent, a, zip_rents)
    s["built"] = s["parcel_id"].isin(built_ids)
    facts = {"year": year, "parcels_in_apartment_zones": int(len(p)),
             "candidates": int(len(s)), "built_candidates": int(s["built"].sum()),
             "built_in_roll": int(len(in_roll)),
             "built_outside_apartment_zones": int(len(in_roll - set(p["parcel_id"]))),
             "built_screened_out": {str(k): int(v) for k, v in
                                    b["exclude_reason"].dropna().value_counts().items()},
             "public_land_candidates": int(s["public_land"].sum()),
             "land_imputed_candidates": int(s["land_imputed"].sum()),
             "zori_month": zip_rents.month}
    if rent_factor is None:
        rent_factor, n = calibrate_rent(s[s["built"]], configs, base_costs, a, assessed_to_cost)
        facts["rent_sites"] = n
    facts["rent_factor"] = rent_factor
    priced = price(s, configs, base_costs, a, assessed_to_cost, rent_factor)
    obs = pd.DataFrame({"parcel_id": s["parcel_id"], "city": s["city"], "year": year,
                        "roc": priced["roc"], "model_units": priced["model_units"],
                        "vacant": (s["improvement_value"] <= 0).astype(float),
                        "public_land": s["public_land"].astype(float),
                        "built": s["built"].astype(float),
                        "rent": s["rent_per_unit_month"] * rent_factor,
                        "zip_code": s.get("zip_code"), "block_group": s.get("block_group"),
                        "land_value": s["land_value"], "improvement_value": s["improvement_value"],
                        "lot_area_sqft": s["lot_area_sqft"], "existing_units": s["existing_units"]})
    if variants:
        alts = {"flat": pd.Series(city_rent, index=s.index, dtype="float64")}
        if bg_rents is not None and "block_group" in s:
            alts["bg"], _ = parcel_rents(s["block_group"], bg_rents, city_rent, a=a,
                                         bounds=a.zip_rent_index_bounds)
        for name, rent in alts.items():
            t = s.assign(rent_per_unit_month=rent)
            f, _ = calibrate_rent(t[t["built"]], configs, base_costs, a, assessed_to_cost)
            facts[f"rent_factor_{name}"] = f
            obs[f"roc_{name}"] = price(t, configs, base_costs, a, assessed_to_cost, f)["roc"]
            obs[f"rent_{name}"] = rent * f
    return obs, facts


def fit_panel(obs: pd.DataFrame, a, min_events_per_city: int = 1):
    """Poisson fit of built ~ city + year + slope x margin + the curve's site terms
    (vacant, log net units, log land $/sq ft when the panel has land value and lot
    area: `conversion.site_covariates`), errors clustered by parcel. Cities with no built parcel are dropped (their term has no
    finite estimate and they say nothing about the slope within a city).
    Returns (SlopeFit, facts)."""
    from .conversion import fit_slope, margin_points, site_covariates
    ev = obs.groupby("city")["built"].sum()
    keep_cities = ev[ev >= min_events_per_city].index
    o = obs[obs["city"].isin(keep_cities)].reset_index(drop=True)
    m = margin_points(o["roc"], a.roc_threshold, a)
    # Net new units, as the city runs apply the size term (run._net).
    units = pd.to_numeric(o["model_units"], errors="coerce")
    if "existing_units" in o:
        units = (units - pd.to_numeric(o["existing_units"], errors="coerce").fillna(0)).clip(lower=0)
    cov = site_covariates(1.0 - o["vacant"], units, o.get("land_value"), o.get("lot_area_sqft"))
    if "public_land" in o and o["public_land"].any():
        cov["public_land"] = o["public_land"].to_numpy(float)
    cities = sorted(keep_cities)
    for c in cities[1:]:
        cov[f"city:{c}"] = (o["city"] == c).to_numpy(float)
    years = sorted(o["year"].unique())
    for y in years[1:]:
        cov[f"year:{y}"] = (o["year"] == y).to_numpy(float)
    fit = fit_slope(m, np.ones(len(o)), o["built"].to_numpy(float), 1.0,
                    clusters=o["parcel_id"].to_numpy(), covariates=cov)
    facts = {"observations": int(len(o)), "parcels": int(o["parcel_id"].nunique()),
             "built": int(o["built"].sum()), "cities": len(cities), "years": [int(y) for y in years],
             "dropped_cities_no_building": int(len(ev) - len(keep_cities)),
             "dropped_observations": int(len(obs) - len(o))}
    return fit, facts


if __name__ == "__main__":
    import sys
    cache = Path(__file__).resolve().parents[1] / "data" / "cache" / "metc" / "rolls"
    for y in (int(a) for a in sys.argv[1:]) if len(sys.argv) > 1 else YEARS:
        t = time.time()
        r = fetch_roll(y, cache)
        print(y, len(r), f"{time.time() - t:.0f}s", flush=True)
    fetch_plu(cache)
    print("planned land use cached", flush=True)
