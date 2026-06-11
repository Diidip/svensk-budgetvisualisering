import pandas as pd
import streamlit as st

from entities.budget import Col
from shared.components.download_button import render_download_button
from shared.formatting import format_sek


def render_data_table(explorer_df: pd.DataFrame, year: int, dataset_label: str) -> None:
    display = explorer_df.copy()
    display["Utfall (SEK)"] = display[Col.OUTCOME].map(format_sek)
    display["Post % av år"] = display["Post % av år"].map(lambda x: f"{x:.2f}%")
    display["Post % av filtertotal"] = display["Post % av filtertotal"].map(lambda x: f"{x:.2f}%")

    show_year_only = st.toggle("Visa endast valt år i tabellen", value=True)
    out = display[display[Col.YEAR] == year] if show_year_only else display

    st.dataframe(
        out[
            [
                Col.YEAR,
                Col.MAJOR,
                Col.DETAIL,
                "Utfall (SEK)",
                "Post % av år",
                "Post % av filtertotal",
            ]
        ],
        width="stretch",
        hide_index=True,
    )
    render_download_button(out, f"{dataset_label.lower()}_explorer.csv", "Ladda ner tabell (CSV)")
