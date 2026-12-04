"""Streamlit page renderers (UI only; logic is in model.py)."""
from __future__ import annotations


import pandas as pd
import streamlit as st

from . import model as M
from .features import FEATURES, FEATURE_NAMES, UNIT, validate_frame

@st.cache_resource
def get_model() -> M.Bundle:
    return M.load()


@st.cache_data
def get_metrics() -> dict:
    return M.load_metrics()


def usd(x: float) -> str:
    return f"${x:,.0f}"


def page_estimate() -> None:
    st.title("🏠 House Price Estimator")
    st.caption("Estimates the median house value of a California census block group (1990 data) "
               "with an 80% prediction interval. See the Model card for what this does and does not mean.")
    vals = {}
    cols = st.columns(2)
    with st.form("estimate"):
        for i, f in enumerate(FEATURES):
            with cols[i % 2]:
                step = f.step
                vals[f.name] = st.number_input(f.label, float(f.lo), float(f.hi), float(f.default), float(step),
                                               help=f.help, key=f"in_{f.name}")
        go = st.form_submit_button("Estimate price", type="primary")
    if go or "last" in st.session_state:
        if go:
            st.session_state["last"] = vals
        row = pd.DataFrame([st.session_state["last"]])[FEATURE_NAMES]
        pred = get_model().predict(row).iloc[0]
        c1, c2, c3 = st.columns(3)
        c1.metric("Estimated price", usd(pred["price"]))
        c2.metric("Low (10th pct, calibrated)", usd(pred["low"]))
        c3.metric("High (90th pct, calibrated)", usd(pred["high"]))
        st.caption("Range: conformalized quantile regression; about 80% of held-out block groups fell inside "
                   f"their range ({get_metrics()['interval_empirical_coverage']:.1%} measured). Prices are 1990 dollars.")
        st.subheader("Why this estimate")
        eff = M.local_effects(get_model(), row, pd.Series(get_metrics()["train_medians"]))
        df = pd.DataFrame({"feature": list(eff), "effect_usd": list(eff.values())}).set_index("feature")
        st.bar_chart(df)
        st.caption("Each bar is how much the estimate changes versus replacing that one feature with the training "
                   "median (occlusion; positive = pushes the price up). Effects need not sum to the total.")


def page_batch() -> None:
    st.title("Batch scoring")
    st.write("Upload a CSV with columns: " + ", ".join(f"`{n}`" for n in FEATURE_NAMES) + ".")
    tmpl = pd.read_csv(M.MODEL_DIR / "sample_test.csv")[FEATURE_NAMES].head(5)
    st.download_button("Download example CSV", tmpl.to_csv(index=False), "example_houses.csv", "text/csv")
    up = st.file_uploader("CSV file", type="csv")
    if up is None:
        return
    try:
        df = pd.read_csv(up)
        X = validate_frame(df)
    except Exception as e:  # noqa: BLE001 - show any parse/validation problem to the user
        st.error(f"Could not score this file: {e}")
        return
    if len(X) > 50_000:
        st.error("Please upload at most 50,000 rows.")
        return
    out = pd.concat([df, M.Bundle.predict(get_model(), X).round(0).add_prefix("pred_")], axis=1)
    st.success(f"Scored {len(out):,} rows.")
    st.dataframe(out.head(200))
    st.download_button("Download scored CSV", out.to_csv(index=False), "scored.csv", "text/csv")


def page_card() -> None:
    m = get_metrics()
    st.title("Model card")
    st.markdown(f"""
**Model:** three `HistGradientBoostingRegressor` quantile models (10th, 50th, 90th percentile) with a split-conformal
margin (CQR) so intervals are calibrated. **Data:** {m['data_source']}.
**Split (random, seed 42):** {m['n_train']:,} train / {m['n_calibration']:,} calibration / {m['n_test']:,} held-out test.
All numbers below were measured on the **held-out test split**, which was never used for fitting or calibration.
""")
    a, b, c, d = st.columns(4)
    a.metric("MAE", usd(m["mae_usd"]))
    b.metric("RMSE", usd(m["rmse_usd"]))
    c.metric("R²", f"{m['r2']:.3f}")
    d.metric("Median abs % error", f"{m['median_abs_pct_error']:.1%}")
    e, f = st.columns(2)
    e.metric("80% interval coverage (measured)", f"{m['interval_empirical_coverage']:.1%}")
    f.metric("Mean interval width", usd(m["interval_mean_width_usd"]))
    st.subheader("Global feature importance (permutation, held-out test)")
    imp = pd.DataFrame(m["permutation_importance_mae_usd"]).T.sort_values("mean", ascending=False)
    st.bar_chart(imp["mean"])
    st.caption("Increase in test MAE (USD) when the feature is shuffled; mean of 5 repeats.")
    st.subheader("Limitations")
    st.markdown("""
- Targets are **1990** census block-group median values, capped at $500,000; modern prices will differ greatly.
- The unit is a block group, not an individual house. Do not use this for appraisal, lending or any real decision.
- Only California; inputs outside the training range extrapolate poorly.
- Errors are larger for expensive areas; the interval is marginal (average) coverage, not guaranteed per segment.
- The original `house_trained_model.pkl` in this repo could not be reused: it was saved with scikit-learn 1.4.2
  and ships without its training data, features names or code, so it cannot be validated or reproduced.
""")


