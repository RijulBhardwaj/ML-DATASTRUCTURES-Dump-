"""Input monitoring: flag inputs outside the training range (where the model extrapolates)."""
from __future__ import annotations

import pandas as pd

from .features import FEATURE_NAMES


def row_warnings(row: pd.Series, ranges: dict) -> list[str]:
    """Return a message per feature of one row that falls outside the training [min, max]."""
    out = []
    for f in FEATURE_NAMES:
        lo, hi = ranges[f]["min"], ranges[f]["max"]
        if not lo <= row[f] <= hi:
            out.append(f"{f}={row[f]:g} is outside the training range [{lo:g}, {hi:g}]")
    return out


def batch_report(X: pd.DataFrame, ranges: dict) -> pd.DataFrame:
    """Per-feature count/share of rows outside the training range (only features with violations)."""
    rows = []
    for f in FEATURE_NAMES:
        n = int(((X[f] < ranges[f]["min"]) | (X[f] > ranges[f]["max"])).sum())
        if n:
            rows.append({"feature": f, "rows_outside": n, "share": n / len(X)})
    return pd.DataFrame(rows, columns=["feature", "rows_outside", "share"])


def flag_rows(X: pd.DataFrame, ranges: dict) -> pd.Series:
    mask = pd.Series(False, index=X.index)
    for f in FEATURE_NAMES:
        mask |= (X[f] < ranges[f]["min"]) | (X[f] > ranges[f]["max"])
    return mask
