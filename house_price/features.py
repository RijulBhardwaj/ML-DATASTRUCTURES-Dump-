"""Feature schema for the California housing block-group model."""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Feature:
    name: str
    label: str
    help: str
    lo: float
    hi: float
    default: float
    step: float


# Bounds are the observed range in the training data (rounded outward).
FEATURES: list[Feature] = [
    Feature("MedInc", "Median income (x $10,000)", "Median household income of the block group.", 0.5, 15.0, 3.5, 0.1),
    Feature("HouseAge", "Median house age (years)", "Median age of houses in the block group.", 1, 52, 29, 1),
    Feature("AveRooms", "Average rooms per household", "Average number of rooms per household.", 1.0, 20.0, 5.4, 0.1),
    Feature("AveBedrms", "Average bedrooms per household", "Average number of bedrooms per household.", 0.5, 5.0, 1.1, 0.05),
    Feature("Population", "Block group population", "People living in the block group.", 3, 35000, 1166, 10),
    Feature("AveOccup", "Average occupants per household", "Average household size.", 0.7, 10.0, 2.8, 0.1),
    Feature("Latitude", "Latitude", "California only (32.5 to 42.0).", 32.5, 42.0, 34.2, 0.01),
    Feature("Longitude", "Longitude", "California only (-124.4 to -114.3).", -124.4, -114.3, -118.5, 0.01),
]
FEATURE_NAMES = [f.name for f in FEATURES]
TARGET = "MedHouseVal"
UNIT = 100_000  # target is in units of $100,000 (1990 dollars)


def validate_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Return df restricted to the model columns in order, raising a clear error if any are missing or non-numeric."""
    missing = [c for c in FEATURE_NAMES if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}")
    out = df[FEATURE_NAMES].apply(pd.to_numeric, errors="coerce")
    bad = out.isna().any(axis=1)
    if bad.any():
        rows = (out.index[bad][:5] + 2).tolist()
        raise ValueError(f"{int(bad.sum())} row(s) have missing/non-numeric values (first CSV lines: {rows})")
    return out
