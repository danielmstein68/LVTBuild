"""Fit the conversion-curve slope on the whole seven-county metro, 2021-2025.

Shared logic is in `lvtbuild.metro`; this script supplies what is specific to
places: each city's own zoning maps and rules by year, and the template inputs
(costs, cap rate) taken from the Minneapolis config.

Zoning by year:
- Minneapolis: rolls 2021-2023 use the 2021 rules (cities/minneapolis/zoning/as_of_2021)
  on the archived primary map (2023-06-30, before the new code) and the 2021-01-05
  built form map; rolls 2024-2025 use today's rules and combined map.
- St. Paul: rolls 2021-2023 use the 2021 rules on the 2021-02-19 map; 2024-2025
  today's (Ord 23-43, H1/H2, took effect 2023-11-26).
- Every other city: Met Council planned land use (lvtbuild.metro.plu_zone).

Inputs held at the template (Minneapolis config): hard costs (its cost_file, the 2024
Minneapolis study in 2026 dollars, for every city), cap rate and threshold. Fees: the Met Council SAC only ($2,485 a unit), since park
dedication varies by city. Assessed-to-cost: 0.48, between the two cities' measured
ratios (0.49 Minneapolis, 0.47 St. Paul). Each city's tax rate on a new apartment is
its own median observed apartment bill per $1,000 in that year's roll.

    python fit_slope.py            (from cities/metro; takes a while: five rolls)
    python fit_slope.py --refit    (fit the saved panel again)
"""

import dataclasses
import json
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cities" / "minneapolis"))

from lvtbuild import metro  # noqa: E402
from lvtbuild.assumptions import DEFAULT  # noqa: E402
from lvtbuild.config import Sourced, load_config  # noqa: E402
from lvtbuild.inputs import costs_for  # noqa: E402
from lvtbuild.permits import fetch_permits  # noqa: E402
from lvtbuild.rents import fetch_zip_rents  # noqa: E402
from lvtbuild.run import assumptions_for  # noqa: E402
from lvtbuild.zoning import load_rules  # noqa: E402

CACHE = ROOT / "data" / "cache" / "metc"
ROLLS = CACHE / "rolls"
OUT = HERE / "outputs"
REZONED_FROM = 2024           # both cities' new rules apply to rolls from this year
SAC = 2_485.0
ASSESSED_TO_COST = 0.48
METRO_FIPS = ("27003", "27019", "27037", "27053", "27123", "27139", "27163")
ACS_FILE = ROOT / "cities" / "minneapolis" / "data" / "acs" / "acsdt5y2024-b25064.dat"
BG_SHAPES = ROOT / "cities" / "minneapolis" / "data" / "acs" / "tl_2024_27_bg.zip"
CITY_NAMES = {"minneapolis": ("Minneapolis",), "st_paul": ("St. Paul", "Saint Paul")}


def mpls_zone(parcels, year):
    if year >= REZONED_FROM:
        import build_zoning
        layer = build_zoning.combined_layer()
        return metro.city_zone(parcels, layer, load_rules("minneapolis"), "minneapolis|")
    import build_zoning_2021
    codes = build_zoning_2021.zone_codes(
        gpd.GeoDataFrame(geometry=parcels.geometry, crs=parcels.crs),
        pd.Series(pd.NA, index=parcels.index, dtype="string"))["zone_code"]
    rules = load_rules("minneapolis", as_of=2021).copy()
    rules["zone_code"] = "minneapolis|" + rules["zone_code"].astype(str)
    return ("minneapolis|" + codes).where(codes.notna()), rules


def stp_zone(parcels, year):
    f = "stpaul_zoning.gpq" if year >= REZONED_FROM else "stpaul_zoning_2021.gpq"
    layer = gpd.read_parquet(ROOT / "cities" / "st_paul" / "data" / f)
    layer["zone_code"] = layer["Zoning"].astype("string").str.strip()
    rules = load_rules("st_paul") if year >= REZONED_FROM else load_rules("st_paul", as_of=2021)
    return metro.city_zone(parcels, layer, rules, "st_paul|")


def zone(parcels, plu, year):
    city = parcels["city"].astype(str)
    is_mpls = city.isin(CITY_NAMES["minneapolis"])
    is_stp = city.isin(CITY_NAMES["st_paul"])
    code, rules = metro.plu_zone(parcels, plu)
    code = code.where(~(is_mpls | is_stp))
    tables = [rules]
    for mask, fn in ((is_mpls, mpls_zone), (is_stp, stp_zone)):
        c, r = fn(parcels[mask], year)
        code.loc[c.index] = c
        tables.append(r)
    return code, pd.concat(tables, ignore_index=True)


