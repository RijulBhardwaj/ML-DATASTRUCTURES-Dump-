"""House Price Estimator - Streamlit entry point."""
import streamlit as st

from house_price.ui import page_batch, page_card, page_estimate

st.set_page_config(page_title="House Price Estimator", page_icon="🏠", layout="wide")

pg = st.navigation([
    st.Page(page_estimate, title="Estimate", icon="🏠", default=True),
    st.Page(page_batch, title="Batch CSV", icon="📄"),
    st.Page(page_card, title="Model card", icon="📊"),
])
pg.run()
