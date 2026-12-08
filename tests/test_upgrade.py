import pandas as pd
import pytest

from house_price import comps, inflation, monitor
from house_price import model as M
from house_price.features import FEATURE_NAMES
from tests.test_app import run_page


def test_inflation_factor_from_fhfa_file():
    adj = inflation.load_adjustment()
    assert 2.0 < adj.factor < 10.0 and adj.base_label == "1990 Q2"
    assert inflation.to_today(100_000.0, adj) == pytest.approx(100_000 * adj.factor)


def test_inflation_missing_base_raises(tmp_path):
    p = tmp_path / "h.csv"
    p.write_text("state,year,quarter,index_nsa\nCA,2000,1,100\n")
    with pytest.raises(ValueError):
        inflation.load_adjustment.__wrapped__(p)


def test_monitor_row_and_batch():
    rng = M.load_metrics()["training_ranges"]
    X = pd.read_csv(M.MODEL_DIR / "sample_test.csv")[FEATURE_NAMES].head(4).copy()
    assert monitor.row_warnings(X.iloc[0], rng) == []
    X.loc[X.index[1], "MedInc"] = 99.0
    assert any("MedInc" in w for w in monitor.row_warnings(X.iloc[1], rng))
    assert monitor.flag_rows(X, rng).tolist() == [False, True, False, False]
    rep = monitor.batch_report(X, rng)
    assert rep.loc[0, "feature"] == "MedInc" and rep.loc[0, "rows_outside"] == 1


def test_comps_nearest_finds_itself():
    ref = comps.load_reference()
    row = ref.iloc[123][FEATURE_NAMES]
    out = comps.nearest(row, ref, k=3)
    assert len(out) == 3 and out.loc[0, "distance"] == 0
    assert out.loc[0, "actual_value_1990_usd"] == pytest.approx(ref.iloc[123]["MedHouseVal"] * 100_000)


def test_estimate_page_today_dollars_comps_and_warning():
    at = run_page("page_estimate")
    at.number_input(key="in_MedInc").set_value(8.0)
    at.button[0].click().run()
    assert not at.exception
    assert not at.warning
    price = float(at.metric[0].value.replace("$", "").replace(",", ""))
    at.toggle[0].set_value(False).run()
    price90 = float(at.metric[0].value.replace("$", "").replace(",", ""))
    assert price == pytest.approx(price90 * inflation.load_adjustment().factor, rel=1e-3)
    assert any("Comparable" in s.value for s in at.subheader)
