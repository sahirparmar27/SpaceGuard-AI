# SpaceGuard AI — Complete Technical Documentation

## 1. Project Abstract
SpaceGuard AI is an AI-assisted space-weather monitoring, interpretation, and public-awareness web platform. While agencies such as NOAA SWPC and NASA DONKI publish authoritative scientific telemetry and alerts, raw measurements—such as solar X-ray flux in $W/m^2$, DSCOVR solar wind speed, interplanetary magnetic field $B_z$, and Kp indices—are difficult for non-specialists to interpret. SpaceGuard AI acquires real-time and recent historical records from official public endpoints, normalizes timestamps to UTC, caches results responsibly in SQLite, and uses a modular Python interpretation engine to explain what each event means, distinguish *Observed* vs. *Forecast* vs. *Explained* information, and map official NOAA scales to potential technological considerations without exaggerating risks.

---

## 2. Problem Statement
1. Official space-weather feeds are scattered across specialized endpoints (GOES X-rays, DSCOVR L1 plasma/magnetometer, planetary Kp tables, NASA DONKI event logs, and operational text bulletins).
2. Technical bulletins use specialized jargon (`M2.5`, `Bz -8.2 nT`, `G3 Watch`) without clear explanations for students, educators, or general users.
3. Informal web dashboards frequently sensationalize solar events, invent composite threat scores, or hide sensor outages and stale data behind silent fallbacks.

---

## 3. Objectives
- Acquire and validate authentic space-weather telemetry from NOAA SWPC and NASA DONKI.
- Preserve strict provenance: display original source, observation/issue timestamp, and retrieval timestamp separately.
- Translate technical alerts and measurements into transparent, non-alarmist explanations linked to official NOAA G-, R-, and S-scales.
- Map official severity classifications to potential infrastructure impacts across 5 sectors while clearly stating uncertainty.
- Provide interactive historical timelines (24h, 7d, 30d) that expose missing data gaps rather than fabricating values.
- Educate users via an interactive Sun-Earth pipeline diagram, searchable glossary, and quiz.

---

## 4. System Architecture

```mermaid
flowchart TD
    A["NOAA SWPC JSON Feeds & NASA DONKI API"] --> B["Data Acquisition Layer (HTTPX + Retries + Timeouts)"]
    B --> C["Validation & UTC Normalization (Pydantic v2)"]
    C --> D["SQLite Storage & Freshness-Aware TTL Cache"]
    D --> E["Event Classification Engine"]
    E --> F["Official Severity Interpretation Engine (G/R/S)"]
    F --> G["Technology Impact Mapping Engine (5 Sectors)"]
    G --> H["Plain Language Explanation Engine"]
    H --> I["FastAPI REST API (/api/*)"]
    I --> J["React + TypeScript + Recharts Dashboard"]
    J --> K["Monitoring, Impact Analysis & Learning Modules"]
```

---

## 5. Data Flow Diagram (DFD)

```mermaid
flowchart LR
    U[User / Educator / Researcher] -->|Selects Dashboard / Filter / Window| FE[React Frontend]
    FE -->|GET /api/overview, /events, /history, /impact-analysis| API[FastAPI Router]
    API -->|Check TTL Cache| DB[(SQLite: api_cache, events, observation_snapshots)]
    DB -->|Cache Hit Fresh| API
    API -->|Cache Miss or Expired| ACQ[NOAA & NASA Clients]
    ACQ -->|HTTPS GET| EXT[(NOAA SWPC & NASA DONKI)]
    EXT -->|JSON Payloads| ACQ
    ACQ -->|Validate & UTC Normalize| DB
    ACQ -->|On Failure + Expired Cache| STALE[Return Stale Cache + Warning]
    ACQ -->|Normalized Data| ENG[4-Stage Interpretation Engine]
    ENG -->|Structured JSON + Provenance| API
    API -->|JSON Response| FE
```

---

## 6. Use-Case Diagram

