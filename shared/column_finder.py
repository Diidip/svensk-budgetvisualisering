from typing import Iterable

from shared.parsing import normalize_text


def find_col(columns: Iterable[str], candidates: list[str]) -> str | None:
    cols = list(columns)
    norm_map = {c: normalize_text(c) for c in cols}
    for cand in candidates:
        cand_norm = normalize_text(cand)
        for col, norm_col in norm_map.items():
            if norm_col == cand_norm:
                return col
    for cand in candidates:
        cand_norm = normalize_text(cand)
        for col, norm_col in norm_map.items():
            if cand_norm in norm_col:
                return col
    return None
