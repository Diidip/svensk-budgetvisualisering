import pandas as pd
import plotly.express as px
import streamlit as st

from entities.budget import Col
from shared.plotly_theme import TEMPLATE_NAME


def render_yoy_chart(yoy_df: pd.DataFrame) -> None:
    st.subheader("Förändring år över år (%)")
    fig = px.line(
        yoy_df,
        x=Col.YEAR,
        y="YoY %",
        color=Col.MAJOR,
        markers=True,
        template=TEMPLATE_NAME,
    )
    fig.update_layout(
        height=480,
        xaxis_title="År",
        yaxis_title="YoY (%)",
        legend_title="Kategori",
    )
    st.plotly_chart(fig, width="stretch")