```mermaid
flowchart LR
    Student([Student / Enthusiast])
    Educator([Science Educator])
    TechPro([Technology Professional])

    Student --> UC1((Check Current Space Weather Status))
    Student --> UC2((Explore Sun-Earth Diagram & Glossary))
    Student --> UC3((Take Interactive Quiz))
    Educator --> UC2
    Educator --> UC4((Inspect Historical 24h/7d/30d Charts))
    TechPro --> UC1
    TechPro --> UC5((Read Official NOAA Alerts & G/R/S Scales))
    TechPro --> UC6((Review 5-Sector Technology Impact Notes))
```

---

## 7. Database Schema / ER Diagram

SpaceGuard AI uses SQLite (`backend/app/db/database.py`) for TTL response caching and persistent observation/event archiving (supporting seamless migration to PostgreSQL if scaled).

```mermaid
erDiagram
    API_CACHE {
        TEXT cache_key PK
        TEXT source_name
        TEXT payload_json
        TEXT retrieved_at
        TEXT latest_observation_time
        TEXT expires_at
    }
    SPACE_WEATHER_EVENTS {
        TEXT event_id PK
        TEXT category
        TEXT source
        TEXT start_time
        TEXT end_time
        TEXT official_classification
        TEXT payload_json
        TEXT retrieved_at
    }
    OBSERVATION_SNAPSHOTS {
        INTEGER id PK
        TEXT metric_type
        TEXT observed_at
        REAL value
        TEXT unit
        TEXT source
        TEXT metadata_json
        TEXT retrieved_at
    }
```

---

## 8. REST API Documentation

Base URL (local): `http://127.0.0.1:8000` (interactive Swagger UI at `/docs`).

| Endpoint | Method | Query Params | Description |
|---|---|---|---|
| `/api/health` | `GET` | — | Returns service status, DB readiness, UTC time, and boolean `nasa_api_key_configured` (never returns the key). |
| `/api/overview` | `GET` | — | Returns simplified status, 5 real-time telemetry metrics, latest NOAA alert with explanation, G/R/S scales, recent DONKI events, and source freshness metadata. |
| `/api/events` | `GET` | `category`, `limit` | Returns chronological normalized events across Solar Flares, CMEs, Geomagnetic Storms, and Solar Wind Events. |
| `/api/events/{event_id}` | `GET` | — | Returns full technical metadata and plain-language explanation for a single event. |
| `/api/alerts` | `GET` | `limit` | Returns official NOAA SWPC operational alerts with Observed/Forecast tagging and simplified explanation. |
| `/api/scales` | `GET` | — | Returns current NOAA G, R, S levels and official level 1–5 reference tables. |
| `/api/impact-analysis` | `GET` | — | Returns current geomagnetic interpretation and 5-sector technology assessment. |
| `/api/history` | `GET` | `window` (`24h` \| `7d` \| `30d`) | Returns Kp, solar wind speed, X-ray flux, and daily DONKI event counts while preserving missing sensor gaps (`missing: true`, `value: null`). |

---

## 9. Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, TypeScript, Vite 6, Tailwind CSS 3, Recharts 2, Lucide React |
| Backend | Python 3.11, FastAPI, Uvicorn, Pydantic v2, pydantic-settings |
| Data & HTTP | HTTPX (async), Pandas, NumPy, SQLite3 |
| Testing | pytest, pytest-asyncio, respx, Vitest, @testing-library/react |

---

## 10. Module Descriptions

