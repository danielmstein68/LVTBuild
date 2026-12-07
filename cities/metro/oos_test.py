"""Out-of-sample test of the conversion curve: fit on early years, predict later ones.

Uses the metro panel written by fit_slope.py (outputs/panel.parquet). The curve is
fitted on the training years and used to predict, parcel by parcel, which candidate
parcels got a new market-rate 5+ unit permit in the test years. Each test year's level
is set so predicted permits add up to that year's actual count, the way the city runs
set the level to a pace: the test is about where building lands, not how much.

Two curves are compared:
- full: margin + vacant + log net units + log land $/sq ft + city terms
- no margin: the same without margin

If the full curve doesn't predict the test years better than the no-margin curve, the
margin's effect (and with it the reform's) has no out-of-sample support in this data.

Scores, on test parcel-years in cities with building in the training years:
- log-likelihood (Poisson) difference, full - no margin, with a 90% interval from
  resampling parcels;
- share of actual permits on the top 10% / 20% of parcels by predicted chance;
- predicted vs actual permits by margin band and by area.

    python oos_test.py                       train 2021-2023, test 2024-2025
    python oos_test.py --train 2021 2022 --test 2023 2024 2025
"""

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from lvtbuild.assumptions import DEFAULT  # noqa: E402
from lvtbuild.conversion import fit_slope, margin_points, site_covariates  # noqa: E402

CORE = {"Minneapolis": "Minneapolis", "Saint Paul": "St. Paul"}
BANDS = [-100, -2, -1, 0, 1, 100]


def design(p: pd.DataFrame, cities: list, threshold: float):
    """Margin, site terms and city terms for a panel slice."""
    m = margin_points(p["roc"], threshold, DEFAULT)
    units = (pd.to_numeric(p["model_units"]) - pd.to_numeric(p["existing_units"], errors="coerce")
             .fillna(0)).clip(lower=0)
    cov = site_covariates(1.0 - p["vacant"], units, p["land_value"], p["lot_area_sqft"])
    if "public_land" in p and p["public_land"].any():
        cov["public_land"] = p["public_land"].to_numpy(float)
    for c in cities[1:]:
        cov[f"city:{c}"] = (p["city"] == c).to_numpy(float)
    return m, cov


def fit(train, cities, threshold, with_margin, years):
    m, cov = design(train, cities, threshold)
    for y in years[1:]:
        cov[f"year:{y}"] = (train["year"] == y).to_numpy(float)
    if not with_margin:
        # No margin: the land term takes the margin's slot in the fit (same model).
        m = cov.pop("log_land_psf")
    return fit_slope(m, np.ones(len(train)), train["built"].to_numpy(float), 1.0,
                     clusters=train["parcel_id"].to_numpy(), covariates=cov)


def predict(f, test, cities, threshold, with_margin):
    """Chance per test parcel-year, level re-set per year so predictions add up to the
    year's actual permits."""
    m, cov = design(test, cities, threshold)
    if not with_margin:
        m = cov.pop("log_land_psf")
    eta = np.full(len(test), f.level) + f.slope * m
    for k, v in f.covariates.items():
        if k in cov:
            eta = eta + v["coef"] * cov[k]
    out = np.exp(eta)
    for y in test["year"].unique():
        sel = (test["year"] == y).to_numpy()
        out[sel] *= test.loc[sel, "built"].sum() / out[sel].sum()
    return out


def loglik(y, mu):
    return y * np.log(np.maximum(mu, 1e-300)) - mu


def capture(y, mu, share):
    k = max(1, int(round(share * len(mu))))
    top = np.argsort(-mu)[:k]
    return float(y[top].sum() / y.sum())


