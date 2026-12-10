<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:020617,50:1e1b4b,100:06b6d4&height=220&section=header&text=SPACEGUARD%20AI&fontSize=56&fontColor=e0f2fe&animation=fadeIn&desc=Space%20Weather%20Mission%20Control&descAlignY=62" alt="SpaceGuard AI" width="100%"/>

### 🛰️ AI-Powered Space Weather Monitoring, Intelligence & Impact Awareness Platform

![Python](https://img.shields.io/badge/Python-3.11+-0f172a?style=for-the-badge&logo=python&logoColor=22d3ee)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-0f172a?style=for-the-badge&logo=fastapi&logoColor=22d3ee)
![React](https://img.shields.io/badge/React-18-0f172a?style=for-the-badge&logo=react&logoColor=22d3ee)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-0f172a?style=for-the-badge&logo=typescript&logoColor=22d3ee)
![Data](https://img.shields.io/badge/Data-NOAA_%7C_NASA-0f172a?style=for-the-badge&logo=nasa&logoColor=22d3ee)

**[ 🚀 Launch ](#-ignition-sequence) · [ 🧩 Modules ](#-mission-modules) · [ 🧠 Architecture ](#-signal-pipeline) · [ 📡 API ](#-command-interface)**

</div>

---

## 🌌 Transmission

SpaceGuard AI collects authentic real-time and recent space-weather telemetry from **NOAA SWPC** and **NASA DONKI**, validates and normalizes every observation in UTC, and translates it into clear, scientifically responsible explanations for students, educators, amateur astronomers, technology professionals and the public.

| 🔗 Uplink | Address |
|---|---|
| **Frontend (Vercel)** | *Add your deployed Vercel URL here* |
| **Backend API & Docs (Render)** | *Add your deployed Render URL + `/docs` here* |

---

## ☀️ The Threat Signal

The Sun periodically releases bursts of radiation (**solar flares**) and magnetized plasma (**coronal mass ejections**) that disturb Earth's space environment. Raw indices such as X-ray flux (`W/m²`), IMF `Bz` (`nT`) and planetary `Kp` are hard for non-specialists to read, and social media often exaggerates storm risks.

> **Mission:** translate live official data into understandable explanations and sector-specific impact guidance, **without inventing threat scores or claiming to predict specific outages.**

### ⚡ Why SpaceGuard AI

| Aspect | Agency Portals | Consumer Apps | **🛰️ SpaceGuard AI** |
|---|---|---|---|
| **Readability** | Raw metrics & bulletins | Often alarmist | **Precision + plain language** |
| **Severity** | Official G/R/S scales | Invented danger scores | **Strict NOAA G/R/S** (`Not classified` when none) |
| **Clarity** | Mixed feeds | Blurs fact & speculation | **`Observed` / `Forecast` / `Explained` badges** |
| **Impact** | Bulletin text | Blanket outage claims | **5 sectors**, *possible* vs *not expected* |
| **Stale Data** | Blanks or errors | Silent stale cache | **`Stale` notices & visible chart gaps** |
| **Education** | Static pages | None | **Sun–Earth diagram, glossary & quiz** |

---

## 🧩 Mission Modules

| ID | Module | What it does |
|:-:|---|---|
| **A** | 🌍 **Overview Deck** | Status (`Quiet`, `Unsettled`, `Active`, `Storm conditions`, with disclaimer), NOAA G/R/S, Kp, solar wind speed & density, IMF Bz, GOES X-ray, latest alert, observation & retrieval UTC times |
| **B** | 📡 **Live Event Feed** | DONKI `FLR`, `CME`, `GST`, `IPS`, `HSS` plus GOES flares (fallback); filter, search, **Inspect & Explain** |
| **C** | 🧠 **Impact Engine** | `Classification → Severity → Impact Mapping → Plain Language` for GPS/GNSS, HF radio, satellites, power and aviation/polar routes |
| **D** | 🚨 **Alert Intelligence** | Explorer for NOAA **G1–G5**, **R1–R5**, **S1–S5** |
| **E** | 📈 **Time Machine** | **24h / 7d / 30d** charts for Kp, wind speed, X-ray flux and daily events; sensor gaps preserved |
| **F** | 🪐 **Sun–Earth Lab** | 6-stage animated SVG: solar activity, flares (~8 min), CMEs (1–4 days), solar wind, magnetosphere, technology |
| **G** | 📖 **Codex** | Searchable glossary: Solar Flare, CME, Solar Wind, Magnetosphere, Geomagnetic Storm, Kp Index, IMF, Solar Radiation Storm, Radio Blackout |
| **H** | 🎯 **Cadet Quiz** | 6 questions with instant feedback, explanations and score tracking |

---

## 🧠 Signal Pipeline

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0f172a','primaryTextColor':'#e0f2fe','primaryBorderColor':'#22d3ee','lineColor':'#a78bfa'}}}%%
flowchart TD
    A["☀️ NOAA SWPC Feeds & NASA DONKI API"] --> B["📡 Acquisition: HTTPX, retries, timeouts"]
    B --> C["🛡️ Validation & UTC: Pydantic v2"]
    C --> D["💾 SQLite & TTL Cache"]
    D --> E["🧠 4-Stage Interpretation Engine"]
    E --> F["⚡ FastAPI REST API"]
    F --> G["🖥️ React Dashboard"]
```

---

## 🛰️ Telemetry Sources

**NOAA SWPC** *(no API key required)*

| Signal | Feed |
|---|---|
| Planetary K-Index | `/products/noaa-planetary-k-index.json` |
| Solar Wind Plasma | `/json/rtsw/rtsw_wind_1m.json` |
| Solar Wind Magnetometer | `/json/rtsw/rtsw_mag_1m.json` |
| GOES X-Ray Flux | `/json/goes/primary/xrays-7-day.json` |
| GOES X-Ray Flares | `/json/goes/primary/xray-flares-7-day.json` |
| Alerts & Watches | `/products/alerts.json` |
| NOAA Scales | `/products/noaa-scales.json` |

**NASA DONKI** (`api.nasa.gov/DONKI/`, server-side `NASA_API_KEY`): `FLR` · `CME` · `GST` · `IPS` · `HSS`

---

## 📟 Command Interface

| Endpoint | Returns |
|---|---|
| `GET /` | Redirect to Swagger docs (`/docs`) |
| `GET /api/health` | Service status, SQLite readiness, UTC time, key status |
| `GET /api/overview` | Status, 5 telemetry cards, latest alert, scales, recent events |
| `GET /api/events` | Event feed (`?category=...&limit=...`) |
| `GET /api/events/{event_id}` | Event metadata + 4-stage explanation |
| `GET /api/alerts` | NOAA alerts, Observed/Forecast |
| `GET /api/scales` | Current G/R/S levels and reference tables |
| `GET /api/impact-analysis` | Geomagnetic interpretation & 5-sector breakdown |
| `GET /api/history` | Time series (`?window=24h\|7d\|30d`) with gap flags |

---

## ⚙️ Tech Core

| Layer | Stack |
|---|---|
| **Frontend** | React 18, TypeScript, Vite 6, Tailwind CSS 3, Recharts 2, Lucide React |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2, HTTPX, Pandas, NumPy |
| **Storage** | SQLite with TTL caching (PostgreSQL-ready design) |
| **Testing** | `pytest` + `respx`, `Vitest` + `@testing-library/react` |
| **Deployment** | Render (`render.yaml`) + Vercel (`frontend/vercel.json`) |

---

## 🚀 Ignition Sequence

**1. Configure environment**
```powershell
Copy-Item .env.example .env
```
Set your free key from [api.nasa.gov](https://api.nasa.gov/) in `.env`:
```env
NASA_API_KEY=your_personal_nasa_key_here
```
> ⚠️ Never commit `.env` or expose `NASA_API_KEY` in frontend code.

**2. Install dependencies**
```powershell
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

**3. Launch**
- **One-click (Windows):** run `.\start-spaceguard.bat` from the project root.
- **Manual, terminal 1:** `cd backend`, then `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000`
- **Manual, terminal 2:** `cd frontend`, then `npm run dev`
- Dashboard: `http://localhost:5173` · API docs: `http://127.0.0.1:8000/docs`

**4. Pre-flight checks** (from the project root)
```powershell
# Backend tests (8 unit & integration tests)
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend tests & build
cd ..\frontend
npm test
npm run build
```

---

## ☁️ Deploy to Orbit (Render + Vercel free tier)

1. **Backend on Render:** create a **New Web Service** from your GitHub repo. Render detects `render.yaml`, or set Root = `backend`, Build = `pip install -r requirements.txt`, Start = `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Add `NASA_API_KEY` and copy the URL.
2. **Frontend on Vercel:** import the repo with Root = `frontend`, Framework = `Vite`. Add `VITE_API_BASE_URL` = your Render URL (no trailing slash), then deploy.
3. **CORS:** in Render, set `SPACEGUARD_CORS_ORIGINS` to your exact Vercel URL and save.

---

## 📚 Flight Manual

[Technical Documentation](docs/TECHNICAL_DOCUMENTATION.md): abstract, problem statement, objectives, DFD, use-case diagram, SQLite ER schema, modules, testing matrix, future scope and limitations.

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:06b6d4,50:1e1b4b,100:020617&height=100&section=footer" alt="" width="100%"/>

**Watching the Sun, explaining the signal.** 🌠

</div>
