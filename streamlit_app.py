"""House Price Estimator - Streamlit entry point."""
import streamlit as st

from house_price.ui import page_batch, page_card, page_estimate

st.set_page_config(page_title="House price estimator", layout="wide")

pg = st.navigation([
    st.Page(page_estimate, title="Estimate", default=True),
    st.Page(page_batch, title="Batch CSV"),
    st.Page(page_card, title="Model card"),
])
pg.run()
