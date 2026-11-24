"""Rent by neighborhood.

The city config sets one rent for a new ~800 sq ft unit. Rents vary across a
city, and rent largely decides where projects pencil, so each parcel's rent is
scaled by its block group's median gross rent relative to the city:

    rent = city new-build rent x clip(block-group median / reference median, bounds)

The reference is the median of the city's block-group medians unless given.
Parcels with no block group, or a block group with no ACS estimate, get the
city rent. `rent_source` records which.
"""

import math
from typing import Optional

import pandas as pd

from .assumptions import DEFAULT, Assumptions

ACS_MEDIAN_GROSS_RENT = "B25064_001E"


def parcel_rents(
    block_groups: pd.Series,
    bg_rents: pd.Series,
    city_new_rent: float,
    reference_rent: Optional[float] = None,
    a: Assumptions = DEFAULT,
) -> tuple[pd.Series, pd.Series]:
    """Rent per unit per month for each parcel, and where it came from.

    `block_groups`: each parcel's 12-digit block-group GEOID.
    `bg_rents`: median gross rent indexed by block-group GEOID.
    """
    rents = pd.to_numeric(bg_rents, errors="coerce")
    rents = rents[rents > 0]
    rents.index = rents.index.astype(str).str.strip()
    if reference_rent is None:
        reference_rent = float(rents.median()) if len(rents) else math.nan
    if not reference_rent or math.isnan(reference_rent):
        same = pd.Series(city_new_rent, index=block_groups.index, dtype="float64")
        return same, pd.Series("city", index=block_groups.index, dtype="string")

    lo, hi = a.rent_index_bounds
    index = (rents / reference_rent).clip(lo, hi)
    keys = block_groups.astype("string").str.strip()
    matched = keys.map(index)
    rent = (city_new_rent * matched).fillna(city_new_rent).astype("float64")
    source = pd.Series("block_group", index=block_groups.index, dtype="string")
    source[matched.isna()] = "city"
    return rent, source


SUMMARY_FILE_URL = ("https://www2.census.gov/programs-surveys/acs/summary_file/{year}/"
                    "table-based-SF/data/5YRData/acsdt5y{year}-b25064.dat")


def fetch_block_group_rents(state_county_fips: str, year: int, cache_dir=None) -> pd.Series:
    """ACS 5-year median gross rent by block group (12-digit GEOID index).

    Tries LVTShift's Census API helper first (needs a valid CENSUS_API_KEY); if
    that fails, reads the ACS table-based summary file, a national 17 MB file
    that needs no key, cached in `cache_dir` (default `data/cache/`; a city notebook
    can pass its own `data/` folder). Missing estimates are NaN.
    """
    try:
        from .lvtshift import use_lvtshift
        use_lvtshift()
        from lvt.census_utils import get_census_data
        df = get_census_data(
            state_county_fips, year=year,
            extra_variables=[ACS_MEDIAN_GROSS_RENT],
            column_aliases={ACS_MEDIAN_GROSS_RENT: "median_gross_rent"},
        )
        return df.set_index("std_geoid")["median_gross_rent"]
    except Exception:
        return block_group_rents_from_summary_file(state_county_fips, year, cache_dir)


def block_group_rents_from_summary_file(state_county_fips: str, year: int,
                                        cache_dir=None) -> pd.Series:
    from pathlib import Path
    from .zoning import REPO_ROOT
    folder = Path(cache_dir) if cache_dir else REPO_ROOT / "data" / "cache"
    cache = folder / f"acsdt5y{year}-b25064.dat"
    if not cache.exists():
        import requests
        cache.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(SUMMARY_FILE_URL.format(year=year), timeout=600)
        r.raise_for_status()
        cache.write_bytes(r.content)
    return parse_summary_file(cache, state_county_fips)


def parse_summary_file(path, state_county_fips: str) -> pd.Series:
    """Block-group rows (GEO_ID 1500000US + 12 digits) for one county."""
    df = pd.read_csv(path, sep="|", dtype=str, usecols=["GEO_ID", "B25064_E001"])
    prefix = "1500000US" + state_county_fips
    df = df[df["GEO_ID"].str.startswith(prefix)]
    rent = pd.to_numeric(df["B25064_E001"], errors="coerce")
    rent = rent.where(rent > 0)
    rent.index = df["GEO_ID"].str[len("1500000US"):]
    rent.name = "median_gross_rent"
    return rent
