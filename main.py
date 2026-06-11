import streamlit as st

import shared.plotly_theme  # noqa: F401 — side-effect import: registers Plotly template

st.set_page_config(
    page_title="Sveriges budget i siffror",
    page_icon="🇸🇪",
    layout="wide",
)

with open("shared/styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

pg = st.navigation(
    [
        st.Page("pages/0_Hem.py", title="Hem", icon="🏠"),
        st.Page("pages/1_Staten.py", title="Staten", icon="🏛️"),
        st.Page("pages/2_Regioner.py", title="Regioner", icon="🗺️"),
        st.Page("pages/3_Kommuner.py", title="Kommuner", icon="🏘️"),
        st.Page("pages/5_Om.py", title="Om", icon="ℹ️"),
    ]
)
pg.run()
