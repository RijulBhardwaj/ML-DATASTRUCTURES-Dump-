"""Streamlit page renderers (UI only; logic is in model.py)."""
from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from . import comps, monitor
from . import inflation as INF
from . import model as M
from .features import FEATURE_NAMES, FEATURES, validate_frame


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
        adj = INF.load_adjustment()
        today = st.toggle(f"Show in today's dollars (x{adj.factor:.2f}, FHFA California HPI, "
                          f"{adj.base_label} to {adj.latest_label})", value=True)
        mult = adj.factor if today else 1.0
        unit_lbl = f"{adj.latest_label} dollars" if today else "1990 dollars"
        pred = get_model().predict(row).iloc[0] * mult
        for w in monitor.row_warnings(row.iloc[0], get_metrics()["training_ranges"]):
            st.warning(f"Out-of-range input: {w}. The estimate is an extrapolation.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Estimated price", usd(pred["price"]))
        c2.metric("Low (10th pct, calibrated)", usd(pred["low"]))
        c3.metric("High (90th pct, calibrated)", usd(pred["high"]))
        st.caption("Range: conformalized quantile regression; about 80% of held-out block groups fell inside "
                   f"their range ({get_metrics()['interval_empirical_coverage']:.1%} measured). Values in {unit_lbl}. "
                   "Today's-dollar figures multiply the 1990 model output by one statewide HPI ratio; they are "
                   "NOT a model of today's market and ignore regional differences in appreciation.")
        st.subheader("Why this estimate")
        eff = M.local_effects(get_model(), row, pd.Series(get_metrics()["train_medians"]))
        edf = pd.DataFrame({"feature": list(eff), "effect_usd": [v * mult for v in eff.values()]})
        edf["direction"] = ["raises" if v >= 0 else "lowers" for v in edf["effect_usd"]]
        st.altair_chart(
            alt.Chart(edf).mark_bar().encode(
                x=alt.X("effect_usd:Q", title=f"Effect on estimate ({unit_lbl})"),
                y=alt.Y("feature:N", sort="-x", title=None),
                color=alt.Color("direction:N", legend=None,
                                scale=alt.Scale(domain=["raises", "lowers"], range=["#2a9d8f", "#d1495b"])),
                tooltip=["feature", alt.Tooltip("effect_usd:Q", format=",.0f")]),
            width="stretch")
        st.caption("Each bar is how much the estimate changes versus replacing that one feature with the training "
                   "median (occlusion; positive = pushes the price up). Effects need not sum to the total.")
        st.subheader("Estimate with interval")
        idf = pd.DataFrame({"low": [pred["low"]], "price": [pred["price"]], "high": [pred["high"]], "y": ["estimate"]})
        base = alt.Chart(idf).encode(y=alt.Y("y:N", title=None, axis=None))
        st.altair_chart(
            base.mark_rule(size=8, color="#8da9c4").encode(x=alt.X("low:Q", title=f"Price ({unit_lbl})"), x2="high:Q")
            + base.mark_point(size=250, filled=True, color="#1d3557").encode(x="price:Q"),
            width="stretch")
        st.subheader("Comparable block groups")
        cmp_df = comps.nearest(row.iloc[0]).copy()
        cmp_df["actual_value_1990_usd"] *= mult
        cmp_df = cmp_df.rename(columns={"actual_value_1990_usd": f"actual median value ({unit_lbl})"})
        st.dataframe(cmp_df.round(2), hide_index=True)
        st.caption("The 5 most similar block groups in the training data (location and income weighted most): "
                   "real 1990 census medians, shown for sanity-checking the estimate. They are not recent sales.")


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
    pred = M.Bundle.predict(get_model(), X)
    adj = INF.load_adjustment()
    out = pd.concat([df, pred.round(0).add_prefix("pred_1990_"),
                     INF.to_today(pred, adj).round(0).add_prefix("pred_today_")], axis=1)
    flags = monitor.flag_rows(X, get_metrics()["training_ranges"])
    out["outside_training_range"] = flags.to_numpy()
    st.success(f"Scored {len(out):,} rows. Columns `pred_today_*` use x{adj.factor:.2f} "
               f"(FHFA California HPI, {adj.base_label} to {adj.latest_label}).")
    if flags.any():
        st.warning(f"{int(flags.sum()):,} of {len(out):,} rows ({flags.mean():.1%}) have inputs outside the "
                   "training range; their estimates are extrapolations (flagged in `outside_training_range`).")
        st.dataframe(monitor.batch_report(X, get_metrics()["training_ranges"]), hide_index=True)
    st.dataframe(out.head(200))
    st.download_button("Download scored CSV", out.to_csv(index=False), "scored.csv", "text/csv")
    with st.expander("Score from your own code (API snippet)"):
        st.code(API_SNIPPET, language="python")


API_SNIPPET = """import pandas as pd
from house_price import model as M, inflation as INF, monitor
from house_price.features import validate_frame

df = pd.read_csv("houses.csv")            # columns: MedInc, HouseAge, AveRooms, AveBedrms, Population, ...
X = validate_frame(df)                    # raises a clear ValueError on bad input
pred = M.load().predict(X)                # 1990 dollars: low, price, high
pred_today = INF.to_today(pred)           # today's dollars (statewide FHFA CA HPI ratio)
flag = monitor.flag_rows(X, M.load_metrics()["training_ranges"])   # inputs outside training range
pd.concat([df, pred_today.round(0), flag.rename("out_of_range")], axis=1).to_csv("scored.csv", index=False)
"""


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
- Targets are **1990** census block-group median values, capped at $500,000. "Today's dollars" is one statewide FHFA HPI ratio applied to the 1990 output, not a model of the current market; modern local prices can differ greatly.
- The unit is a block group, not an individual house. Do not use this for appraisal, lending or any real decision.
- Only California; inputs outside the training range extrapolate poorly.
- Errors are larger for expensive areas; the interval is marginal (average) coverage, not guaranteed per segment.
- The original `house_trained_model.pkl` in this repo could not be reused: it was saved with scikit-learn 1.4.2
  and ships without its training data, features names or code, so it cannot be validated or reproduced.
""")


