import re
import unicodedata

import pandas as pd


def normalize_text(value: str) -> str:
    txt = str(value).strip()
    txt = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode("ascii")
    txt = txt.lower()
    txt = re.sub(r"[^a-z0-9]+", "_", txt).strip("_")
    return txt


def parse_swe_number(value: object) -> float | None:
    if pd.isna(value):
        return None
    s = str(value).strip().replace("\xa0", "").replace(" ", "")
    if s in {"", "-", "nan", "None"}:
        return None
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except Exception:
        return None
