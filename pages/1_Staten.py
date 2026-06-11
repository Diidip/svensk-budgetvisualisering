import streamlit as st

from data.repositories import staten
from entities.budget import Col, EXPENSE_SUMMARY_ROWS
from features.balance_view import render_balance
from features.budget_overview import render_kpis, render_overview
from features.composition_view import render_composition
from features.data_explorer import render_explorer
from features.trend_analysis import render_trends
from shared.components.page_header import render_page_header
from shared.components.raw_data_viewer import render_raw_data
from shared.filters import build_common_filters, build_expense_filters

DATASET_OPTIONS = ["Utgifter", "Inkomster", "Budgetbalans"]

render_page_header("Staten", "Statskontoret – Årsutfall för utgifter och inkomster")

with st.spinner("Laddar och bearbetar data..."):
    try:
        expense_df = staten.get_expenses()
        income_df = staten.get_income()
    except Exception as exc:
        st.error(
            f"**Datan kunde inte laddas.** Kontrollera din internetanslutning och försök igen.\n\n"
            f"Teknisk information: `{exc}`"
        )
        if st.button("🔄 Försök igen", key="retry_load"):
            st.cache_data.clear()
            st.rerun()
        st.stop()

st.sidebar.header("Inställningar")
dataset_type = st.sidebar.selectbox("Datamängd", DATASET_OPTIONS, index=0)
top_n = st.sidebar.slider("Toppkategorier", min_value=5, max_value=40, value=15, step=1)

if dataset_type == "Budgetbalans":
    common_years = sorted(set(expense_df[Col.YEAR]).intersection(set(income_df[Col.YEAR])))
    if not common_years:
        st.error("Inga gemensamma år mellan inkomst- och utgiftsdata.")
        st.stop()
    selected_year = st.sidebar.selectbox("År", options=common_years, index=len(common_years) - 1)
    render_balance(expense_df, income_df, selected_year)
    st.divider()
    raw_exp, exp_files = staten.get_expenses_raw()
    raw_inc, inc_files = staten.get_income_raw()
    tab_r1, tab_r2 = st.tabs(["Rådata utgifter", "Rådata inkomster"])
    with tab_r1:
        render_raw_data(raw_exp, exp_files, "Utgifter")
    with tab_r2:
        render_raw_data(raw_inc, inc_files, "Inkomster")
    st.stop()

if dataset_type == "Utgifter":
    expense_filter = build_expense_filters()
    df_all = (
        expense_df
        if expense_filter.include_summary_rows
        else expense_df[~expense_df[Col.MAJOR].isin(EXPENSE_SUMMARY_ROWS)]
    )
    raw_df, source_files = staten.get_expenses_raw()
else:
    df_all = income_df
    raw_df, source_files = staten.get_income_raw()

filter_state = build_common_filters(df_all)
df_filtered = filter_state.apply(df_all)

if df_filtered.empty:
    st.warning("Ingen data efter valda filter.")
    st.stop()

df_year = df_filtered[df_filtered[Col.YEAR] == filter_state.year]
if df_year.empty:
    st.warning(f"Ingen data för år {filter_state.year} med aktuella filter.")
    st.stop()

render_kpis(df_filtered, df_year, filter_state.year, dataset_type)
st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Översikt", "Trender", "Sammansättning", "Datautforskare", "Rådata"]
)
with tab1:
    render_overview(df_year, filter_state.year, top_n, dataset_type)
with tab2:
    render_trends(df_filtered, top_n, dataset_type)
with tab3:
    render_composition(df_filtered, top_n, dataset_type)
with tab4:
    render_explorer(df_filtered, filter_state.year, dataset_type)
with tab5:
    render_raw_data(raw_df, source_files, dataset_type)
