import zipfile
from io import BytesIO

import requests

EXPENSE_ZIP_URL = (
    "https://www.statskontoret.se/OpenDataArsUtfallPage/GetFile"
    "?documentType=Utgift"
    "&fileType=Zip"
    "&fileName=%C3%85rsutfall%20utgifter%201997%20-%202025,%20definitivt.zip"
    "&Year=2025"
    "&month=0"
    "&status=Definitiv"
)

INCOME_ZIP_URL = (
    "https://www.statskontoret.se/OpenDataArsUtfallPage/GetFile"
    "?documentType=Inkomst"
    "&fileType=Zip"
    "&fileName=%C3%85rsutfall%20inkomster%202006%20-%202025,%20%20f%C3%B6rsta%20prelimin%C3%A4ra.zip"
    "&Year=2025"
    "&month=0"
    "&status=Prelimin%C3%A4r%201"
)


def _download_zip(url: str) -> tuple[list[bytes], list[str]]:
    response = requests.get(url, timeout=90)
    response.raise_for_status()
    raw_files: list[bytes] = []
    file_names: list[str] = []
    with zipfile.ZipFile(BytesIO(response.content)) as zf:
        csv_files = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if not csv_files:
            raise ValueError("Inga CSV-filer hittades i ZIP-arkivet.")
        for name in csv_files:
            with zf.open(name) as f:
                raw_files.append(f.read())
            file_names.append(name)
    return raw_files, file_names


def download_expenses() -> tuple[list[bytes], list[str]]:
    return _download_zip(EXPENSE_ZIP_URL)


def download_income() -> tuple[list[bytes], list[str]]:
    return _download_zip(INCOME_ZIP_URL)
