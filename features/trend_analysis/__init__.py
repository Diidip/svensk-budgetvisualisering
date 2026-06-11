import pandas as pd
import streamlit as st

from entities.budget import Col
from entities.selectors import top_n_by_outcome, yoy_delta
from features.trend_analysis.trend_chart import render_trend_chart
from features.trend_analysis.yoy_chart import render_yoy_chart


def render_trends(df_all: pd.DataFrame, top_n: int, dataset_label: str) -> None:
    st.subheader(f"{dataset_label}: trend över tid")
    totals = df_all.groupby([Col.YEAR, Col.MAJOR], as_index=False)[Col.OUTCOME].sum()
    top_cats = top_n_by_outcome(df_all, top_n)
    trend_df = totals[totals[Col.MAJOR].isin(top_cats)]
    render_trend_chart(trend_df)
    yoy_df = yoy_delta(trend_df)
    render_yoy_chart(yoy_df)


__all__ = ["render_trends"]
