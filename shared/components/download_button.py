import pandas as pd
import streamlit as st


def render_download_button(df: pd.DataFrame, filename: str, label: str) -> None:
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(label, data=csv_data, file_name=filename, mime="text/csv")
