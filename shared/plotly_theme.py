import plotly.graph_objects as go
import plotly.io as pio

TEMPLATE_NAME = "statsbudget"

_PALETTE = [
    "#006AA7",
    "#FECC02",
    "#2E8B57",
    "#D62728",
    "#9467BD",
    "#F4A020",
    "#004B87",
    "#8C564B",
    "#E377C2",
    "#7F7F7F",
]

pio.templates[TEMPLATE_NAME] = go.layout.Template(
    layout=go.Layout(
        font=dict(family="Inter, Arial, sans-serif", size=13, color="#1C1C2E"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=_PALETTE,
        xaxis=dict(
            showgrid=True, gridcolor="#E5E7EB", gridwidth=1, zeroline=False, linecolor="#E5E7EB"
        ),
        yaxis=dict(
            showgrid=True, gridcolor="#E5E7EB", gridwidth=1, zeroline=False, linecolor="#E5E7EB"
        ),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="white", bordercolor="#E5E7EB", font_size=13),
        margin=dict(l=5, r=5, t=30, b=5),
    )
)
