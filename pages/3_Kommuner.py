import streamlit as st

from data.repositories import kommuner
from entities.budget import Col
from features.budget_overview import render_kpis, render_overview
from features.composition_view import render_composition
from features.data_explorer import render_explorer
from features.trend_analysis import render_trends
from shared.components.page_header import render_page_header
from shared.filters import build_common_filters

render_page_header("Kommuner", "SCB OE0107B – Nettokostnader per verksamhetsområde, 2011–2025")

with st.spinner("Hämtar kommunlista..."):
    try:
        kommun_map = kommuner.list_kommuner()
    except Exception as exc:
        st.error(f"**Kunde inte hämta kommunlista.**\n\n`{exc}`")
        st.stop()

st.sidebar.header("Inställningar")
top_n = st.sidebar.slider("Toppkategorier", min_value=3, max_value=20, value=10, step=1)

sorted_kommuner = [("00", kommun_map.get("00", "Riket"))] + sorted(
    [(c, n) for c, n in kommun_map.items() if c != "00"],
    key=lambda x: x[1],
)
kommun_display = {name: code for code, name in sorted_kommuner}
selected_name = st.sidebar.selectbox(
    "Välj kommun",
    options=list(kommun_display.keys()),
    index=0,
)
selected_code = kommun_display[selected_name]

with st.spinner(f"Laddar data för {selected_name}..."):
    try:
        df_all = kommuner.get_kommuner(selected_code)
    except Exception as exc:
        st.error(f"**Datan kunde inte laddas.** Kontrollera din internetanslutning.\n\n`{exc}`")
        if st.button("🔄 Försök igen", key="retry_kommuner"):
            st.cache_data.clear()
            st.rerun()
        st.stop()

filter_state = build_common_filters(df_all)
df_filtered = filter_state.apply(df_all)

if df_filtered.empty:
    st.warning("Ingen data efter valda filter.")
    st.stop()

df_year = df_filtered[df_filtered[Col.YEAR] == filter_state.year]
if df_year.empty:
    st.warning(f"Ingen data för år {filter_state.year}.")
    st.stop()

render_kpis(df_filtered, df_year, filter_state.year, f"Nettokostnad – {selected_name}")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Översikt", "Trender", "Sammansättning", "Datautforskare"])
with tab1:
    render_overview(df_year, filter_state.year, top_n, f"Kommun {selected_name}")
with tab2:
    render_trends(df_filtered, top_n, f"Kommun {selected_name}")
with tab3:
    render_composition(df_filtered, top_n, f"Kommun {selected_name}")
with tab4:
    render_explorer(df_filtered, filter_state.year, f"Kommun {selected_name}")
