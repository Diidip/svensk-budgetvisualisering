import pandas as pd
import streamlit as st

from data.cache import CACHE_TTL
from data.sources.statskontoret import fetch, normalise_expenses, normalise_income, parse_csv


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_expenses_raw() -> tuple[pd.DataFrame, list[str]]:
    raw_files, file_names = fetch.download_expenses()
    return parse_csv.parse(raw_files, file_names)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_income_raw() -> tuple[pd.DataFrame, list[str]]:
    raw_files, file_names = fetch.download_income()
    return parse_csv.parse(raw_files, file_names)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_expenses() -> pd.DataFrame:
    df_raw, _ = get_expenses_raw()
    return normalise_expenses.normalise(df_raw)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_income() -> pd.DataFrame:
    df_raw, _ = get_income_raw()
    return normalise_income.normalise(df_raw)
