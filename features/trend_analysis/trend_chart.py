import pandas as pd
import plotly.express as px
import streamlit as st

from entities.budget import Col
from shared.plotly_theme import TEMPLATE_NAME


def render_trend_chart(trend_df: pd.DataFrame) -> None:
    fig = px.line(
        trend_df,
        x=Col.YEAR,
        y=Col.OUTCOME,
        color=Col.MAJOR,
        markers=True,
        template=TEMPLATE_NAME,
    )
    fig.update_layout(
        height=650,
        xaxis_title="År",
        yaxis_title="Utfall (SEK)",
        legend_title="Kategori",
    )
    st.plotly_chart(fig, width="stretch")
