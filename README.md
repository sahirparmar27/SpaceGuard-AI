# SpaceGuard AI

**AI-Powered Space Weather Monitoring, Intelligence & Impact Awareness Platform**

SpaceGuard AI collects authentic real-time and recent space-weather telemetry from **NOAA Space Weather Prediction Center (SWPC)** and **NASA DONKI**, validates and normalizes every observation in UTC, and translates complex scientific measurements and alerts into clear, scientifically responsible explanations for students, educators, amateur astronomers, technology professionals, and the general public.

> **Live Demo & Submission Links**
> - **Frontend (Vercel):** *Add your deployed Vercel URL here after deployment*
> - **Backend API & Docs (Render):** *Add your deployed Render URL + `/docs` here*

---

## Problem Statement & Vision

The Sun periodically releases bursts of electromagnetic radiation (solar flares) and magnetized plasma (coronal mass ejections) that disturb Earth's space environment. While agencies like **NOAA SWPC** and **NASA** publish authoritative public telemetry, raw indices such as X-ray flux (`W/m²`), IMF `Bz` (`nT`), and planetary `Kp` are difficult for non-specialists to interpret—while social media often exaggerates storm risks.

**SpaceGuard AI** bridges this gap by translating live official space-weather data into understandable explanations and sector-specific impact guidance **without inventing threat scores or claiming to predict specific outages**.

---

## What Makes SpaceGuard AI Different?

| Aspect | Official Agency Portals | Generic Consumer Apps | **SpaceGuard AI** |
|---|---|---|---|
| **Readability** | Raw scientific metrics & text bulletins | Often clickbait / alarmist | **Technical precision + plain-language translation** |
| **Severity Rating** | Official G/R/S scales (technical) | Invented "1–100 danger scores" | **Strict NOAA G/R/S scales** (`Not classified` when none) |
| **Information Clarity** | Mixed operational feeds | Blurs facts & speculation | **Explicit `Observed` / `Forecast` / `Explained` badges** |
| **Impact Mapping** | Bulletin text only | Blanket outage claims | **5-sector assessment** distinguishing *possible* vs *not expected* |
| **Missing / Stale Data** | Blank entries or raw errors | Silently displays stale cache | **Explicit `Stale` notices & visible chart gaps** (`connectNulls={false}`) |
| **Education** | Separate static pages | None | **Interactive Sun–Earth diagram, glossary & quiz** |

---

## Core Modules Implemented

- **Module A — Space Weather Overview:** Displays simplified status (`Quiet`, `Unsettled`, `Active`, `Storm conditions` with disclaimer), official NOAA **G/R/S** scales, **Planetary Kp Index**, **DSCOVR/RTSW Solar Wind Speed & Density**, **IMF $B_z$**, **GOES Solar X-Ray Activity**, latest official NOAA alert interpretation, and separate observation vs. retrieval UTC timestamps.
- **Module B — Live Space Weather Event Feed:** Chronological feed combining NASA DONKI (`FLR`, `CME`, `GST`, `IPS`, `HSS`) and NOAA SWPC GOES X-ray flares (`xray-flares-7-day.json` fallback), filterable by category and searchable with an **Inspect & Explain** modal.
- **Module C — Intelligent Impact Explanation Engine:** Modular 4-stage Python pipeline (`Classification` → `Severity Interpretation` → `Technology Impact Mapping` → `Plain-Language Explanation`) covering **GPS & GNSS Systems**, **High-Frequency Radio Communication**, **Satellite Operations**, **Power Infrastructure**, and **Aviation & Polar Routes**.
- **Module D — Severity & Alert Intelligence:** Interactive explorer for official NOAA **G1–G5**, **R1–R5**, and **S1–S5** scales. Events without an official scale are honestly labeled `Not classified`.
- **Module E — Historical Activity & Timeline:** Interactive Recharts visualizations across **24h**, **7d**, and **30d** windows for Kp index, solar wind speed, GOES X-ray flux, and daily event counts—preserving sensor gaps without fabricating points.
- **Module F — Sun–Earth Science Learning Center:** Interactive 6-stage animated SVG diagram explaining solar activity, solar flares (~8 min), CMEs (1–4 days), solar wind, Earth's magnetosphere, and technology interactions.
- **Module G — Searchable Glossary:** 9 core terms (*Solar Flare*, *CME*, *Solar Wind*, *Magnetosphere*, *Geomagnetic Storm*, *Kp Index*, *IMF*, *Solar Radiation Storm*, *Radio Blackout*) with scientific definitions, simple explanations, and real-world relevance.
- **Module H — Interactive Educational Quiz:** 6-question multiple-choice quiz with instant feedback, scientific explanations, and progress/score tracking.

---

## System Architecture

```mermaid
flowchart TD
    A["NOAA SWPC JSON Feeds & NASA DONKI API"] --> B["Data Acquisition Layer (HTTPX + Bounded Retries + Timeouts)"]
    B --> C["Validation & UTC Normalization (Pydantic v2)"]
    C --> D["SQLite Storage & Freshness-Aware TTL Cache"]
    D --> E["4-Stage Python Interpretation Engine"]
    E --> F["FastAPI REST API (/api/*)"]
    F --> G["React + TypeScript + Tailwind + Recharts Dashboard"]
```

