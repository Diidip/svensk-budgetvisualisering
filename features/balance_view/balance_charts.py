import pandas as pd
import plotly.express as px
import streamlit as st

from entities.budget import Col
from entities.selectors import balance_merge
from shared.components.download_button import render_download_button
from shared.formatting import format_sek
from shared.plotly_theme import TEMPLATE_NAME


def render_balance(exp_df: pd.DataFrame, inc_df: pd.DataFrame, year: int) -> None:
    merged = balance_merge(exp_df, inc_df)

    row = merged[merged[Col.YEAR] == year]
    if row.empty:
        st.warning(f"Ingen balansdata för år {year}.")
        return

    income_value = float(row["Income"].iloc[0])
    expense_value = float(row["Expenses"].iloc[0])
    balance_value = float(row["Balance"].iloc[0])

    prev = merged[merged[Col.YEAR] == year - 1]
    delta = None
    if not prev.empty and float(prev["Balance"].iloc[0]) != 0:
        prev_balance = float(prev["Balance"].iloc[0])
        delta = f"{((balance_value - prev_balance) / abs(prev_balance)) * 100:+.1f}% vs {year - 1}"

    c1, c2, c3 = st.columns(3)
    c1.metric("Inkomster", format_sek(income_value))
    c2.metric("Utgifter", format_sek(expense_value))
    c3.metric("Budgetbalans", format_sek(balance_value), delta=delta)

    st.divider()

    tab_a, tab_b, tab_c = st.tabs(["Årsbalans", "Inkomster vs Utgifter", "Balansdata"])

    with tab_a:
        fig_bal = px.bar(
            merged,
            x=Col.YEAR,
            y="Balance",
            color=merged["Balance"].ge(0).map({True: "Överskott", False: "Underskott"}),
            color_discrete_map={"Överskott": "#059669", "Underskott": "#DC2626"},
            template=TEMPLATE_NAME,
        )
        fig_bal.update_layout(
            height=520,
            xaxis_title="År",
            yaxis_title="Balans (SEK)",
            legend_title="Typ",
        )
        st.plotly_chart(fig_bal, width="stretch")

    with tab_b:
        long_df = merged.melt(
            id_vars=[Col.YEAR],
            value_vars=["Income", "Expenses"],
            var_name="Typ",
            value_name="Belopp",
        )
        long_df["Typ"] = long_df["Typ"].map({"Income": "Inkomster", "Expenses": "Utgifter"})
        fig_cmp = px.line(
            long_df,
            x=Col.YEAR,
            y="Belopp",
            color="Typ",
            markers=True,
            template=TEMPLATE_NAME,
        )
        fig_cmp.update_layout(
            height=520,
            xaxis_title="År",
            yaxis_title="Belopp (SEK)",
            legend_title="Serie",
        )
        st.plotly_chart(fig_cmp, width="stretch")

    with tab_c:
        show = merged.copy()
        show["Income (SEK)"] = show["Income"].map(format_sek)
        show["Expenses (SEK)"] = show["Expenses"].map(format_sek)
        show["Balance (SEK)"] = show["Balance"].map(format_sek)
        st.dataframe(
            show[[Col.YEAR, "Income (SEK)", "Expenses (SEK)", "Balance (SEK)"]],
            width="stretch",
            hide_index=True,
        )
        render_download_button(merged, "budgetbalans.csv", "Ladda ner balansdata (CSV)")