- **`backend/app/config.py`**: Typed environment-variable loading (`NASA_API_KEY`, cache TTL, CORS origins, timeouts).
- **`backend/app/db/database.py`**: SQLite schema initialization, UTC timestamp parsing/normalization, TTL cache reads/writes, and snapshot/event upserts.
- **`backend/app/services/http_client.py`**: Resilient async JSON fetcher with bounded retries, HTTP 429 handling, API-key URL redaction, and stale-cache fallback.
- **`backend/app/services/noaa_client.py` & `nasa_client.py`**: Upstream adapters for NOAA SWPC (`kp`, `plasma-7-day`, `mag-7-day`, `xrays-7-day`, `alerts`, `noaa-scales`) and NASA DONKI (`FLR`, `CME`, `GST`, `IPS`, `HSS`).
- **`backend/app/engine/classification.py`**: Normalizes heterogeneous NASA/NOAA records into unified event schemas without merging distinct physical scales.
- **`backend/app/engine/severity.py`**: Official NOAA G/R/S mapping, GOES flare thresholds, and simplified overview status computation.
- **`backend/app/engine/impact_mapping.py`**: Sector-specific impact mapping across GPS/GNSS, HF Radio, Satellite Operations, Power Infrastructure, and Aviation/Polar Routes.
- **`backend/app/engine/explainer.py`**: Generates structured plain-language + technical explanations with confidence/uncertainty notes and source citations.
- **`frontend/src/components/`**: Modular views for Overview, Live Events (+ detail modal), Impact & Severity, Historical Charts, Sun-Earth Learning Center/Glossary/Quiz, and About/Feed Status.

---

## 11. Testing Documentation

- **Backend (`backend/tests/test_spaceguard.py`)**:
  - Timestamp normalization & invalid timestamp rejection (`test_timestamp_normalization_and_invalid_timestamps`)
  - Official NOAA G/R/S classification & `"Not classified"` handling (`test_severity_classification_and_unclassified`)
  - Non-overclaiming impact rules across sectors (`test_impact_explanation_rules_never_overclaim`)
  - Missing fields & malformed payload resilience (`test_missing_data_handling_in_normalization`)
  - API key redaction in logs/errors (`test_credential_security_redaction`)
  - End-to-end API integration, category filtering, and missing-gap preservation (`test_api_integration_filtering_and_history_gaps`)
  - Upstream failure handling & explicit `stale`/`unavailable` degradation (`test_api_failure_and_stale_cache_fallback`)
- **Frontend (`frontend/src/test/App.test.tsx`)**:
  - Overview metric rendering, UTC timestamps, and Forecast/Explained badge display
  - Learn tab navigation, glossary filtering, and interactive quiz feedback

---

## 12. Installation & Deployment Guide

### Local Installation
See `README.md` for step-by-step backend and frontend setup commands.

### Production Deployment (Render + Vercel)
1. **Backend on Render:**
   - Connect the repository and use `render.yaml` (rootDir: `backend`, build: `pip install -r requirements.txt`, start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`).
   - Set environment variables in Render Dashboard: `NASA_API_KEY` (secret) and `SPACEGUARD_CORS_ORIGINS` (your Vercel URL, e.g. `https://spaceguard-ai.vercel.app`).
2. **Frontend on Vercel:**
   - Import the repository with Root Directory set to `frontend`.
   - Framework Preset: `Vite`, Build Command: `npm run build`, Output Directory: `dist`.
   - Set environment variable `VITE_API_BASE_URL` to your deployed Render backend URL.

---

## 13. Future Scope
- PostgreSQL + TimescaleDB backend storage for multi-year high-cadence L1 solar-wind archives.
- Transparent, peer-reviewed ML exploratory models (e.g., anomaly detection on DSCOVR solar-wind streams or Kp-threshold classification baselines with documented temporal cross-validation and leakage prevention).
- Multi-language plain-language summaries for international educators and students.
- Optional user-configurable alert threshold webhooks.

---

## 14. Known Limitations
- **NASA `DEMO_KEY` Rate Limits:** Without a personal `NASA_API_KEY` in `.env`, NASA DONKI allows ~30 requests/hour and 50 requests/day per IP; caching mitigates repeated calls, and NOAA SWPC feeds continue operating independently.
- **30-Day High-Cadence Telemetry:** Live NOAA SWPC JSON products cover up to 7 days; the 30-day chart combines NASA DONKI's 30-day event archive with NOAA snapshots accumulated in SQLite over time.
- **No Predictive Outage Claims:** SpaceGuard AI interprets official classifications and documented physical effects; it cannot predict localized utility outages or spacecraft anomalies.
