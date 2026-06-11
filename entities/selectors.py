from dataclasses import dataclass

import pandas as pd

from entities.budget import Col


@dataclass
class KPIData:
    total: float
    largest_name: str
    largest_share: float
    delta: str | None


def compute_kpis(df_all: pd.DataFrame, df_year: pd.DataFrame, year: int) -> KPIData:
    agg = (
        df_year.groupby(Col.MAJOR, as_index=False)[Col.OUTCOME]
        .sum()
        .sort_values(Col.OUTCOME, ascending=False)
    )
    total = float(agg[Col.OUTCOME].sum())
    largest_name = "-"
    largest_share = 0.0
    if not agg.empty and total != 0:
        largest = agg.iloc[0]
        largest_name = str(largest[Col.MAJOR])
        largest_share = (float(largest[Col.OUTCOME]) / total) * 100

    prev_total = float(df_all[df_all[Col.YEAR] == year - 1][Col.OUTCOME].sum())
    delta = None
    if prev_total != 0:
        delta = f"{((total - prev_total) / prev_total) * 100:+.1f}% vs {year - 1}"

    return KPIData(total=total, largest_name=largest_name, largest_share=largest_share, delta=delta)


def top_n_by_outcome(df: pd.DataFrame, n: int) -> list[str]:
    return (
        df.groupby(Col.MAJOR, as_index=False)[Col.OUTCOME]
        .sum()
        .sort_values(Col.OUTCOME, ascending=False)
        .head(n)[Col.MAJOR]
        .tolist()
    )


def yoy_delta(df: pd.DataFrame) -> pd.DataFrame:
    result = df.sort_values([Col.MAJOR, Col.YEAR]).copy()
    result["YoY %"] = result.groupby(Col.MAJOR)[Col.OUTCOME].pct_change() * 100
    return result


def compute_shares(df: pd.DataFrame, top_n: int) -> pd.DataFrame:
    by_year = df.groupby([Col.YEAR, Col.MAJOR], as_index=False)[Col.OUTCOME].sum()
    top_cats = top_n_by_outcome(df, top_n)
    share_df = by_year.copy()
    share_df[Col.MAJOR] = share_df[Col.MAJOR].where(share_df[Col.MAJOR].isin(top_cats), "Övrigt")
    share_df = share_df.groupby([Col.YEAR, Col.MAJOR], as_index=False)[Col.OUTCOME].sum()
    year_totals = (
        share_df.groupby(Col.YEAR, as_index=False)[Col.OUTCOME]
        .sum()
        .rename(columns={Col.OUTCOME: "YearTotal"})
    )
    share_df = share_df.merge(year_totals, on=Col.YEAR, how="left")
    share_df["Share %"] = (share_df[Col.OUTCOME] / share_df["YearTotal"] * 100).fillna(0)
    return share_df


def balance_merge(exp_df: pd.DataFrame, inc_df: pd.DataFrame) -> pd.DataFrame:
    exp_yearly = (
        exp_df.groupby(Col.YEAR, as_index=False)[Col.OUTCOME]
        .sum()
        .rename(columns={Col.OUTCOME: "Expenses"})
    )
    inc_yearly = (
        inc_df.groupby(Col.YEAR, as_index=False)[Col.OUTCOME]
        .sum()
        .rename(columns={Col.OUTCOME: "Income"})
    )
    merged = exp_yearly.merge(inc_yearly, on=Col.YEAR, how="outer").fillna(0.0)
    merged["Balance"] = merged["Income"] - merged["Expenses"]
    return merged.sort_values(Col.YEAR).reset_index(drop=True)


def compute_explorer(df: pd.DataFrame) -> pd.DataFrame:
    table = (
        df.groupby([Col.YEAR, Col.MAJOR, Col.DETAIL], as_index=False)[Col.OUTCOME]
        .sum()
        .sort_values([Col.YEAR, Col.OUTCOME], ascending=[False, False])
    )
    table["YearTotal"] = table.groupby(Col.YEAR)[Col.OUTCOME].transform("sum")
    table["Post % av år"] = (table[Col.OUTCOME] / table["YearTotal"] * 100).fillna(0)
    filtered_total = float(df[Col.OUTCOME].sum())
    if filtered_total != 0:
        table["Post % av filtertotal"] = (table[Col.OUTCOME] / filtered_total * 100).fillna(0)
    else:
        table["Post % av filtertotal"] = 0.0
    return table
