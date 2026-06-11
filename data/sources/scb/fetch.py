import requests

KOMMUNER_URL = "https://api.scb.se/OV0104/v1/doris/sv/ssd/OE/OE0107/OE0107B/KostnDR"
REGIONER_URL = "https://api.scb.se/OV0104/v1/doris/sv/ssd/OE/OE0107/OE0107D/KostnDRLT"

# Nettokostnad content codes
_NETTOKOSTNAD_KOMMUNER = "0000005X"
_NETTOKOSTNAD_REGIONER = "000000A7"


def _get(url: str) -> dict:
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.json()


def _post(url: str, query: dict) -> dict:
    r = requests.post(url, json=query, timeout=120)
    r.raise_for_status()
    return r.json()


def fetch_kommuner_metadata() -> dict:
    return _get(KOMMUNER_URL)


def fetch_regioner_metadata() -> dict:
    return _get(REGIONER_URL)


def fetch_kommuner(region_codes: list[str]) -> dict:
    query = {
        "query": [
            {"code": "Region", "selection": {"filter": "item", "values": region_codes}},
            {"code": "Verksomrkom", "selection": {"filter": "all", "values": ["*"]}},
            {
                "code": "ContentsCode",
                "selection": {"filter": "item", "values": [_NETTOKOSTNAD_KOMMUNER]},
            },
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    }
    return _post(KOMMUNER_URL, query)


def fetch_regioner() -> dict:
    query = {
        "query": [
            {"code": "Region", "selection": {"filter": "all", "values": ["*"]}},
            {"code": "Verksomrkom", "selection": {"filter": "all", "values": ["*"]}},
            {
                "code": "ContentsCode",
                "selection": {"filter": "item", "values": [_NETTOKOSTNAD_REGIONER]},
            },
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    }
    return _post(REGIONER_URL, query)
