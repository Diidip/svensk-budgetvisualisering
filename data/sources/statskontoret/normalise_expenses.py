import pandas as pd

from entities.budget import Col
from shared.column_finder import find_col
from shared.parsing import parse_swe_number

# Statskontoret reports values in mnkr (millions of SEK)
_MNR_TO_SEK = 1_000_000


def normalise(df_raw: pd.DataFrame) -> pd.DataFrame:
    cols = list(df_raw.columns)
    year_col = find_col(cols, ["År", "Ar", "Year", "Artal"])
    outcome_col = find_col(cols, ["Utfall", "Belopp", "Outcome", "Amount"])
    area_col = find_col(
        cols,
        [
            "Utgiftsområdesnamn",
            "Utgiftsomradesnamn",
            "Utgiftsområde",
            "Utgiftsomrade",
            "ExpenseArea",
        ],
    )
    detail_col = find_col(cols, ["Anslagsnamn", "Anslag", "ExpenseName"])

    required = {"Year": year_col, "Outcome": outcome_col, "ExpenseArea": area_col}
    missing = [k for k, v in required.items() if v is None]
    if missing:
        raise ValueError(f"Saknade kolumner i utgifter: {missing}. Hittade: {cols}")

    df = df_raw.copy()
    df[Col.YEAR] = pd.to_numeric(df[year_col], errors="coerce")
    df[Col.OUTCOME] = df[outcome_col].map(parse_swe_number).mul(_MNR_TO_SEK)
    df[Col.MAJOR] = df[area_col].astype(str).str.strip()
    df[Col.DETAIL] = df[detail_col].astype(str).str.strip() if detail_col else "Okänd post"

    df = df.dropna(subset=[Col.YEAR, Col.OUTCOME, Col.MAJOR])
    df[Col.YEAR] = df[Col.YEAR].astype(int)
    df[Col.OUTCOME] = pd.to_numeric(df[Col.OUTCOME], errors="coerce")
    df = df.dropna(subset=[Col.OUTCOME])

    df[Col.DATASET] = "Utgifter"
    return df[[Col.YEAR, Col.OUTCOME, Col.MAJOR, Col.DETAIL, Col.DATASET, Col.SOURCE]].copy()
