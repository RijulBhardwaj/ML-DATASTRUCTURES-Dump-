"""Retrain the model from the public California housing data and write models/*.

Usage: python scripts/train.py
Downloads the dataset via scikit-learn (cached locally). Deterministic (seed 42).
"""
from __future__ import annotations

import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import joblib  # noqa: E401
import numpy
import pandas
import sklearn
from sklearn.datasets import fetch_california_housing

import house_price  # noqa: F401  (sets thread env before sklearn)
from house_price import model as M
from house_price.features import FEATURE_NAMES, TARGET


def main() -> None:
    df = fetch_california_housing(as_frame=True).frame
    b, parts = M.fit(df)
    test = parts["test"]
    metrics = M.evaluate(b, test)
    metrics["n_train"], metrics["n_calibration"] = len(parts["train"]), len(parts["cal"])
    metrics["permutation_importance_mae_usd"] = M.global_importance(b, test)
    metrics["train_medians"] = parts["train"][FEATURE_NAMES].median().to_dict()
    metrics["target_range_usd"] = [float(df[TARGET].min() * M.UNIT), float(df[TARGET].max() * M.UNIT)]
    metrics["data_source"] = "sklearn.datasets.fetch_california_housing (1990 US census block groups, n=20640)"
    M.save(b)
    parts["train"][FEATURE_NAMES + [TARGET]].to_csv(ROOT / "models" / "reference.csv.gz", index=False)
    metrics["training_ranges"] = {f: {"min": float(df[f].min()), "max": float(df[f].max())} for f in FEATURE_NAMES}
    (ROOT / "models" / "metrics.json").write_text(json.dumps(metrics, indent=2))
    test.head(500).to_csv(ROOT / "models" / "sample_test.csv", index=False)
    versions = {"python": platform.python_version(), "scikit-learn": sklearn.__version__, "numpy": numpy.__version__,
                "pandas": pandas.__version__, "joblib": joblib.__version__}
    (ROOT / "models" / "VERSIONS.txt").write_text(
        "Model artifact was trained with these versions; load with the same scikit-learn.\n"
        + "\n".join(f"{k}=={v}" for k, v in versions.items()) + "\n")
    print(json.dumps({k: v for k, v in metrics.items() if not isinstance(v, dict)}, indent=2))


if __name__ == "__main__":
    main()
