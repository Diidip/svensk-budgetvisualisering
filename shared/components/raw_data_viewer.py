import pandas as pd
import streamlit as st

from shared.components.download_button import render_download_button


def render_raw_data(df: pd.DataFrame, source_files: list[str], label: str) -> None:
    st.subheader(f"{label}: rådata")
    st.caption(f"Inlästa CSV-filer: {len(source_files)}")
    st.write(source_files)
    st.write(f"Rader: {len(df):,} | Kolumner: {len(df.columns):,}")
    st.dataframe(df, width="stretch", hide_index=True)
    render_download_button(df, f"{label.lower()}_raw.csv", "Ladda ner rådata (CSV)")
