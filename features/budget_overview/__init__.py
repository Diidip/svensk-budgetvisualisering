import pandas as pd
import streamlit as st

from features.budget_overview.bar_chart import render_bar_chart
from features.budget_overview.kpi_cards import render_kpis  # re-exported as public API
from features.budget_overview.treemap import prepare_detail_df, render_sunburst, render_treemap


def render_overview(df_year: pd.DataFrame, year: int, top_n: int, dataset_label: str) -> None:
    st.subheader(f"{dataset_label}: fördelning {year}")
    detail = prepare_detail_df(df_year, top_n)
    col1, col2 = st.columns([1.3, 1])
    with col1:
        render_bar_chart(df_year, top_n)
    with col2:
        render_sunburst(detail)

    st.caption(
        "Storlek = absolutvärde, färg = faktiskt utfall (negativt = rött, positivt = blått)."
    )
    render_treemap(detail)


__all__ = ["render_overview", "render_kpis"]
