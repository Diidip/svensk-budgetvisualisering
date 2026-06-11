from io import BytesIO

import pandas as pd


def _pick_best_parse(raw_bytes: bytes) -> pd.DataFrame | None:
    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin1"]
    separators = [";", "\t", ","]
    best_df = None
    best_score = -1
    for enc in encodings:
        for sep in separators:
            try:
                trial = pd.read_csv(
                    BytesIO(raw_bytes),
                    sep=sep,
                    encoding=enc,
                    engine="python",
                    on_bad_lines="skip",
                )
                if trial is None or trial.empty:
                    continue
                score = (trial.shape[0] * 10) + trial.shape[1]
                if score > best_score:
                    best_df = trial
                    best_score = score
            except Exception:
                continue
    return best_df


def parse(raw_files: list[bytes], file_names: list[str]) -> tuple[pd.DataFrame, list[str]]:
    frames: list[pd.DataFrame] = []
    loaded: list[str] = []
    for raw, name in zip(raw_files, file_names):
        df = _pick_best_parse(raw)
        if df is not None and not df.empty:
            df["__source_file__"] = name
            frames.append(df)
            loaded.append(name)
    if not frames:
        raise ValueError("Kunde inte läsa någon CSV-fil i ZIP-arkivet.")
    return pd.concat(frames, ignore_index=True, sort=False), loaded
