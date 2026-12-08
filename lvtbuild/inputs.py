"""National base hard costs by construction type.

`data/defaults/base_costs.csv` ships the free default; a city config can point
`cost_file` at a local file with the same columns (e.g. data/twin_cities/base_costs.csv),
and a user with licensed cost data (e.g. RSMeans) supplies their own the same way.
"""

from pathlib import Path

import pandas as pd

from .prototypes import PROTOTYPES
from .zoning import REPO_ROOT

DEFAULT_COSTS = REPO_ROOT / "data" / "defaults" / "base_costs.csv"
COLUMNS = ("construction", "base_psf", "source", "year")


def load_base_costs(path: Path = DEFAULT_COSTS) -> dict[str, float]:
    """Construction type -> base hard cost per gross sq ft."""
    df = pd.read_csv(path)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{path}: missing columns {missing}")
    if df["source"].isna().any() or (df["source"].astype(str).str.strip() == "").any():
        raise ValueError(f"{path}: every cost needs a source")
    costs = dict(zip(df["construction"].astype(str).str.strip(), df["base_psf"].astype(float)))
    needed = {p.construction for p in PROTOTYPES}
    if needed - set(costs):
        raise ValueError(f"{path}: no cost for {sorted(needed - set(costs))}")
    return costs


def costs_for(config) -> dict[str, float]:
    """The city's hard costs: its `cost_file` if set, else the national defaults."""
    return load_base_costs(REPO_ROOT / config.cost_file) if config.cost_file else load_base_costs()
