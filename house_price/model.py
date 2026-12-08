"""Training, loading and prediction with conformalized quantile regression (CQR)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from .features import FEATURE_NAMES, TARGET, UNIT

MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
ALPHA = 0.2  # nominal 80% interval
LOW_Q, HIGH_Q = ALPHA / 2, 1 - ALPHA / 2


@dataclass
class Bundle:
    low: object = None
    mid: object = None
    high: object = None
    qhat: float = 0.0  # conformal widening (target units)

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        """Return dollars: columns low, price, high (monotone, low <= price <= high)."""
        X = X[FEATURE_NAMES]
        lo = self.low.predict(X) - self.qhat
        hi = self.high.predict(X) + self.qhat
        mid = self.mid.predict(X)
        lo, hi = np.minimum(lo, mid), np.maximum(hi, mid)
        return pd.DataFrame({"low": lo * UNIT, "price": mid * UNIT, "high": hi * UNIT}, index=X.index).clip(lower=0)


def _hgb(loss: str, q: float | None = None) -> HistGradientBoostingRegressor:
    kw = dict(max_iter=300, learning_rate=0.08, max_leaf_nodes=31, min_samples_leaf=30, random_state=0)
    if q is not None:
        return HistGradientBoostingRegressor(loss="quantile", quantile=q, **kw)
    return HistGradientBoostingRegressor(loss=loss, **kw)


def fit(df: pd.DataFrame, seed: int = 42):
    """Fit on 60% train, calibrate conformal margin on 20%, report metrics on untouched 20% test."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(df))
    n_tr, n_cal = int(0.6 * len(df)), int(0.2 * len(df))
    parts = {"train": idx[:n_tr], "cal": idx[n_tr:n_tr + n_cal], "test": idx[n_tr + n_cal:]}
    sub = {k: df.iloc[v] for k, v in parts.items()}
    Xtr, ytr = sub["train"][FEATURE_NAMES], sub["train"][TARGET]
    b = Bundle(low=_hgb("", LOW_Q).fit(Xtr, ytr), mid=_hgb("quantile", 0.5).fit(Xtr, ytr), high=_hgb("", HIGH_Q).fit(Xtr, ytr))
    # CQR calibration: conformity score = max(low - y, y - high)
    Xc, yc = sub["cal"][FEATURE_NAMES], sub["cal"][TARGET].to_numpy()
    scores = np.maximum(b.low.predict(Xc) - yc, yc - b.high.predict(Xc))
    n = len(scores)
    level = min(1.0, np.ceil((n + 1) * (1 - ALPHA)) / n)
    b.qhat = float(np.quantile(scores, level, method="higher"))
    return b, sub


def evaluate(b: Bundle, test: pd.DataFrame) -> dict:
    pred = b.predict(test)
    y = test[TARGET].to_numpy() * UNIT
    err = pred["price"].to_numpy() - y
    ss_res, ss_tot = float((err ** 2).sum()), float(((y - y.mean()) ** 2).sum())
    inside = (y >= pred["low"].to_numpy()) & (y <= pred["high"].to_numpy())
    return {
        "n_test": int(len(test)),
        "mae_usd": float(np.abs(err).mean()),
        "rmse_usd": float(np.sqrt((err ** 2).mean())),
        "r2": 1 - ss_res / ss_tot,
        "median_abs_pct_error": float(np.median(np.abs(err) / y)),
        "interval_nominal_coverage": 1 - ALPHA,
        "interval_empirical_coverage": float(inside.mean()),
        "interval_mean_width_usd": float((pred["high"] - pred["low"]).mean()),
        "conformal_qhat_usd": b.qhat * UNIT,
    }


def global_importance(b: Bundle, test: pd.DataFrame, n_repeats: int = 5, seed: int = 0) -> dict:
    """Permutation importance on held-out test data: increase in MAE (USD) when a feature is shuffled."""
    rng = np.random.default_rng(seed)
    X, y = test[FEATURE_NAMES], test[TARGET].to_numpy() * UNIT
    base = np.abs(b.predict(X)["price"].to_numpy() - y).mean()
    out = {}
    for f in FEATURE_NAMES:
        deltas = []
        for _ in range(n_repeats):
            Xp = X.copy()
            Xp[f] = rng.permutation(Xp[f].to_numpy())
            deltas.append(np.abs(b.predict(Xp)["price"].to_numpy() - y).mean() - base)
        out[f] = {"mean": float(np.mean(deltas)), "std": float(np.std(deltas))}
    return out


def local_effects(b: Bundle, row: pd.DataFrame, background: pd.Series) -> dict:
    """Occlusion attribution: change in predicted price when one feature is replaced by its training median."""
    base = float(b.predict(row)["price"].iloc[0])
    eff = {}
    for f in FEATURE_NAMES:
        r = row.copy()
        r[f] = background[f]
        eff[f] = base - float(b.predict(r)["price"].iloc[0])
    return eff


def save(b: Bundle, path: Path = MODEL_DIR / "house_model.joblib") -> None:
    joblib.dump(b, path, compress=3)


def load(path: Path = MODEL_DIR / "house_model.joblib") -> Bundle:
    return joblib.load(path)


def load_metrics(path: Path = MODEL_DIR / "metrics.json") -> dict:
    return json.loads(Path(path).read_text())
