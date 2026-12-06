"""Convert 1990 dollars to current dollars using the FHFA all-transactions House Price Index (California).

FHFA HPI data is a US-government work (public domain). The series in data/fhfa_ca_hpi.csv was downloaded from
https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv (state = CA, not seasonally adjusted).
The factor is a STATE-LEVEL appreciation ratio; it ignores differences between California regions.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

HPI_PATH = Path(__file__).resolve().parent.parent / "data" / "fhfa_ca_hpi.csv"
BASE_YEAR, BASE_QUARTER = 1990, 2  # the census was taken April 1990


@dataclass(frozen=True)
class Adjustment:
    factor: float
    base_label: str
    latest_label: str


@lru_cache(maxsize=1)
def load_adjustment(path: Path = HPI_PATH) -> Adjustment:
    df = pd.read_csv(path)
    df = df.sort_values(["year", "quarter"]).reset_index(drop=True)
    base = df[(df.year == BASE_YEAR) & (df.quarter == BASE_QUARTER)]
    if base.empty:
        raise ValueError("HPI file has no 1990 Q2 observation")
    last = df.iloc[-1]
    return Adjustment(
        factor=float(last.index_nsa / base.index_nsa.iloc[0]),
        base_label=f"{BASE_YEAR} Q{BASE_QUARTER}",
        latest_label=f"{int(last.year)} Q{int(last.quarter)}",
    )


def to_today(usd_1990, adj: Adjustment | None = None):
    """Scale 1990 dollars (scalar, Series or DataFrame) to current dollars."""
    return usd_1990 * (adj or load_adjustment()).factor
