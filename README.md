# Svensk statsbudget — Dashboard

> Interaktiv Streamlit-app för att utforska svenska offentliga finanser:
> statens budget, kommuners och regioners nettokostnader.

## Sidor

| Sida | Innehåll | Källa |
|---|---|---|
| **Hem** | Startvy med länkkort till övriga sidor | — |
| **Staten** | Statsutgifter, statsinkomster och budgetbalans | Statskontoret |
| **Regioner** | Nettokostnader per region och verksamhetsområde | SCB OE0107D |
| **Kommuner** | Nettokostnader per kommun och verksamhetsområde | SCB OE0107B |
| **Om** | Källor, metodik och teknisk dokumentation | — |

## Funktioner

- **Treemap och sunburst** — tvånivåhierarki (kategori → underkategori)
- **Trender över tid** och år-över-år-förändringar (YoY)
- **Sammansättning** — andel av total som area-diagram
- **KPI-kort** — total, förändring och snitt för valt år
- **Datautforskare** — fullständig tabell med sortering och CSV-export
- **Filtrering** — per år, kategori och detaljkategori i sidopanel

## Datakällor

### Statskontoret
Statsutgifter (1997–2025, definitiva) och statsinkomster (2006–2025, preliminärt utfall).
Hämtas som öppna ZIP-arkiv med CSV-data — ingen API-nyckel krävs.

### SCB PxWeb API
| Tabell | Täckning | Enhet i rådata | Tidsperiod |
|---|---|---|---|
| OE0107B / KostnDR | 290 kommuner + Riket | tkr (×1 000 → SEK) | 2011–2025 |
| OE0107D / KostnDRLT | 21 regioner + Riket | Mkr (×1 000 000 → SEK) | 2007–2025 |

Kommundata cachas per vald kommun. Regiondata hämtas i ett anrop och filtreras lokalt.
Ingen API-nyckel krävs.

## Arkitektur

Feature-Sliced Design med strikt ett-vägs beroenderegel:

```
pages/  →  features/  →  entities/  →  data/  →  shared/
```

```
Sverige_statskostnad/
├── pages/
│   ├── 0_Hem.py
│   ├── 1_Staten.py
│   ├── 2_Regioner.py
│   ├── 3_Kommuner.py
│   └── 5_Om.py
├── features/
│   ├── budget_overview/     # treemap, sunburst, KPI-kort, stapeldiagram
│   ├── trend_analysis/      # trendkurvor, YoY-förändringar
│   ├── composition_view/    # andels-area-diagram
│   ├── balance_view/        # budgetbalans (inkomster − utgifter)
│   └── data_explorer/       # datatabell, CSV-export
├── entities/
│   └── budget.py            # Col-konstanter, aggregeringsfunktioner
├── data/
│   ├── repositories/        # staten.py, kommuner.py, regioner.py
│   └── sources/
│       ├── statskontoret/   # fetch, parse_csv, normalise_expenses/income
│       └── scb/             # fetch, parse_json, normalise_kommuner/regioner
└── shared/                  # formatering, filter-UI, återanvändbara komponenter
```

## Krav

- Python 3.10+
- `pip`
- Internetanslutning (data hämtas live från öppna API:er)
- (Valfritt) Docker Desktop

## Lokal körning

```powershell
# Klona och sätt upp miljö
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Starta
streamlit run main.py
```

Öppna [http://localhost:8501](http://localhost:8501).

## Docker

```powershell
# Bygg och starta (rekommenderas)
docker compose up --build

# Stoppa
docker compose down
```

Eller manuellt:

```powershell
docker build -t sverige-statskostnad:latest .
docker run --rm -p 8501:8501 sverige-statskostnad:latest
```


## Licens

MIT — se [LICENSE](LICENSE).
