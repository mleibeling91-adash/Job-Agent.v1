# Job-Agent

Full-Stack-Anwendung zur KI-gestützten Analyse von Stellenanzeigen. Nutzer fügen ihr Profil und eine Stellenanzeige ein und erhalten in Sekunden einen **Fit-Score**, Stärken, Lücken, gezielte Interview-Fragen sowie ein Anschreiben-Entwurf.

## Tech Stack

- **Frontend:** React, TypeScript, Vite
- **Backend:** Python 3.13, FastAPI, Uvicorn, Pydantic (Structured Outputs)
- **Datenbank:** SQLite (`job_agent.db`) für IP-basiertes Rate-Limiting & Admin-Verlauf
- **KI:** OpenAI API (`gpt-6-luna`)
- **Tests & Container:** `pytest`, `Dockerfile`

## Features

- Strukturierte Job-Analyse per OpenAI Structured Outputs (`Fit-Score`, Zusammenfassung, Stärken, Lücken, Interview-Fragen, Anschreiben [mit einem Button zum Kopieren])
- IP-basiertes Tageslimit für Gäste (max. 3 Anfragen pro Tag und IP)
- `ADMIN_KEY`-Schutz über den `X-Admin-Key`-Header (unbegrenzte Analysen + persistenter Verlauf über `/history`)
- Enter-/Button-Prüfung für den Admin-Key im Frontend
- Profil und Admin-Key werden lokal im Browser (`localStorage`) gespeichert
- Automatisierte Backend-Tests mit `pytest` (ohne echte OpenAI-Aufrufe)

## Projektstruktur

```text
Job-Agent/
├── Backend/
│   ├── main.py            # FastAPI-Routen, OpenAI-Integration & Auth
│   ├── db.py              # SQLite-Verbindung, Rate-Limit & Verlauf
│   ├── test_api.py        # pytest-Tests
│   ├── requirements.txt   # Python-Abhängigkeiten
│   └── Dockerfile         # Container-Build fürs Deployment
├── Frontend/
│   └── src/App.tsx        # React/TypeScript-Oberfläche
├── .gitignore
└── README.md