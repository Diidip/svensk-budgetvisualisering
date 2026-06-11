import pandas as pd
import streamlit as st

from entities.selectors import compute_shares
from features.composition_view.area_chart import render_area_chart


def render_composition(df_all: pd.DataFrame, top_n: int, dataset_label: str) -> None:
    st.subheader(f"{dataset_label}: andel av total över tid")
    share_df = compute_shares(df_all, top_n)
    render_area_chart(share_df)


__all__ = ["render_composition"]
