"""Comparable block groups: k nearest training block groups in a standardised feature space."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from .features import FEATURE_NAMES, TARGET, UNIT

REF_PATH = Path(__file__).resolve().parent.parent / "models" / "reference.csv.gz"
# Location matters most for "comparable"; weights multiply the standardised distance.
WEIGHTS = {"Latitude": 3.0, "Longitude": 3.0, "MedInc": 2.0}


@lru_cache(maxsize=1)
def load_reference(path: Path = REF_PATH) -> pd.DataFrame:
    return pd.read_csv(path)


def nearest(row: pd.DataFrame, ref: pd.DataFrame | None = None, k: int = 5) -> pd.DataFrame:
    """Return the k most similar reference block groups with their actual 1990 median value."""
    ref = load_reference() if ref is None else ref
    sd = ref[FEATURE_NAMES].std().replace(0, 1.0)
    w = np.array([WEIGHTS.get(f, 1.0) for f in FEATURE_NAMES])
    diff = (ref[FEATURE_NAMES].to_numpy() - row[FEATURE_NAMES].to_numpy(dtype=float)) / sd.to_numpy() * w
    dist = np.sqrt((diff ** 2).sum(axis=1))
    idx = np.argsort(dist)[:k]
    out = ref.iloc[idx][FEATURE_NAMES].copy()
    out.insert(0, "actual_value_1990_usd", ref.iloc[idx][TARGET].to_numpy() * UNIT)
    out.insert(1, "distance", dist[idx])
    return out.reset_index(drop=True)
