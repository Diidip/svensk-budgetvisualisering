import plotly.express as px
import streamlit as st

import shared.plotly_theme  # noqa: F401 — side-effect import: registers Plotly template
from data.repositories import staten
from entities.budget import Col, EXPENSE_SUMMARY_ROWS
from shared.components.metric_card import render_metric_card
from shared.formatting import format_sek
from shared.plotly_theme import TEMPLATE_NAME

with st.spinner("Laddar data..."):
    try:
        expense_df = staten.get_expenses()
        income_df = staten.get_income()
        data_loaded = True
    except Exception as exc:
        data_loaded = False
        _load_error = str(exc)

if data_loaded:
    clean_exp = expense_df[~expense_df[Col.MAJOR].isin(EXPENSE_SUMMARY_ROWS)]
    latest_year = int(clean_exp[Col.YEAR].max())
    min_year = int(clean_exp[Col.YEAR].min())
    years_count = clean_exp[Col.YEAR].nunique()
    total_exp = clean_exp[clean_exp[Col.YEAR] == latest_year][Col.OUTCOME].sum()
    total_inc = income_df[income_df[Col.YEAR] == latest_year][Col.OUTCOME].sum()
    balance = total_inc - total_exp

# multiline f-strings with 4-space indentation trigger CommonMark code-block detection
badges_html = ""
if data_loaded:
    badges_html = (
        '<div class="hero-badges">'
        f'<span class="stat-badge">📅 {min_year}–{latest_year}</span>'
        f'<span class="stat-badge">📊 {years_count} år data</span>'
        '<span class="stat-badge">🔄 Statskontoret Open Data</span>'
        "</div>"
    )

st.markdown(
    '<div class="hero">'
    "<h1>🇸🇪 Svensk statsbudget</h1>"
    "<p>Utforska statens inkomster, utgifter och budgetbalans. "
    "Data hämtas direkt från Statskontorets öppna API och uppdateras automatiskt.</p>"
    + badges_html
    + "</div>",
    unsafe_allow_html=True,
)

if data_loaded:
    c1, c2, c3 = st.columns(3)
    with c1:
        render_metric_card(f"Utgifter {latest_year}", format_sek(total_exp))
    with c2:
        render_metric_card(f"Inkomster {latest_year}", format_sek(total_inc))
    with c3:
        delta_sign = "+" if balance >= 0 else ""
        render_metric_card(
            f"Budgetbalans {latest_year}",
            format_sek(balance),
            delta=f"{delta_sign}{format_sek(balance)}",
            delta_positive=balance >= 0,
        )

if data_loaded:
    st.markdown('<div class="section-label">Statsutgifter över tid</div>', unsafe_allow_html=True)
    yearly = clean_exp.groupby(Col.YEAR, as_index=False)[Col.OUTCOME].sum()
    fig = px.area(
        yearly,
        x=Col.YEAR,
        y=Col.OUTCOME,
        template=TEMPLATE_NAME,
        color_discrete_sequence=["#006AA7"],
    )
    fig.update_traces(line_width=2, fillcolor="rgba(0,106,167,0.12)")
    fig.update_layout(
        height=200,
        showlegend=False,
        xaxis=dict(showgrid=False, title=""),
        yaxis=dict(showgrid=False, title="", tickformat=".2s"),
        margin=dict(l=0, r=0, t=8, b=0),
    )
    st.plotly_chart(fig, width="stretch")
    st.divider()

st.markdown('<div class="section-label">Vad kan du utforska?</div>', unsafe_allow_html=True)


def _card(icon: str, title: str, desc: str, page: str | None = None) -> str:
    link = f'<a href="/{page}" class="card-link" aria-label="{title}"></a>' if page else ""
    return (
        '<div class="feature-card">'
        + link
        + f'<div class="feature-icon">{icon}</div>'
        f'<div class="feature-title">{title}</div>'
        f'<div class="feature-desc">{desc}</div>'
        "</div>"
    )


col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        _card(
            "🗂️",
            "Översikt &amp; fördelning",
            "Interaktiv treemap och stapeldiagram som visar hur statsbudgeten fördelas "
            "på utgiftsområden. Välj år och filtrera på kategori.",
            page="Staten",
        ),
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        _card(
            "📈",
            "Trender &amp; YoY",
            "Följ hur enskilda utgiftsområden har förändrats sedan 1997 och se "
            "procentuell förändring år för år för de kategorier du väljer.",
            page="Staten",
        ),
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        _card(
            "⚖️",
            "Budgetbalans",
            "Se skillnaden mellan inkomster och utgifter för varje år — "
            "vilka år hade Sverige överskott och vilka år underskott?",
            page="Staten",
        ),
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

col4, col5, col6 = st.columns(3)
with col4:
    st.markdown(
        _card(
            "🔍",
            "Datautforskare",
            "Sökbar tabell med alla poster, andel av årstotal och andel av "
            "filtrerad total. Exportera valfri vy som CSV.",
            page="Staten",
        ),
        unsafe_allow_html=True,
    )
with col5:
    st.markdown(
        _card(
            "🗺️",
            "Regioner",
            "Nettokostnader per verksamhetsområde för alla 21 regioner — SCB OE0107D, 2007–2025.",
            page="Regioner",
        ),
        unsafe_allow_html=True,
    )
with col6:
    st.markdown(
        _card(
            "🏘️",
            "Kommuner",
            "Nettokostnader per verksamhetsområde för alla 290 kommuner — SCB OE0107B, 2011–2025.",
            page="Kommuner",
        ),
        unsafe_allow_html=True,
    )

if not data_loaded:
    st.error(f"Datan kunde inte laddas: {_load_error}")