def block_groups():
    """ACS 2020-2024 median gross rent by block group for the seven counties, and the
    block-group shapes: a second rent measure, independent of Zillow's listings."""
    from lvtbuild.rents import parse_summary_file
    rents = pd.concat([parse_summary_file(ACS_FILE, f) for f in METRO_FIPS])
    shapes = gpd.read_file(f"zip://{BG_SHAPES}")[["GEOID", "geometry"]].to_crs(26915)
    shapes = shapes[shapes["GEOID"].str[:5].isin(METRO_FIPS)]
    return rents, shapes


def market_rate(m: pd.DataFrame, latest: pd.DataFrame) -> pd.Series:
    """Permits that are market-rate: no public funds, mostly not assisted living or
    memory care, and not on a parcel the latest roll classes as income-restricted."""
    care = pd.to_numeric(m["ASSISTED"], errors="coerce").fillna(0) + \
        pd.to_numeric(m["MEMORY_CARE"], errors="coerce").fillna(0)
    units = pd.to_numeric(m["UNITS"], errors="coerce")
    pub = m["PUBLIC_FUNDS"].astype("string").str.upper().eq("Y").fillna(False)
    restricted = m["parcel_id"].isin(set(latest.loc[latest["is_subsidized"].fillna(False).astype(bool),
                                                    "parcel_id"]))
    return ~(pub | (care >= 0.5 * units) | restricted)


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    years = metro.YEARS
    permits = fetch_permits(CACHE)
    matches = metro.match_permits(permits, years, lookback=2, cache_dir=CACHE)
    matches["parcel_id"] = matches["county"] + ":" + matches["COUNTY_PIN"].astype("string").str.strip()
    latest = metro.standardize_roll(metro.fetch_roll(max(years), ROLLS), max(years))
    matches["market"] = market_rate(matches, latest)
    del latest
    plu = metro.fetch_plu(ROLLS)

    template = load_config("minneapolis")
    template = dataclasses.replace(template, fees_per_unit=Sourced(SAC, "Met Council SAC 2026"))
    a = assumptions_for(template)
    costs = costs_for(template)
    bg_rents, bg_shapes = block_groups()

    panels, facts = [], []
    for y in years:
        parcels = metro.standardize_roll(metro.fetch_roll(y, ROLLS), y)
        zip_rents = fetch_zip_rents(month=f"{y - 1}-12-31").for_city(parcels)
        by_city, by_county, metro_rate = metro.apartment_rates(parcels)
        county_of = parcels.groupby("city")["county"].agg(lambda s: s.mode().iloc[0]).to_dict()
        configs = metro._configs(parcels["city"].dropna().unique(), by_city, by_county,
                                 metro_rate, county_of, template)
        j = gpd.sjoin(parcels[["geometry"]], bg_shapes, how="left", predicate="within")
        parcels["block_group"] = j[~j.index.duplicated()]["GEOID"].reindex(parcels.index).astype("string")
        code, rules = zone(parcels, plu, y)
        m = matches[matches["roll_year"] == y]
        now = m["permit_year"] == y
        built = set(m.loc[now & m["market"], "parcel_id"].dropna())
        underway = set(m.loc[(~now) | ~m["market"], "parcel_id"].dropna()) - built
        obs, f = metro.year_panel(parcels, code, rules, built, underway, y, configs, costs, a,
                                  zip_rents, ASSESSED_TO_COST, bg_rents=bg_rents, variants=True)
        f.update({"permits_this_year": int(now.sum()), "market_rate_permits": int((now & m["market"]).sum()),
                  "unmatched_permits": int((now & (m["how"] == "unmatched")).sum()),
                  "metro_apartment_tax_rate": metro_rate, "seconds": round(time.time() - t0)})
        print(json.dumps(f), flush=True)
        panels.append(obs)
        facts.append(f)
        del parcels

    panel = pd.concat(panels, ignore_index=True)
    panel.to_parquet(OUT / "panel.parquet", index=False)
    write_fit(panel, a, facts)


def write_fit(panel, a, facts):
    fit, ff = metro.fit_panel(panel, a)
    result = {"fit": dataclasses.asdict(fit) if fit else None, "panel": ff, "years": facts,
              "threshold": a.roc_threshold, "assessed_to_cost": ASSESSED_TO_COST}
    (OUT / "slope_fit.json").write_text(json.dumps(result, indent=1, default=str))
    if fit:
        print(f"slope {fit.slope:.3f} (se {fit.se:.3f}); vacant {fit.covariates.get('vacant')}; "
              f"log_size {fit.covariates.get('log_size')}", flush=True)
    print(json.dumps(ff), flush=True)


def refit():
    """Fit the saved panel again (after a change to the fit, not to pricing)."""
    template = dataclasses.replace(load_config("minneapolis"),
                                   fees_per_unit=Sourced(SAC, "Met Council SAC 2026"))
    prev = json.loads((OUT / "slope_fit.json").read_text())
    write_fit(pd.read_parquet(OUT / "panel.parquet"), assumptions_for(template), prev["years"])


if __name__ == "__main__":
    refit() if "--refit" in sys.argv else main()
