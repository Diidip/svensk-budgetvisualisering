import pandas as pd


def extract_labels(metadata: dict, variable_code: str) -> dict[str, str]:
    """Return {code: label} for one variable from a PxWeb metadata response."""
    for var in metadata.get("variables", []):
        if var["code"] == variable_code:
            return dict(zip(var["values"], var["valueTexts"]))
    return {}


def parse(response: dict) -> pd.DataFrame:
    """Convert a PxWeb JSON data response to a flat DataFrame."""
    columns = response.get("columns", [])
    data = response.get("data", [])
    if not data:
        return pd.DataFrame()

    dim_codes = [c["code"] for c in columns if c["type"] in ("d", "t")]
    val_codes = [c["code"] for c in columns if c["type"] == "c"]

    rows = []
    for item in data:
        row = dict(zip(dim_codes, item["key"]))
        if len(val_codes) == 1:
            row["Value"] = item["values"][0]
        else:
            for code, v in zip(val_codes, item["values"]):
                row[code] = v
        rows.append(row)

    return pd.DataFrame(rows)
