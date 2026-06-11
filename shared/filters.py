from dataclasses import dataclass, field

import pandas as pd
import streamlit as st

from entities.budget import Col


@dataclass
class FilterState:
    year: int
    categories: list[str] = field(default_factory=list)
    detail_categories: list[str] = field(default_factory=list)

    def apply(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df
        if self.categories:
            result = result[result[Col.MAJOR].isin(self.categories)]
        if self.detail_categories:
            result = result[result[Col.DETAIL].isin(self.detail_categories)]
        return result.copy()


@dataclass
class ExpenseFilterState:
    include_summary_rows: bool


def build_common_filters(df: pd.DataFrame) -> FilterState:
    years = sorted(df[Col.YEAR].unique())
    default_idx = len(years) - 1

    try:
        url_year = int(st.query_params.get("year", years[-1]))
        if url_year in years:
            default_idx = years.index(url_year)
    except (ValueError, TypeError):
        pass

    selected_year = st.sidebar.selectbox("År", options=years, index=default_idx)
    st.query_params["year"] = str(selected_year)

    categories = sorted([c for c in df[Col.MAJOR].dropna().unique() if str(c).strip()])
    selected_cats = st.sidebar.multiselect("Filtrera kategori", options=categories, default=[])

    detail_categories = sorted([c for c in df[Col.DETAIL].dropna().unique() if str(c).strip()])
    major_set = set(df[Col.MAJOR].dropna().unique())
    has_real_details = not set(detail_categories).issubset(major_set)
    if has_real_details:
        selected_details = st.sidebar.multiselect(
            "Filtrera detaljkategori", options=detail_categories, default=[]
        )
    else:
        selected_details = []

    return FilterState(
        year=int(selected_year),
        categories=selected_cats,
        detail_categories=selected_details,
    )


def build_expense_filters() -> ExpenseFilterState:
    include_summary = st.sidebar.toggle("Inkludera summeringsrader (utgifter)", value=False)
    return ExpenseFilterState(include_summary_rows=include_summary)
