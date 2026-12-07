"""Conversion curve: the yearly chance a candidate parcel gets built.

Feasibility is a gradient, not a line, and margin is not the only thing that
predicts building. In the backtests over time, vacant lots and lots that hold
bigger projects get built far more often at any margin, and both go with
higher or lower margins. A curve on margin alone mistakes their effect for
margin's (the cities' margin-only slopes disagreed mainly because of this). So
each candidate parcel gets a yearly chance of being built:

    chance = exp(level + slope x m + vacant_coef x vacant + size_coef x log(units)
                 + land_coef x log(land $/sq ft))

    m       return on cost - threshold, percentage points, clipped to
            `a.conversion_margin_bounds`
    vacant  1 if the parcel has no building
    units   net new units the model fits on the parcel today (at least 1)
    land    assessed land value per square foot of lot: how sought-after the
            location is. Free rent data can't tell one block from the next, so
            without this term the margin counts expensive land only as a cost and
            the slope comes out near zero (cities/metro/investigation.md).

- slope: margin's own effect, holding vacancy, size and location fixed. Shared
  across cities (`a.conversion_slope`, the metro-wide fit, lvtbuild.metro), blended with a city's
  own estimate when its config has one (`blend_slope`), then scaled by the
  responsiveness slider. The reform changes margins, not vacancy or size, so the
  headline depends on this term.
- vacant_coef, size_coef, land_coef: shared (`a.conversion_vacant`,
  `a.conversion_log_size`, `a.conversion_log_land_psf`). They decide which parcels
  carry the city's building, not how much the reform adds; the land term is held at
  today's land value in both runs (a trait of the location, not a price the reform sets).
- level: set so today's chances, times each parcel's units, add up to the units the
  city actually builds per year (`level_for`). A uniform error in rents, costs or
  cap rate moves every margin alike, which the level absorbs.

Headline, before the evidence cap:

    extra units per year = sum over candidates of
        units under the reform x chance(m under the reform) - units today x chance(m today)

The curve is fitted per parcel (was it built?), with project-clustered errors, so a
single very large lot can't dominate it; the headline is still in units.
"""

import math
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd

from .assumptions import DEFAULT, Assumptions

COVARIATES = ("vacant", "log_size", "log_land_psf")
MIN_LOT_SQFT_FOR_PSF = 100.0
"""Lots smaller than this (slivers, stacked condo records) are treated as this size when
computing land value per square foot."""


@dataclass(frozen=True)
class SlopeFit:
    """Poisson fit of parcels built on margin and site terms (see `fit_slope`)."""
    slope: float          # per percentage point of margin
    se: float
    level: float
    parcels: int
    built_parcels: int
    built_units: float
    model_units: float
    covariates: dict = field(default_factory=dict)   # name -> {"coef", "se"}


def margin_points(roc, threshold: float, a: Assumptions = DEFAULT):
    """Return on cost minus threshold, in percentage points, clipped."""
    lo, hi = a.conversion_margin_bounds
    m = (pd.to_numeric(pd.Series(roc), errors="coerce").to_numpy(dtype="float64") - threshold) * 100
    return np.clip(m, lo, hi)


