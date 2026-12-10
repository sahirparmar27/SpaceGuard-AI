# SpaceGuard AI

**AI-Powered Space Weather Monitoring, Intelligence & Impact Awareness Platform**

SpaceGuard AI aggregates authentic real-time and recent space-weather telemetry from **NOAA Space Weather Prediction Center (SWPC)** and **NASA DONKI**, validates and normalizes every observation in UTC, and translates technical indices into clear, scientifically responsible explanations for students, educators, researchers, and technology professionals.

---

## Key Capabilities

- **Space Weather Overview (Module A):** Displays simplified status (`Quiet`, `Unsettled`, `Active`, `Storm conditions`) alongside official NOAA G/R/S scales, Planetary Kp index, DSCOVR solar wind speed & density, IMF $B_z$, GOES solar X-ray flux, latest official NOAA alert, and separate observation vs. retrieval timestamps.
- **Live Space Weather Event Feed (Module B):** Chronological NASA DONKI detections (`FLR`, `CME`, `GST`, `IPS`, `HSS`) with category filters, search, and detailed inspection views.
- **Intelligent Impact Explanation Engine (Module C):** Modular 4-stage Python pipeline (`Classification` → `Official Severity` → `Technology Impact Mapping` → `Plain-Language Explanation`) covering GPS/GNSS, HF radio, satellite operations, power infrastructure, and aviation/polar routes—distinguishing *possible* from *confirmed* effects without inventing probabilities or predicting outages.
- **Official Severity & Scale Intelligence (Module D):** Dedicated NOAA G1–G5, R1–R5, and S1–S5 visualizations; events without an official severity scale are explicitly labeled `Not classified`.
- **Historical Activity & Timeline (Module E):** Interactive Recharts visualizations for 24h, 7d, and 30d windows that explicitly preserve missing sensor intervals (`connectNulls={false}`) rather than fabricating data.
- **Sun-Earth Learning Center, Glossary & Quiz (Modules F, G, H):** Interactive 6-stage SVG Sun-to-Earth diagram, searchable 9-term glossary, and interactive multiple-choice quiz with instant explanations.

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, HTTPX, Pandas, NumPy
- **Database & Cache:** SQLite (MVP persistence & TTL caching; PostgreSQL-ready architecture)
- **Testing:** `pytest` + `respx` (backend), `Vitest` + Testing Library (frontend)
- **Deployment:** Vercel (frontend) + Render (backend)

---

## Project Structure

```text
spaceguard-ai/
├── .env.example
├── .gitignore
├── README.md
├── render.yaml
├── docs/
│   └── TECHNICAL_DOCUMENTATION.md
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/routes.py
│   │   ├── db/database.py
│   │   ├── engine/
│   │   │   ├── classification.py
│   │   │   ├── severity.py
│   │   │   ├── impact_mapping.py
│   │   │   └── explainer.py
│   │   ├── models/schemas.py
│   │   └── services/
│   │       ├── http_client.py
│   │       ├── noaa_client.py
│   │       ├── nasa_client.py
│   │       └── aggregator.py
│   └── tests/test_spaceguard.py
└── frontend/
    ├── package.json
    ├── vercel.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── api/client.ts
        ├── data/education.ts
        ├── types/spaceWeather.ts
        ├── components/
        └── test/App.test.tsx
```

---

## Quickstart Installation & Execution

### 1. Configure Environment Variables
Copy `.env.example` to `.env` inside `spaceguard-ai/`:
```powershell
Copy-Item .env.example .env
```
Edit `.env` to add your NASA API key (`NASA_API_KEY=...`, free at https://api.nasa.gov/; defaults to `DEMO_KEY` with lower rate limits). **Never commit `.env` or expose `NASA_API_KEY` in frontend code.**

### 2. Run the Backend (FastAPI)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs will be available at `http://127.0.0.1:8000/docs`.

### 3. Run the Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

### 4. Run Tests & Production Build
```powershell
# Backend tests
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend tests & build
cd ..\frontend
npm test
npm run build
```

---

## Full Technical Documentation

See [docs/TECHNICAL_DOCUMENTATION.md](docs/TECHNICAL_DOCUMENTATION.md) for:
- Project Abstract, Problem Statement, and Objectives
- System Architecture, Data Flow Diagram (DFD), Use-Case Diagram, and SQLite ER Schema
- Complete REST API Reference & Module Descriptions
- Testing Matrix, Vercel/Render Deployment Guide, Future Scope, and Known Limitations
