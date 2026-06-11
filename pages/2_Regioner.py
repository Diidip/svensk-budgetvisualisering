import streamlit as st

from data.repositories import regioner
from entities.budget import Col
from features.budget_overview import render_kpis, render_overview
from features.composition_view import render_composition
from features.data_explorer import render_explorer
from features.trend_analysis import render_trends
from shared.components.page_header import render_page_header
from shared.filters import build_common_filters

render_page_header("Regioner", "SCB OE0107D – Nettokostnader per verksamhetsområde, 2007–2025")

with st.spinner("Laddar regiondata..."):
    try:
        all_df = regioner.get_regioner()
        region_map = regioner.list_regioner()
    except Exception as exc:
        st.error(f"**Datan kunde inte laddas.** Kontrollera din internetanslutning.\n\n`{exc}`")
        if st.button("🔄 Försök igen", key="retry_regioner"):
            st.cache_data.clear()
            st.rerun()
        st.stop()

st.sidebar.header("Inställningar")
top_n = st.sidebar.slider("Toppkategorier", min_value=3, max_value=20, value=10, step=1)

sorted_regions = [("00", region_map.get("00", "Riket"))] + sorted(
    [(c, n) for c, n in region_map.items() if c != "00"],
    key=lambda x: x[1],
)
region_display = {name: code for code, name in sorted_regions}
selected_name = st.sidebar.selectbox(
    "Välj region",
    options=list(region_display.keys()),
    index=0,
)
selected_code = region_display[selected_name]

df_region = all_df[all_df["RegionKod"] == selected_code].copy()
if df_region.empty:
    st.warning(f"Ingen data tillgänglig för {selected_name}.")
    st.stop()

filter_state = build_common_filters(df_region)
df_filtered = filter_state.apply(df_region)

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
    render_overview(df_year, filter_state.year, top_n, f"Region {selected_name}")
with tab2:
    render_trends(df_filtered, top_n, f"Region {selected_name}")
with tab3:
    render_composition(df_filtered, top_n, f"Region {selected_name}")
with tab4:
    render_explorer(df_filtered, filter_state.year, f"Region {selected_name}")
