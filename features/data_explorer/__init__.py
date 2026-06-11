import pandas as pd
import streamlit as st

from entities.selectors import compute_explorer
from features.data_explorer.data_table import render_data_table


def render_explorer(df_all: pd.DataFrame, year: int, dataset_label: str) -> None:
    st.subheader(f"{dataset_label}: datautforskare")
    explorer_df = compute_explorer(df_all)
    render_data_table(explorer_df, year, dataset_label)


__all__ = ["render_explorer"]
