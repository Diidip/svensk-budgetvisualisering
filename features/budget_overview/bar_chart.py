import pandas as pd
import plotly.express as px
import streamlit as st

from entities.budget import Col
from shared.plotly_theme import TEMPLATE_NAME


def render_bar_chart(df_year: pd.DataFrame, top_n: int) -> None:
    agg = (
        df_year.groupby(Col.MAJOR, as_index=False)[Col.OUTCOME]
        .sum()
        .sort_values(Col.OUTCOME, ascending=False)
    )
    total_abs = float(agg[Col.OUTCOME].abs().sum())
    top = agg.head(top_n).copy()
    top["Andel %"] = (top[Col.OUTCOME].abs() / total_abs * 100).fillna(0) if total_abs != 0 else 0.0

    sorted_top = top.sort_values(Col.OUTCOME)
    fig = px.bar(
        sorted_top,
        x=Col.OUTCOME,
        y=Col.MAJOR,
        orientation="h",
        text=sorted_top["Andel %"].map(lambda x: f"{x:.1f}%"),
        color="Andel %",
        color_continuous_scale="Blues",
        hover_data={Col.OUTCOME: ":,.0f", "Andel %": ":.2f"},
        template=TEMPLATE_NAME,
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        height=max(320, top_n * 48),
        xaxis_title="Utfall (SEK)",
        yaxis_title="Kategori",
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, width="stretch")
