"""St. Joseph County property record cards (PRCs): year built and unit counts.

The county's Parcel_Civic layer carries YEAR_BUILT for homes only; commercial-class
parcels (class 4xx, which includes apartments) show 0. Their year built and
dwelling-unit counts are on the public PRC PDFs that Parcel_Civic links in its
PARCPRC field (https://engageblob.blob.core.windows.net/stjoseph/pdf/2026/<parcel>.pdf).

`fetch(urls)` downloads each PDF once into data/prc/ (cached). `parse(path)` reads
the text with pypdf and returns, per parcel:

- year_built: YearBuilt of the improvement with the largest value in the
  "Summary of Improvements" tables (the main building, not paving or fencing)
- year_built_max / year_built_min: newest and oldest building-type improvement
- units_card: sum of "# of Units" over the C/I building pages (blank on many cards)
- pre_use: the predominant use(s) of the C/I buildings, e.g. "Apartment"
- n_buildings: number of C/I building pages
"""

import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

PRC_DIR = Path(__file__).parent / "data" / "prc"

# "1: Riverside North Building 3 2 Brick C 1975 1975 51 A 0.93 11,792 sqft $1,262,575 77% $290,390 0% 100% 1.000 1.000 0.00 100.00 0.00 $290,400"
SUMMARY_ROW = re.compile(
    r"^\s*\d+:\s+(?P<desc>.*?)\s(?P<yb>1[89]\d\d|20[0-3]\d)\s(?P<eff>1[89]\d\d|20[0-3]\d)\s(?P<age>\d+)\s.*\$(?P<val>[\d,]+)\s*$"
)
NON_BUILDING = re.compile(r"paving|fenc|asphalt|canopy|lighting|yard|lt pole|light pole|sign|wall|tank|shed|pole bldg", re.I)


def fetch(urls: pd.Series, workers: int = 8) -> None:
    """Download PRC PDFs not already cached. `urls` is indexed by any key; files are
    named after the URL's last path part."""
    PRC_DIR.mkdir(parents=True, exist_ok=True)
    todo = [u for u in urls.dropna().unique() if not (PRC_DIR / u.rsplit("/", 1)[-1]).exists()]

    def get(u):
        try:
            r = requests.get(u, timeout=60)
            if r.status_code == 200 and r.content[:4] == b"%PDF":
                (PRC_DIR / u.rsplit("/", 1)[-1]).write_bytes(r.content)
        except requests.RequestException:
            pass

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(get, todo))


def parse(path: Path) -> dict:
    import pypdf
    try:
        text = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(str(path)).pages)
    except Exception:
        return {"prc_ok": False}
    rows = []
    for line in text.splitlines():
        m = SUMMARY_ROW.match(line)
        if m:
            rows.append((m["desc"], int(m["yb"]), int(m["val"].replace(",", ""))))
    bldg = [r for r in rows if not NON_BUILDING.search(r[0])] or rows
    units = [int(u) for u in re.findall(r"# of Units (\d+)", text)]
    uses = re.findall(r"Pre\. Use ([A-Za-z /&-]+?)\s*\n", text)
    out = {"prc_ok": True, "n_buildings": len(units),
           "units_card": sum(units) if units else None,
           "pre_use": "; ".join(sorted(set(u.strip() for u in uses))) or None}
    if bldg:
        main = max(bldg, key=lambda r: r[2])
        out.update(year_built=main[1], year_built_max=max(r[1] for r in bldg),
                   year_built_min=min(r[1] for r in bldg))
    return out


def parse_all(urls: pd.Series) -> pd.DataFrame:
    """One row per entry of `urls` (same index), parsed from the cached PDFs."""
    recs = {}
    for idx, u in urls.dropna().items():
        f = PRC_DIR / u.rsplit("/", 1)[-1]
        recs[idx] = parse(f) if f.exists() else {"prc_ok": False}
    return pd.DataFrame.from_dict(recs, orient="index")
