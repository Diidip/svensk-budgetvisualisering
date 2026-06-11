import pandas as pd
import plotly.express as px
import streamlit as st

from entities.budget import Col
from shared.plotly_theme import TEMPLATE_NAME


def prepare_detail_df(df_year: pd.DataFrame, top_n: int) -> pd.DataFrame:
    detail = (
        df_year.groupby([Col.MAJOR, Col.DETAIL], as_index=False)[Col.OUTCOME]
        .sum()
        .sort_values(Col.OUTCOME, ascending=False)
    )
    detail["HierarchyValue"] = detail[Col.OUTCOME].abs()

    keep_n = max(top_n * 6, 150)
    keep_details = (
        detail.sort_values("HierarchyValue", ascending=False).head(keep_n)[Col.DETAIL].tolist()
    )
    detail[Col.DETAIL] = detail[Col.DETAIL].where(detail[Col.DETAIL].isin(keep_details), "Övrigt")
    detail = detail.groupby([Col.MAJOR, Col.DETAIL], as_index=False).agg(
        Outcome=(Col.OUTCOME, "sum"),
        HierarchyValue=("HierarchyValue", "sum"),
    )
    total_abs = float(detail["HierarchyValue"].sum())
    detail["PercentAbs"] = detail["HierarchyValue"] / total_abs * 100 if total_abs != 0 else 0.0
    return detail


def _chart_path(detail: pd.DataFrame) -> list:
    """Return a single-level path for flat data (MAJOR == DETAIL), two-level otherwise."""
    if (detail[Col.MAJOR] == detail[Col.DETAIL]).all():
        return [Col.MAJOR]
    return [Col.MAJOR, Col.DETAIL]


def render_treemap(detail: pd.DataFrame) -> None:
    fig = px.treemap(
        detail,
        path=_chart_path(detail),
        values="HierarchyValue",
        color="Outcome",
        color_continuous_scale="RdBu",
        color_continuous_midpoint=0,
        hover_data={"Outcome": ":,.0f", "HierarchyValue": ":,.0f", "PercentAbs": ":.2f"},
        template=TEMPLATE_NAME,
    )
    fig.update_layout(height=720)
    st.plotly_chart(fig, width="stretch")


def render_sunburst(detail: pd.DataFrame) -> None:
    fig = px.sunburst(
        detail.sort_values("HierarchyValue", ascending=False).head(400),
        path=_chart_path(detail),
        values="HierarchyValue",
        color="Outcome",
        color_continuous_scale="RdBu",
        color_continuous_midpoint=0,
        hover_data={"Outcome": ":,.0f", "HierarchyValue": ":,.0f", "PercentAbs": ":.2f"},
        template=TEMPLATE_NAME,
    )
    fig.update_layout(height=500)
    st.plotly_chart(fig, width="stretch")