---

## Authentic Public Data Sources

- **NOAA Space Weather Prediction Center (SWPC)** *(no API key required)*:
  - Planetary K-Index (`/products/noaa-planetary-k-index.json`)
  - Real-Time Solar Wind Plasma (`/json/rtsw/rtsw_wind_1m.json`)
  - Real-Time Solar Wind Magnetometer (`/json/rtsw/rtsw_mag_1m.json`)
  - GOES Primary X-Ray Flux (`/json/goes/primary/xrays-7-day.json`)
  - GOES Primary X-Ray Flares (`/json/goes/primary/xray-flares-7-day.json`)
  - Official Alerts & Watches (`/products/alerts.json`)
  - Official NOAA Scales (`/products/noaa-scales.json`)
- **NASA DONKI (`api.nasa.gov/DONKI/`)** *(server-side `NASA_API_KEY` via `.env`)*:
  - Solar Flares (`FLR`), Coronal Mass Ejections (`CME`), Geomagnetic Storms (`GST`), Interplanetary Shocks (`IPS`), High-Speed Streams (`HSS`).

---

## REST API Endpoints

| Endpoint | Description |
|---|---|
| `GET /` | Redirects to interactive Swagger API docs (`/docs`) |
| `GET /api/health` | Service status, SQLite readiness, UTC timestamp, boolean key status |
| `GET /api/overview` | Status summary, 5 real-time telemetry cards, latest alert, NOAA scales, recent events |
| `GET /api/events` | Chronological event feed (`?category=...&limit=...`) |
| `GET /api/events/{event_id}` | Single event metadata + 4-stage explanation |
| `GET /api/alerts` | Official NOAA SWPC alerts with Observed/Forecast classification |
| `GET /api/scales` | Current NOAA G/R/S levels and official level 1–5 reference tables |
| `GET /api/impact-analysis` | Current geomagnetic interpretation & 5-sector technology breakdown |
| `GET /api/history` | Historical time series (`?window=24h\|7d\|30d`) with explicit missing-gap flags |

---

## Technology Stack

- **Frontend:** React 18, TypeScript, Vite 6, Tailwind CSS 3, Recharts 2, Lucide React
- **Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2, HTTPX, Pandas, NumPy
- **Storage & Caching:** SQLite (MVP persistence & TTL caching; PostgreSQL-ready design)
- **Testing:** `pytest` + `respx` (backend), `Vitest` + `@testing-library/react` (frontend)
- **Deployment:** Render (`render.yaml`) + Vercel (`frontend/vercel.json`)

---

## Local Setup & Execution

### 1. Configure Environment Variables
```powershell
Copy-Item .env.example .env
```
Open `.env` and set your free personal key from [api.nasa.gov](https://api.nasa.gov/):
```env
NASA_API_KEY=your_personal_nasa_key_here
```
*(Never commit `.env` or expose `NASA_API_KEY` in frontend code.)*

### 2. First-Time Dependency Setup
```powershell
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

### 3. Run Locally (One-Click or Manual)
- **One-Click (Windows):** Double-click `start-spaceguard.bat` (or run `.\start-spaceguard.bat` from the project root) to launch both servers and open `http://localhost:5173`.
- **Manual (Two Terminals):**
  - Terminal 1: `cd backend` → `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000`
  - Terminal 2: `cd frontend` → `npm run dev`
- **URLs:**
  - Dashboard: `http://localhost:5173`
  - API Swagger Docs: `http://127.0.0.1:8000/docs`

### 4. Run Automated Tests & Build
```powershell
# Backend tests (8 unit & integration tests)
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend tests & production build
cd ..\frontend
npm test
npm run build
```

---

## Cloud Deployment (Free Tier: Render + Vercel)

1. **Deploy Backend on Render:**
   - Create a **New Web Service** on [render.com](https://render.com/) connected to your GitHub repository (Render detects `render.yaml` automatically, or set Root Directory = `backend`, Build = `pip install -r requirements.txt`, Start = `uvicorn app.main:app --host 0.0.0.0 --port $PORT`).
   - Add Environment Variable: `NASA_API_KEY` = your personal NASA key.
   - After deploy, copy your Render URL (e.g., `https://spaceguard-ai-api.onrender.com`).
2. **Deploy Frontend on Vercel:**
   - Import the same GitHub repository on [vercel.com](https://vercel.com/) with **Root Directory** = `frontend`, Framework = `Vite`.
   - Add Environment Variable: `VITE_API_BASE_URL` = your Render backend URL (no trailing slash).
   - Deploy and copy your Vercel URL (e.g., `https://spaceguard-ai.vercel.app`).
3. **Update Backend CORS:**
   - In Render → Environment Variables, set `SPACEGUARD_CORS_ORIGINS` = `https://spaceguard-ai.vercel.app` (your exact Vercel URL) and save.

---

## Full Technical Documentation

See [docs/TECHNICAL_DOCUMENTATION.md](docs/TECHNICAL_DOCUMENTATION.md) for the complete Project Abstract, Problem Statement, Objectives, Data Flow Diagram (DFD), Use-Case Diagram, SQLite ER Schema, Module Descriptions, Testing Matrix, Future Scope, and Known Limitations.
