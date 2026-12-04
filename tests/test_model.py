import numpy as np
import pandas as pd
import pytest

from house_price import model as M
from house_price.features import FEATURE_NAMES, validate_frame


@pytest.fixture(scope="module")
def bundle():
    return M.load()


@pytest.fixture(scope="module")
def sample():
    return pd.read_csv(M.MODEL_DIR / "sample_test.csv")


def test_predict_shape_and_order(bundle, sample):
    p = bundle.predict(sample)
    assert list(p.columns) == ["low", "price", "high"] and len(p) == len(sample)
    assert (p["low"] <= p["price"]).all() and (p["price"] <= p["high"]).all()
    assert (p >= 0).all().all()


def test_metrics_file_is_consistent(bundle, sample):
    m = M.load_metrics()
    assert 0.7 < m["r2"] < 0.95 and m["mae_usd"] > 0
    assert abs(m["interval_empirical_coverage"] - 0.8) < 0.03
    assert set(m["permutation_importance_mae_usd"]) == set(FEATURE_NAMES)


def test_fit_small_and_conformal_coverage():
    rng = np.random.default_rng(0)
    n = 3000
    df = pd.DataFrame(rng.normal(size=(n, 8)), columns=FEATURE_NAMES)
    df["MedHouseVal"] = 2 + df["MedInc"] + rng.normal(scale=0.5, size=n)
    b, parts = M.fit(df)
    cov = M.evaluate(b, parts["test"])["interval_empirical_coverage"]
    assert 0.72 < cov < 0.88


def test_income_increases_price(bundle):
    base = pd.read_csv(M.MODEL_DIR / "sample_test.csv").iloc[[0]].copy()
    lo, hi = base.copy(), base.copy()
    lo["MedInc"], hi["MedInc"] = 1.5, 9.0
    assert bundle.predict(hi)["price"].iloc[0] > bundle.predict(lo)["price"].iloc[0]


def test_local_effects_keys(bundle, sample):
    med = sample[FEATURE_NAMES].median()
    eff = M.local_effects(bundle, sample.iloc[[0]], med)
    assert set(eff) == set(FEATURE_NAMES)


def test_validate_frame_errors():
    with pytest.raises(ValueError, match="Missing required"):
        validate_frame(pd.DataFrame({"MedInc": [1]}))
    df = pd.DataFrame([[1] * 8, ["x"] + [1] * 7], columns=FEATURE_NAMES)
    with pytest.raises(ValueError, match="non-numeric"):
        validate_frame(df)