def main(train_years, test_years, boots=300):
    warnings.simplefilter("ignore")
    fitj = json.loads((HERE / "outputs" / "slope_fit.json").read_text())
    thr = fitj["threshold"]
    panel = pd.read_parquet(HERE / "outputs" / "panel.parquet")
    train = panel[panel["year"].isin(train_years)].reset_index(drop=True)
    test = panel[panel["year"].isin(test_years)].reset_index(drop=True)
    ev = train.groupby("city")["built"].sum()
    cities = sorted(ev[ev > 0].index)
    train = train[train["city"].isin(cities)].reset_index(drop=True)
    lost = test[~test["city"].isin(cities)]
    test = test[test["city"].isin(cities)].reset_index(drop=True)

    full = fit(train, cities, thr, True, sorted(train_years))
    nomg = fit(train, cities, thr, False, sorted(train_years))
    y = test["built"].to_numpy(float)
    mu_f = predict(full, test, cities, thr, True)
    mu_0 = predict(nomg, test, cities, thr, False)

    ll_f, ll_0 = loglik(y, mu_f), loglik(y, mu_0)
    # Resample parcels (all their test years together) for intervals.
    rng = np.random.default_rng(42)
    groups = pd.factorize(test["parcel_id"])[0]
    idx_by = pd.Series(np.arange(len(test))).groupby(groups).apply(np.array).to_list()
    d_ll, d_cap = [], []
    for _ in range(boots):
        pick = np.concatenate([idx_by[i] for i in rng.integers(0, len(idx_by), len(idx_by))])
        d_ll.append(float((ll_f[pick] - ll_0[pick]).sum()))
        if y[pick].sum() > 0:
            d_cap.append(capture(y[pick], mu_f[pick], 0.1) - capture(y[pick], mu_0[pick], 0.1))
    m_test = margin_points(test["roc"], thr, DEFAULT)
    band = pd.cut(m_test, BANDS)
    area = test["city"].map(CORE).fillna("suburbs")
    by_band = pd.DataFrame({"band": band, "y": y, "full": mu_f, "no_margin": mu_0}) \
        .groupby("band", observed=True).agg(parcel_years=("y", "size"), actual=("y", "sum"),
                                            full=("full", "sum"), no_margin=("no_margin", "sum"))
    by_area = pd.DataFrame({"area": area, "y": y, "full": mu_f, "no_margin": mu_0}) \
        .groupby("area").agg(parcel_years=("y", "size"), actual=("y", "sum"),
                             full=("full", "sum"), no_margin=("no_margin", "sum"))
    res = {
        "train_years": list(train_years), "test_years": list(test_years),
        "train": {"parcel_years": len(train), "built": int(train["built"].sum()),
                  "cities": len(cities)},
        "test": {"parcel_years": len(test), "built": int(y.sum()),
                 "built_in_cities_without_training_building": int(lost["built"].sum())},
        "slope_train": {"slope": full.slope, "se": full.se},
        "loglik_full_minus_no_margin": float(ll_f.sum() - ll_0.sum()),
        "loglik_diff_90pct": [float(np.percentile(d_ll, 5)), float(np.percentile(d_ll, 95))],
        "top10_capture": {"full": capture(y, mu_f, .1), "no_margin": capture(y, mu_0, .1)},
        "top20_capture": {"full": capture(y, mu_f, .2), "no_margin": capture(y, mu_0, .2)},
        "top10_capture_diff_90pct": [float(np.percentile(d_cap, 5)), float(np.percentile(d_cap, 95))],
        "by_margin_band": by_band.round(2).reset_index().astype({"band": str}).to_dict("records"),
        "by_area": by_area.round(2).reset_index().to_dict("records"),
    }
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", type=int, nargs="+", default=[2021, 2022, 2023])
    ap.add_argument("--test", type=int, nargs="+", default=[2024, 2025])
    args = ap.parse_args()
    r = main(args.train, args.test)
    name = f"oos_{min(args.train)}-{max(args.train)}_to_{min(args.test)}-{max(args.test)}.json"
    (HERE / "outputs" / name).write_text(json.dumps(r, indent=1, default=str))
    print(json.dumps(r, indent=1, default=str))
