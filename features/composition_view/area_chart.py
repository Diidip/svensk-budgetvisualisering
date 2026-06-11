import pandas as pd
import plotly.express as px
import streamlit as st

from entities.budget import Col
from shared.plotly_theme import TEMPLATE_NAME


def render_area_chart(share_df: pd.DataFrame) -> None:
    fig = px.area(
        share_df.sort_values(Col.YEAR),
        x=Col.YEAR,
        y="Share %",
        color=Col.MAJOR,
        template=TEMPLATE_NAME,
    )
    fig.update_layout(
        height=650,
        xaxis_title="År",
        yaxis_title="Andel av års-total (%)",
        legend_title="Kategori",
    )
    st.plotly_chart(fig, width="stretch")
