import pandas as pd
import streamlit as st

from data.cache import CACHE_TTL
from data.sources.scb import fetch, normalise_kommuner, parse_json


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _get_metadata() -> tuple[dict[str, str], dict[str, str]]:
    meta = fetch.fetch_kommuner_metadata()
    region_map = parse_json.extract_labels(meta, "Region")
    activity_map = parse_json.extract_labels(meta, "Verksomrkom")
    return region_map, activity_map


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def list_kommuner() -> dict[str, str]:
    region_map, _ = _get_metadata()
    return region_map


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def get_kommuner(region_code: str) -> pd.DataFrame:
    region_map, activity_map = _get_metadata()
    raw = fetch.fetch_kommuner([region_code])
    df = parse_json.parse(raw)
    return normalise_kommuner.normalise(df, activity_map=activity_map, region_map=region_map)
