import re

import pandas as pd

from entities.budget import Col

# OE0107D reports in Mkr (million SEK)
_MKR_TO_SEK = 1_000_000

_STRIP_RE = re.compile(r",\s+TOTALT.*$", re.IGNORECASE)

# Range codes spanning multiple top-level categories — drop to avoid double-counting
_DROP_CODES = frozenset({"0-4", "5-8", "0-9", "710_1"})

# Single-char codes 0-8 and '940-980' are the top-level TOTALT summaries
_TOP_LEVEL = frozenset({"0", "1", "2", "3", "4", "5", "6", "7", "8", "940-980", "Jamf"})

_PARENT_OVERRIDE: dict[str, str] = {
    "940": "940-980",
    "960": "940-980",
    "980": "940-980",
    "910": "4",
    "920": "8",
    "Jamf": "Jamf",
}


def _parent_code(code: str) -> str | None:
    if code in _DROP_CODES:
        return None
    if code in _TOP_LEVEL:
        return code
    if code in _PARENT_OVERRIDE:
        return _PARENT_OVERRIDE[code]
    if len(code) >= 2 and code[0].isdigit() and code[0] in _TOP_LEVEL:
        return code[0]
    return code


def _clean_label(name) -> str:
    if pd.isna(name):
        return ""
    s = _STRIP_RE.sub("", str(name).strip()).strip()
    return s[0].upper() + s[1:].lower() if s else s


def _sentence_case_if_upper(name: str) -> str:
    s = name.strip()
    alpha = [c for c in s if c.isalpha()]
    if alpha and sum(c.isupper() for c in alpha) / len(alpha) >= 0.7:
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
    df["_val"] = pd.to_numeric(df["Value"], errors="coerce")
    df["_parent"] = df["Verksomrkom"].apply(_parent_code)
    df = df[df["_parent"].notna()].copy()
    df["_is_summary"] = df["Verksomrkom"] == df["_parent"]

    codes_with_children = set(df.loc[~df["_is_summary"], "_parent"].unique())
    summary = df[df["_is_summary"]].copy()
    details = df[~df["_is_summary"]].copy()

    det = pd.DataFrame()
    det[Col.YEAR] = pd.to_numeric(details["Tid"], errors="coerce")
    det[Col.OUTCOME] = details["_val"].values * _MKR_TO_SEK
    det[Col.MAJOR] = details["_parent"].map(activity_map).apply(_clean_label).values
    det[Col.DETAIL] = details["_name"].apply(_sentence_case_if_upper).values
    det["RegionKod"] = details["Region"].values

    child_sums = (
        details.groupby(["Region", "Tid", "_parent"], as_index=False)["_val"]
        .sum()
        .rename(columns={"_parent": "Verksomrkom", "_val": "_child_sum"})
    )
    parents_with_children = summary[summary["Verksomrkom"].isin(codes_with_children)].copy()
    merged = parents_with_children.merge(
        child_sums, on=["Region", "Tid", "Verksomrkom"], how="left"
    )
    merged["_child_sum"] = merged["_child_sum"].fillna(0)
    merged["_remainder"] = merged["_val"] - merged["_child_sum"]

    ovrigt_src = merged[merged["_remainder"] > 1].copy()  # > 1 Mkr
    ov = pd.DataFrame()
    ov[Col.YEAR] = pd.to_numeric(ovrigt_src["Tid"], errors="coerce")
    ov[Col.OUTCOME] = ovrigt_src["_remainder"].values * _MKR_TO_SEK
    major_lbl = ovrigt_src["_name"].apply(_clean_label)
    ov[Col.MAJOR] = major_lbl.values
    ov[Col.DETAIL] = ("Övrigt: " + major_lbl).values
    ov["RegionKod"] = ovrigt_src["Region"].values

    flat_src = summary[~summary["Verksomrkom"].isin(codes_with_children)].copy()
    fl = pd.DataFrame()
    fl[Col.YEAR] = pd.to_numeric(flat_src["Tid"], errors="coerce")
    fl[Col.OUTCOME] = flat_src["_val"].values * _MKR_TO_SEK
    flat_lbl = flat_src["_name"].apply(_clean_label)
    fl[Col.MAJOR] = flat_lbl.values
    fl[Col.DETAIL] = flat_lbl.values
    fl["RegionKod"] = flat_src["Region"].values

    result = pd.concat([det, ov, fl], ignore_index=True)
    result[Col.DATASET] = "Nettokostnad"
    result[Col.SOURCE] = "scb_regioner"
    result["RegionNamn"] = result["RegionKod"].map(region_map).fillna(result["RegionKod"])

    result = result.dropna(subset=[Col.YEAR, Col.OUTCOME])
    result = result[result[Col.OUTCOME] != 0]
    result[Col.YEAR] = result[Col.YEAR].astype(int)
    return result.reset_index(drop=True)
