import pandas as pd
from streamlit.testing.v1 import AppTest

from house_price import model as M


def run_page(fn_name: str) -> AppTest:
    src = f"import sys\nsys.path.insert(0, r'{M.MODEL_DIR.parent}')\nfrom house_price.ui import {fn_name}\n{fn_name}()\n"
    at = AppTest.from_string(src, default_timeout=60)
    return at.run()


def test_entry_point_boots():
    at = AppTest.from_file(str(M.MODEL_DIR.parent / "streamlit_app.py"), default_timeout=60).run()
    assert not at.exception


def test_estimate_page_after_submit():
    at = run_page("page_estimate")
    assert not at.exception
    at.number_input(key="in_MedInc").set_value(8.0)
    at.button[0].click().run()
    assert not at.exception
    assert at.metric[0].label == "Estimated price"
    price = float(at.metric[0].value.replace("$", "").replace(",", ""))
    assert 50_000 < price < 4_000_000


def test_batch_page_loads_and_explains():
    at = run_page("page_batch")
    assert not at.exception
    assert any("MedInc" in m.value for m in at.markdown)


def test_batch_scoring_logic_roundtrip():
    from house_price.features import validate_frame
    df = pd.read_csv(M.MODEL_DIR / "sample_test.csv").head(10)
    out = M.load().predict(validate_frame(df))
    assert len(out) == 10 and out["price"].notna().all()


def test_model_card_page_shows_real_metrics():
    at = run_page("page_card")
    assert not at.exception
    m = M.load_metrics()
    vals = {x.label: x.value for x in at.metric}
    assert vals["R²"] == f"{m['r2']:.3f}"
    assert vals["MAE"] == f"${m['mae_usd']:,.0f}"
