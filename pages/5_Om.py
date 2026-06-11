import streamlit as st

from shared.components.page_header import render_page_header

render_page_header("Om dashboarden", "Källor, metodik och teknisk information")

tab1, tab2, tab3 = st.tabs(["Datakällor", "Metodik", "Teknisk stack"])

with tab1:
    st.subheader("Statskontoret – Årsutfall")
    st.markdown("""
Alla budgetdata hämtas från **Statskontorets öppna API** som ZIP-filer med CSV-data.
Ingen API-nyckel krävs — datan är öppet tillgänglig.
    """)

    st.dataframe(
        {
            "Dataset": ["Statsutgifter", "Statsinkomster"],
            "Tidsperiod": ["1997–2025", "2006–2025"],
            "Status": ["Definitiv", "Preliminär (1:a prelim.)"],
            "Uppdatering": ["Årsvis, ca juni", "Årsvis, ca mars"],
        },
        hide_index=True,
        width="stretch",
    )

    st.info(
        "Inkomsterna för det senaste året är ett **första preliminärt utfall** "
        "och kan komma att revideras när definitiva siffror publiceras."
    )

    st.subheader("SCB PxWeb – Kommuner och regioner")
    st.markdown("""
Kommunal och regional ekonomi hämtas från **SCBs PxWeb-API** (OE0107).
Ingen API-nyckel krävs.
    """)

    st.dataframe(
        {
            "Tabell": ["OE0107B/KostnDR", "OE0107D/KostnDRLT"],
            "Sida": ["Kommuner", "Regioner"],
            "Enhet i rådata": ["tkr (tusen SEK)", "Mkr (miljoner SEK)"],
            "Mått": ["Nettokostnad", "Nettokostnader inkl. läkemedel"],
            "Kategorier": ["7 verksamhetsområden", "10 verksamhetsområden"],
            "Tidsperiod": ["2011–2025", "2007–2025"],
            "Täckning": ["290 kommuner + Riket", "21 regioner + Riket"],
        },
        hide_index=True,
        width="stretch",
    )

    st.info(
        "Kommundata hämtas per vald kommun (cachad). "
        "Regiondata hämtas i ett anrop för alla regioner och filtreras lokalt.\n\n"
        "**Detaljeringsnivå regioner:** SCBs regionkoder har delvis ofullständig täckning för "
        "underkategorier. Underkategorier visas med en *'Övrigt: …'*-rad för resterande belopp "
        "för att hålla summorna korrekta. Kategorier utan underkoder (t.ex. Tandvård, Kultur) "
        "visas som enstaka poster."
    )

with tab2:
    st.subheader("Belopp och enheter")
    st.markdown("""
Alla belopp är i **svenska kronor (SEK)**:

| Visning | Värde |
|---|---|
| `1 244 mdkr` | 1 244 miljarder kronor (×10¹²) |
| `48 mnkr` | 48 miljoner kronor (×10⁶) |

Statskontorets rådata är i **SEK**. SCBs kommundata är i **tkr** (×1 000 → SEK). SCBs regiondata är i **Mkr** (×1 000 000 → SEK). Omräkning sker automatiskt vid inläsning.
    """)

    st.subheader("Summeringsrader och budgettekniska poster")
    st.markdown("""
Statskontorets utgiftsdata innehåller poster som inte är faktiska anslagsposter och
som **döljs som standard** för att undvika dubbelräkning och missvisande balansberäkning:

| Post | Skäl |
|---|---|
| Utgiftstak | Aggregerad takpost, inte ett anslag |
| Marginal till utgiftstaket | Aggregerad takpost, inte ett anslag |
| Kassamässig korrigering | Periodiseringsjustering |
| Riksgäldskontorets nettoutlåning | Finansiell post, inte konsumtion |
| Ålderspensionssystemet vid sidan av statens budget | Se not nedan |

**Not om pensionssystemet:** Statskontorets inkomstfil netterar ut pensionsavgifterna via
"Avgående poster, skatter till andra sektorer" (−1 279 mdkr 2024), men utgiftsfilen redovisar
pensionssystemets utbetalningar (ca 366 mdkr/år) som ett eget utgiftsområde.
Att inkludera enbart utgiftssidan skapar en artificiell belastning på budgetbalansen med ~366 mdkr.
Exkluderas posten stämmer balansen med ESVs officiella siffror (±50 mdkr).

Posterna kan aktiveras via togglen **"Inkludera summeringsrader"** i sidopanelen på Staten-sidan.
    """)

    st.subheader("Budgetbalans")
    st.markdown("""
Budgetbalansen beräknas som:

```
Balans = Inkomster − Utgifter
```

- **Positivt värde** → budgetöverskott
- **Negativt värde** → budgetunderskott

Inkomster och utgifter kommer från separata datakällor med olika tidsperioder (inkomster
från 2006, utgifter från 1997). Balansen beräknas enbart för år där **båda källorna** har data.
    """)

with tab3:
    st.subheader("Teknisk stack")
    st.dataframe(
        {
            "Komponent": ["Python", "Streamlit", "Plotly", "Pandas", "Requests"],
            "Version": ["3.12", "≥ 1.36", "≥ 5.22", "≥ 2.2", "≥ 2.32"],
            "Syfte": [
                "Språk",
                "Webb-ramverk och UI",
                "Interaktiva diagram",
                "Databearbetning",
                "HTTP-hämtning av ZIP-filer",
            ],
        },
        hide_index=True,
        width="stretch",
    )

    st.subheader("Arkitektur")
    st.markdown("""
Kodbasen följer en **Feature-Sliced Design** med strikt ett-vägs beroenderegel:

```
pages/  →  features/  →  entities/  →  data/  →  shared/
```

| Lager | Ansvar |
|---|---|
| `data/` | HTTP, ZIP, CSV-parsning, normalisering — all I/O |
| `entities/` | Kolumnnamnskonstanter (`Col`), rena aggregeringsfunktioner |
| `features/` | Diagramrendering — tar in DataFrame, producerar chart |
| `shared/` | Formatering, parsning, UI-komponenter utan domänberoenden |
| `pages/` | Orkestrering — max 60 rader per fil, inga beräkningar |
    """)
