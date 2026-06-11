import pandas as pd
import streamlit as st

from entities.selectors import compute_kpis
from shared.components.metric_card import render_metric_card
from shared.formatting import format_sek


def render_kpis(df_all: pd.DataFrame, df_year: pd.DataFrame, year: int, title_prefix: str) -> None:
    kpi = compute_kpis(df_all, df_year, year)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_metric_card(f"{title_prefix} totalt", format_sek(kpi.total), delta=kpi.delta)
    with c2:
        render_metric_card("Valt år", str(year))
    with c3:
        render_metric_card("Största kategori", kpi.largest_name)
    with c4:
        render_metric_card("Största andel", f"{kpi.largest_share:.1f}%")
