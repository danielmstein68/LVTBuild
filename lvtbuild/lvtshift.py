"""Bridge to an LVTShift checkout. LVTBuild only imports from it, never writes to it.

The checkout is found at `LVTSHIFT_PATH` (from the environment or `.env`),
defaulting to `../lvtshift` next to this repo.
"""

import os
import sys
from pathlib import Path

from .zoning import REPO_ROOT


def lvtshift_path() -> Path:
    try:
        from dotenv import load_dotenv
        load_dotenv(REPO_ROOT / ".env")
    except ImportError:
        pass
    raw = os.getenv("LVTSHIFT_PATH", "../lvtshift")
    p = Path(raw)
    if not p.is_absolute():
        p = (REPO_ROOT / p).resolve()
    return p


def use_lvtshift() -> Path:
    """Put LVTShift on the import path so `import lvt` works. Returns its path."""
    p = lvtshift_path()
    if not (p / "lvt" / "__init__.py").exists():
        raise FileNotFoundError(
            f"No LVTShift checkout at {p}. Clone it there or set LVTSHIFT_PATH in .env."
        )
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
    # Fall back to LVTShift's .env for keys (e.g. CENSUS_API_KEY) not set here.
    try:
        from dotenv import load_dotenv
        load_dotenv(p / ".env", override=False)
    except ImportError:
        pass
    return p


def lvtshift_city_notebook(city: str) -> Path:
    """The LVTShift notebook whose data-loading steps the city's LVTBuild notebook reuses."""
    return use_lvtshift() / "cities" / city / "model.ipynb"


def apply_style() -> None:
    """LVTShift chart style if available; silently skip otherwise."""
    try:
        use_lvtshift()
        from lvt.style import apply_lvt_style
        apply_lvt_style()
    except Exception:
        pass