def log_land_psf(land_value, lot_area_sqft) -> np.ndarray:
    """log of land value per square foot of lot (lots under `MIN_LOT_SQFT_FOR_PSF` count
    as that size; at least $0.50 a foot). Parcels missing either take the median of
    the rest, so a gap neither raises nor lowers their chance."""
    land = pd.to_numeric(pd.Series(land_value), errors="coerce").to_numpy("float64")
    lot = pd.to_numeric(pd.Series(lot_area_sqft), errors="coerce").to_numpy("float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        v = np.log(np.maximum(land / np.maximum(lot, MIN_LOT_SQFT_FOR_PSF), 0.5))
    ok = np.isfinite(v)
    return np.where(ok, v, np.median(v[ok]) if ok.any() else 0.0)


def site_covariates(improvement_value, model_units, land_value=None, lot_area_sqft=None) -> dict:
    """The curve's site terms: vacant (no building), log of net model units (at least 1)
    and, given land value and lot area, log land value per square foot."""
    imp = pd.to_numeric(pd.Series(improvement_value), errors="coerce").fillna(0).to_numpy("float64")
    u = pd.to_numeric(pd.Series(model_units), errors="coerce").fillna(0).to_numpy("float64")
    out = {"vacant": (imp <= 0).astype("float64"), "log_size": np.log(np.maximum(u, 1.0))}
    if land_value is not None and lot_area_sqft is not None:
        out["log_land_psf"] = log_land_psf(land_value, lot_area_sqft)
    return out


def site_offset(covariates: dict, a: Assumptions = DEFAULT) -> np.ndarray:
    """vacant_coef x vacant + size_coef x log(units) + land_coef x log(land $/sq ft),
    from the shared coefficients (the land term only when it was computed)."""
    off = a.conversion_vacant * covariates["vacant"] + a.conversion_log_size * covariates["log_size"]
    if "log_land_psf" in covariates:
        off = off + a.conversion_log_land_psf * covariates["log_land_psf"]
    return off


def fit_slope(margin_pts, model_units, built_units, years: float, clusters=None,
              covariates: Optional[dict] = None, iterations: int = 100) -> Optional[SlopeFit]:
    """Maximum-likelihood fit of built ~ Poisson(exposure x exp(level + slope x m + covariates)),
    exposure = model_units x years. For the per-parcel curve pass model_units = 1 and
    built = 1 for built parcels. Margins should already be clipped. Returns None when
    fewer than two parcels were built, every parcel has the same margin, or the fit
    doesn't converge. A covariate with the same value on every built parcel is
    dropped (it can't be estimated) and left out of `covariates` in the result.

    `clusters`: one label per parcel; parcels sharing a label (one project built
    across several lots) count as a single event in the standard error. Default:
    every parcel on its own.
    `covariates`: name -> array, extra terms fitted alongside margin."""
    m = np.asarray(margin_pts, dtype="float64")
    e = np.asarray(model_units, dtype="float64") * years
    y = np.nan_to_num(np.asarray(built_units, dtype="float64"))
    cov_names = list(covariates or {})
    C = (np.column_stack([np.asarray(covariates[k], dtype="float64") for k in cov_names])
         if cov_names else np.empty((len(m), 0)))
    keep = np.isfinite(m) & (e > 0) & np.all(np.isfinite(C), axis=1)
    g = (np.arange(len(m)) if clusters is None
         else pd.factorize(pd.Series(list(clusters), dtype="object"))[0])
    m, e, y, g, C = m[keep], e[keep], y[keep], g[keep], C[keep]
    if (y > 0).sum() < 2 or np.ptp(m) == 0:
        return None
    # A term with one value across every built parcel (e.g. all were vacant) has no
    # finite estimate: drop it and fit the rest.
    varies = [j for j in range(C.shape[1]) if np.ptp(C[y > 0, j]) > 0 and np.ptp(C[:, j]) > 0]
    cov_names, C = [cov_names[j] for j in varies], C[:, varies]
    X = np.column_stack([np.ones_like(m), m, C])
    theta = np.zeros(X.shape[1])
    theta[0] = math.log(y.sum() / e.sum())
    log_e = np.log(e)

    def loglik(t):
        eta = log_e + X @ t
        with np.errstate(over="ignore"):
            return float((y * eta - np.exp(eta)).sum())

    try:
        ll = loglik(theta)
        for _ in range(iterations):
            mu = e * np.exp(X @ theta)
            grad = X.T @ (y - mu)
            info = (X * mu[:, None]).T @ X
            step = np.linalg.solve(info, grad)
            # Newton steps can overshoot with many terms and rare events; halve the
            # step until the likelihood improves (it always does for a small enough step).
            for _ in range(40):
                new = loglik(theta + step)
                if np.isfinite(new) and new >= ll - 1e-9:
                    break
                step = step / 2
            theta, ll = theta + step, new
            if np.abs(step).max() < 1e-10:
                break
        else:
            return None  # did not converge
    except (np.linalg.LinAlgError, OverflowError, FloatingPointError):
        return None
    if not np.all(np.isfinite(theta)):
        return None
    mu = e * np.exp(X @ theta)
    # Robust (sandwich) covariance, clustered by project: a building spread over
    # several lots is one event, not several.
    bread = np.linalg.inv((X * mu[:, None]).T @ X)
    scores = pd.DataFrame(X * (y - mu)[:, None]).groupby(g).sum().to_numpy()
    cov = bread @ (scores.T @ scores) @ bread
    se = np.sqrt(np.diag(cov))
    return SlopeFit(slope=float(theta[1]), se=float(se[1]), level=float(theta[0]),
                    parcels=int(len(m)), built_parcels=int((y > 0).sum()),
                    built_units=float(y.sum()), model_units=float(e.sum() / years),
                    covariates={k: {"coef": float(theta[2 + i]), "se": float(se[2 + i])}
                                for i, k in enumerate(cov_names)})


def blend_slope(shared: float, own: Optional[float] = None, own_se: Optional[float] = None,
                between_city_sd: float = DEFAULT.conversion_slope_between_city_sd
                ) -> tuple[float, float]:
    """(slope, weight on the city's own estimate). Precision-weighted: the city's own
    slope gets weight sd^2 / (sd^2 + se^2), where sd is how much true slopes vary
    between cities. A precise own estimate dominates; a noisy one barely moves it."""
    if own is None or own_se is None or not math.isfinite(own_se):
        return shared, 0.0
    w = between_city_sd ** 2 / (between_city_sd ** 2 + own_se ** 2)
    return w * own + (1 - w) * shared, w


def blended_se(shared_se: float, weight_own: float,
               between_city_sd: float = DEFAULT.conversion_slope_between_city_sd) -> float:
    """Uncertainty in one city's slope. Cities' true slopes spread around the shared
    slope with sd tau, so a city without its own estimate is uncertain by
    sqrt(tau^2 + se_shared^2). With its own estimate (weight w), the spread shrinks to
    (1 - w) x tau^2 (= w x own se^2), plus the shared slope's (1 - w)^2 x se^2."""
    w = weight_own
    return math.sqrt((1 - w) * between_city_sd ** 2 + (1 - w) ** 2 * shared_se ** 2)


def level_for(units, margin_pts, slope: float, built_per_year: float,
              offset=0.0) -> Optional[float]:
    """Level at which sum(units x exp(level + slope x m + offset)) equals units built per year."""
    u = np.nan_to_num(np.asarray(units, dtype="float64"))
    m = np.asarray(margin_pts, dtype="float64")
    total = float((u * np.exp(slope * np.nan_to_num(m) + offset)).sum())
    if not built_per_year or built_per_year <= 0 or total <= 0:
        return None
    return math.log(built_per_year / total)


def rate(margin_pts, level: float, slope: float, offset=0.0) -> np.ndarray:
    """Yearly chance of being built."""
    return np.exp(level + slope * np.asarray(margin_pts, dtype="float64") + offset)


@dataclass(frozen=True)
class PooledSlope:
    slope: float
    se: float
    between_city_sd: float   # estimated spread of true slopes across cities
    cities: int


def pool_slopes(slopes, ses) -> PooledSlope:
    """Random-effects pooling (DerSimonian-Laird) of city estimates into a shared one.

    Each city is weighted by 1 / (se^2 + tau^2), where tau^2 is the between-city
    variance estimated from how much the cities disagree beyond their own noise.
    With one city, tau can't be estimated and is reported as 0."""
    b = np.asarray(slopes, dtype="float64")
    v = np.asarray(ses, dtype="float64") ** 2
    w = 1 / v
    k = len(b)
    fixed = float((w * b).sum() / w.sum())
    q = float((w * (b - fixed) ** 2).sum())
    denom = float(w.sum() - (w ** 2).sum() / w.sum())
    tau2 = max(0.0, (q - (k - 1)) / denom) if k > 1 and denom > 0 else 0.0
    ws = 1 / (v + tau2)
    return PooledSlope(slope=float((ws * b).sum() / ws.sum()), se=float(math.sqrt(1 / ws.sum())),
                       between_city_sd=math.sqrt(tau2), cities=k)


def pool_from_time_tests(root=None) -> tuple[dict, dict, dict]:
    """Pool the fits in cities/*/outputs/time_test/time_test.json: the slope and each
    site term, each by random effects. Tests whose city rezoned substantially after
    the start year while using today's rules are left out (TimeTest.zoning_changed).
    Returns ({"slope": PooledSlope, "vacant": ...}, fits used, {city: reason left out})."""
    import json
    from pathlib import Path
    from .zoning import REPO_ROOT
    found, left_out = {}, {}
    for p in sorted(Path(root or REPO_ROOT / "cities").glob("*/outputs/time_test/time_test.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        city, fit = p.parts[-4], d["q3"].get("slope_fit")
        if not fit:
            left_out[city] = (f"no slope fit ({d['q3'].get('built_projects_on_candidates')} "
                              "projects on candidate parcels)")
        elif d.get("zoning_changed_since_start"):
            left_out[city] = "zoning changed after the start year: " + d["zoning_changed_since_start"]
        else:
            found[city] = fit
    if not found:
        raise ValueError("no time tests with a slope fit")
    pooled = {"slope": pool_slopes([f["slope"] for f in found.values()],
                                   [f["se"] for f in found.values()])}
    for name in COVARIATES:
        have = [f["covariates"][name] for f in found.values() if name in f.get("covariates", {})]
        if have:
            pooled[name] = pool_slopes([h["coef"] for h in have], [h["se"] for h in have])
    return pooled, found, left_out


if __name__ == "__main__":
    pooled, found, left_out = pool_from_time_tests()
    for city, why in left_out.items():
        print(f"{city}: left out, {why}")
    for city, f in found.items():
        terms = ", ".join(f"{k} {v['coef']:.2f} ({v['se']:.2f})" for k, v in f.get("covariates", {}).items())
        print(f"{city}: slope {f['slope']:.3f} (se {f['se']:.3f}, {f['built_parcels']} built parcels); {terms}")
    for name, p in pooled.items():
        print(f"pooled {name}: {p.slope:.3f} (se {p.se:.3f}), between-city sd "
              f"{p.between_city_sd:.3f}, {p.cities} cities")
