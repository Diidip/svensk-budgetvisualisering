import pandas as pd


def format_sek(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "-"
    v = float(value)
    av = abs(v)
    if av >= 1e9:
        return f"{v / 1e9:,.1f} mdkr"
    if av >= 1e6:
        return f"{v / 1e6:,.1f} mnkr"
    return f"{v:,.0f} kr"
