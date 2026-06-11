import re

import pandas as pd

from entities.budget import Col

# OE0107B reports in tkr (thousands of SEK)
_TKR_TO_SEK = 1_000

_TOTALT_RE = re.compile(r",\s+TOTALT", re.IGNORECASE)
_STRIP_RE = re.compile(r",\s+TOTALT.*$", re.IGNORECASE)
_SUMMA_RE = re.compile(r"^SUMMA\b", re.IGNORECASE)


def _parent_code(code: str) -> str:
    # 100→190, 215→290, 407→490 — summary is always (n//100)*100+90
    try:
        n = int(code)
        return str((n // 100) * 100 + 90)
    except (ValueError, TypeError):
        return code


def _clean_major(name) -> str:
    if pd.isna(name):
        return ""
    s = _STRIP_RE.sub("", str(name).strip()).strip()
    return s[0].upper() + s[1:].lower() if s else s


def _sentence_case_if_upper(name: str) -> str:
    s = name.strip()
    alpha = [c for c in s if c.isalpha()]
    if alpha and sum(c.isupper() for c in alpha) / len(alpha) > 0.7:
        return s[0].upper() + s[1:].lower() if s else s
    return s


def normalise(
    df: pd.DataFrame,
    activity_map: dict[str, str],
    region_map: dict[str, str],
) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(
            columns=[
                Col.YEAR,
                Col.OUTCOME,
                Col.MAJOR,
                Col.DETAIL,
                Col.DATASET,
                Col.SOURCE,
                "RegionKod",
                "RegionNamn",
            ]
        )

    df = df.copy()
    df["_name"] = df["Verksomrkom"].map(activity_map).fillna(df["Verksomrkom"])
    df = df[~df["_name"].str.match(_SUMMA_RE, na=False)].copy()

    df["_parent"] = df["Verksomrkom"].apply(_parent_code)
    df["_is_summary"] = df["Verksomrkom"] == df["_parent"]

    codes_with_children = set(df.loc[~df["_is_summary"], "_parent"].unique())
    df = df[~df["_is_summary"] | ~df["Verksomrkom"].isin(codes_with_children)].copy()

    result = pd.DataFrame()
    result[Col.YEAR] = pd.to_numeric(df["Tid"], errors="coerce")
    result[Col.OUTCOME] = pd.to_numeric(df["Value"], errors="coerce") * _TKR_TO_SEK
    result[Col.MAJOR] = df["_parent"].map(activity_map).apply(_clean_major).values

    detail_raw = df["_name"].apply(_sentence_case_if_upper)
    is_totalt_label = df["_name"].str.contains(_TOTALT_RE, na=False)
    result[Col.DETAIL] = detail_raw.where(~is_totalt_label, result[Col.MAJOR]).values

    result[Col.DATASET] = "Nettokostnad"
    result[Col.SOURCE] = "scb_kommuner"
    result["RegionKod"] = df["Region"].astype(str).values
    result["RegionNamn"] = result["RegionKod"].map(region_map).fillna(result["RegionKod"])

    result = result.dropna(subset=[Col.YEAR, Col.OUTCOME])
    result[Col.YEAR] = result[Col.YEAR].astype(int)
    return result.reset_index(drop=True)
