"""Rent by neighborhood.

The city config sets one rent for a new ~800 sq ft unit. Rents vary across a
city, and rent largely decides where projects pencil, so each parcel's rent is
scaled by its neighborhood's rent relative to the city:

    rent = city new-build rent x clip(area rent / reference rent, bounds)

Preferred: Zillow's rent index (ZORI) by ZIP code (`fetch_zip_rents`). ZORI is
built from asking rents on listed units, so it tracks what a new building
competes with. The reference is the city's average ZIP ZORI, weighted by the
homes on each parcel, so the city as a whole keeps the config rent.

Older path: ACS median gross rent by block group (`fetch_block_group_rents`).
Medians of the whole existing stock are a weak signal for new buildings (in the
backtest, no clip worked: 1.25 left four cities with nothing feasible, 1.5 let
high-rent areas drive the result), so use it only where Zillow has no ZIP data.

Parcels with no area or no estimate get the city rent; `rent_source` records which.
"""

import math
from dataclasses import dataclass, replace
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
    bounds: Optional[tuple[float, float]] = None,
    source_name: str = "block_group",
) -> tuple[pd.Series, pd.Series]:
    """Rent per unit per month for each parcel, and where it came from.

    `block_groups`: each parcel's area key (block-group GEOID, or ZIP).
    `bg_rents`: area rent indexed by the same key.
    `bounds`: defaults to `a.rent_index_bounds` (the block-group bounds).
    """
    rents = pd.to_numeric(bg_rents, errors="coerce")
    rents = rents[rents > 0]
    rents.index = rents.index.astype(str).str.strip()
    if reference_rent is None:
        reference_rent = float(rents.median()) if len(rents) else math.nan
    if not reference_rent or math.isnan(reference_rent):
        same = pd.Series(city_new_rent, index=block_groups.index, dtype="float64")
        return same, pd.Series("city", index=block_groups.index, dtype="string")

    lo, hi = bounds or a.rent_index_bounds
    index = (rents / reference_rent).clip(lo, hi)
    keys = block_groups.astype("string").str.strip()
    matched = keys.map(index)
    rent = (city_new_rent * matched).fillna(city_new_rent).astype("float64")
    source = pd.Series(source_name, index=block_groups.index, dtype="string")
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


# --- Zillow ZORI by ZIP code -------------------------------------------------

ZORI_ZIP_URL = ("https://files.zillowstatic.com/research/public_csvs/zori/"
                "Zip_zori_uc_sfrcondomfr_sm_month.csv")
"""Zillow Observed Rent Index, all homes, smoothed, by ZIP (free, monthly)."""

ZCTA_TRACT_URL = ("https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/"
                  "tab20_zcta520_tract20_natl.txt")
"""Census 2020 ZCTA-to-tract relationship file (land area of each overlap)."""


@dataclass(frozen=True)
class ZipRents:
    rents: pd.Series        # ZORI by 5-digit ZIP, one month
    month: str              # the ZORI column used, e.g. "2026-10-31"
    tract_zip: pd.Series    # 11-digit tract GEOID -> ZIP with the most land in it
    reference: Optional[float] = None  # city average ZORI; set by `for_city`

    def parcel_zips(self, parcels: pd.DataFrame) -> pd.Series:
        """Each parcel's ZIP: its own `zip_code` if the data has one, else the ZIP
        that covers most of its census tract (from `block_group`)."""
        z = pd.Series(pd.NA, index=parcels.index, dtype="string")
        if "zip_code" in parcels:
            own = parcels["zip_code"].astype("string").str.strip().str[:5]
            z = own.where(own.str.fullmatch(r"\d{5}").fillna(False).astype(bool))
        if "block_group" in parcels:
            tract = parcels["block_group"].astype("string").str.strip().str[:11]
            z = z.fillna(tract.map(self.tract_zip).astype("string"))
        return z

    def for_city(self, parcels: pd.DataFrame) -> "ZipRents":
        """Fix the reference to the whole city's average ZORI, weighted by homes
        on each parcel (each parcel counts once if none has a unit count).
        Call on the whole city before running a subset, as the backtest does."""
        return replace(self, reference=zip_reference(
            self.parcel_zips(parcels), self.rents, parcels.get("existing_units")))


def zip_reference(zips: pd.Series, zip_rents: pd.Series,
                  units: Optional[pd.Series] = None) -> float:
    r = zips.map(zip_rents).astype("float64")
    w = (pd.to_numeric(units, errors="coerce").fillna(0).clip(lower=0).astype("float64")
         if units is not None else pd.Series(0.0, index=zips.index))
    has = r.notna()
    if not has.any():
        return math.nan
    if (w[has] > 0).any():
        return float((r[has] * w[has]).sum() / w[has].sum())
    return float(r[has].mean())


def parse_zori(path, month: Optional[str] = None) -> tuple[pd.Series, str]:
    """ZORI for one month (default: the latest column) by 5-digit ZIP."""
    df = pd.read_csv(path, dtype={"RegionName": str})
    months = [c for c in df.columns if c[:2] in ("19", "20") and c[4:5] == "-"]
    month = month or months[-1]
    s = pd.to_numeric(df[month], errors="coerce")
    s.index = df["RegionName"].str.zfill(5)
    s = s[s > 0]
    s.name = "zori"
    return s, month


def parse_tract_zip(path) -> pd.Series:
    """Tract -> the ZCTA with the most land area in it (ties: lowest ZIP)."""
    df = pd.read_csv(path, sep="|", dtype=str, encoding="utf-8-sig",
                     usecols=["GEOID_ZCTA5_20", "GEOID_TRACT_20", "AREALAND_PART"])
    df = df.dropna(subset=["GEOID_ZCTA5_20", "GEOID_TRACT_20"]).copy()
    df["area"] = pd.to_numeric(df["AREALAND_PART"], errors="coerce").fillna(0)
    df = df.sort_values(["GEOID_TRACT_20", "area", "GEOID_ZCTA5_20"],
                        ascending=[True, False, True])
    top = df.drop_duplicates("GEOID_TRACT_20")
    return pd.Series(top["GEOID_ZCTA5_20"].to_numpy(), index=top["GEOID_TRACT_20"].to_numpy(),
                     name="zip")


def fetch_zip_rents(cache_dir=None, month: Optional[str] = None) -> ZipRents:
    """Download (once) and read Zillow ZIP ZORI and the Census tract-to-ZIP file.

    Both are cached in `cache_dir` (default `data/cache/`); a city notebook passes
    its own `data/` folder so a re-run reads the same files and gives the same
    numbers. Delete the cached ZORI file to move to a newer month, or pin `month`.
    """
    from pathlib import Path
    from .zoning import REPO_ROOT
    folder = Path(cache_dir) if cache_dir else REPO_ROOT / "data" / "cache"
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for url in (ZORI_ZIP_URL, ZCTA_TRACT_URL):
        f = folder / url.rsplit("/", 1)[1]
        if not f.exists():
            import requests
            r = requests.get(url, timeout=600)
            r.raise_for_status()
            f.write_bytes(r.content)
        paths[url] = f
    rents, month = parse_zori(paths[ZORI_ZIP_URL], month)
    return ZipRents(rents, month, parse_tract_zip(paths[ZCTA_TRACT_URL]))
