import streamlit as st


def render_metric_card(
    label: str,
    value: str,
    delta: str | None = None,
    delta_positive: bool | None = None,
) -> None:
    if delta is None:
        delta_html = ""
    else:
        if delta_positive is True:
            css_class = "positive"
        elif delta_positive is False:
            css_class = "negative"
        elif delta.startswith("+"):
            css_class = "positive"
        elif delta.startswith("-"):
            css_class = "negative"
        else:
            css_class = "neutral"
        delta_html = f'<div class="kpi-delta {css_class}">{delta}</div>'

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
