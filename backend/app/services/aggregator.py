"""Coordinates NOAA SWPC & NASA DONKI acquisition, interpretation, and historical series."""

import asyncio
from collections import defaultdict
from datetime import timedelta
from typing import Any, Dict, List, Literal, Optional, Tuple
import httpx
import numpy as np
import pandas as pd

from app.config import Settings
from app.db.database import DatabaseManager, parse_utc_iso, utc_now, utc_now_iso
from app.engine.classification import (
    normalize_donki_events,
    normalize_noaa_alerts,
    normalize_noaa_flares,
)
from app.engine.explainer import explain_geomagnetic_condition
from app.engine.severity import (
    build_noaa_scales_list,
    compute_simplified_dashboard_status,
    get_scale_reference_tables,
    kp_to_g_scale,
    xray_flux_to_flare_class,
)
from app.models.schemas import (
    AlertsResponse,
    EventFrequencyPoint,
    EventsResponse,
    HistoryResponse,
    ImpactAnalysisResponse,
    MetricCardData,
    OverviewResponse,
    ScalesResponse,
    SourceStatus,
    SpaceWeatherEvent,
    TimeSeriesPoint,
)
from app.services.http_client import aggregate_freshness
from app.services.nasa_client import NASADONKIClient
from app.services.noaa_client import NOAASWPCClient


def _latest_non_null(
    rows: List[Dict[str, Any]], key: str
) -> Tuple[Optional[float], Optional[str]]:
    for row in reversed(rows):
        val = row.get(key)
        if val is not None:
            return float(val), row.get("timestamp")
    return None, None


def _filter_donki_statuses(
    donki_statuses: List[SourceStatus], noaa_flares_status: SourceStatus
) -> List[SourceStatus]:
    """Omit redundant NASA DONKI FLR 404/timeout alerts when NOAA GOES flares are live."""
    flares_healthy = noaa_flares_status.status in ("live", "cached_fresh")
    return [
        s
        for s in donki_statuses
        if not (
            flares_healthy
            and "Solar Flares" in s.source_name
            and s.status == "unavailable"
            and s.error_message
            and ("HTTP 404" in s.error_message or "timed out" in s.error_message)
        )
    ]


def _combine_events_with_flare_fallback(
    donki_raw: Dict[str, List[Dict[str, Any]]],
    noaa_flares_raw: List[Dict[str, Any]],
    retrieved_at: str,
) -> List[SpaceWeatherEvent]:
    """Normalize DONKI events and supplement with NOAA GOES flares when DONKI FLR is absent."""
    events = normalize_donki_events(donki_raw, retrieved_at)
    if not any(e.category == "Solar Flare" for e in events) and noaa_flares_raw:
        events.extend(normalize_noaa_flares(noaa_flares_raw, retrieved_at))
        events.sort(key=lambda e: e.start_time or "", reverse=True)
    return events


def _build_stale_warning(
    sources: List[SourceStatus], nasa_key_configured: bool = True
) -> Optional[str]:
    problems = [
        f"{s.source_name}: {s.status}"
        + (f" ({s.error_message})" if s.error_message else "")
        for s in sources
        if s.status in ("stale", "unavailable")
    ]
    if not problems:
        return None
    hint = ""
    if not nasa_key_configured and any("429" in p for p in problems):
        hint = " Tip: Add your free personal NASA_API_KEY in .env (from https://api.nasa.gov/) to avoid DEMO_KEY rate limits."
    return (
        "One or more upstream scientific feeds could not be refreshed live. "
        "Cached records are clearly marked with their original observation and retrieval timestamps; "
        "no data has been fabricated."
        + hint
        + " Details: "
        + "; ".join(problems[:3])
    )


class SpaceWeatherService:
    """High-level orchestration for SpaceGuard AI endpoints."""

    def __init__(self, settings: Settings, db: DatabaseManager):
        self.settings = settings
        self.db = db
        self.noaa = NOAASWPCClient(settings, db)
        self.nasa = NASADONKIClient(settings, db)

    def _new_http_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=self.settings.spaceguard_request_timeout_seconds,
            headers={"User-Agent": "SpaceGuardAI/1.0 (Educational Space Weather Platform)"},
        )

    async def get_overview(self) -> OverviewResponse:
        retrieved_at = utc_now_iso()
        async with self._new_http_client() as client:
            (
                (kp_rows, kp_status),
                (plasma_rows, plasma_status),
                (mag_rows, mag_status),
                (xray_rows, xray_status),
                (noaa_flares_raw, noaa_flares_status),
                (raw_alerts, alerts_status),
                (raw_scales, scales_status),
                (donki_raw, donki_statuses),
            ) = await asyncio.gather(
                self.noaa.fetch_kp_history(client),
                self.noaa.fetch_solar_wind_plasma(client),
                self.noaa.fetch_solar_wind_mag(client),
                self.noaa.fetch_xray_flux(client),
                self.noaa.fetch_xray_flares(client),
                self.noaa.fetch_alerts(client),
                self.noaa.fetch_scales(client),
                self.nasa.fetch_all_events(client, days_back=30),
            )

        filtered_donki_statuses = _filter_donki_statuses(
            donki_statuses, noaa_flares_status
        )

        all_sources = [
            kp_status,
            plasma_status,
            mag_status,
            xray_status,
            noaa_flares_status,
            alerts_status,
            scales_status,
            *filtered_donki_statuses,
        ]
        freshness = aggregate_freshness(all_sources)

        kp_val, kp_ts = _latest_non_null(kp_rows, "kp")
        wind_speed, wind_speed_ts = _latest_non_null(plasma_rows, "speed")
        wind_density, wind_density_ts = _latest_non_null(plasma_rows, "density")
        bz_val, bz_ts = _latest_non_null(mag_rows, "bz_gsm")
        xray_val, xray_ts = _latest_non_null(xray_rows, "flux")
        flare_class = xray_flux_to_flare_class(xray_val)

        scales = build_noaa_scales_list(raw_scales, scales_status.latest_observation_time)
        g_lvl = scales[0].level if scales else kp_to_g_scale(kp_val)
        r_lvl = scales[1].level if len(scales) > 1 else None
        s_lvl = scales[2].level if len(scales) > 2 else None

        overall_status, status_note = compute_simplified_dashboard_status(
            kp=kp_val,
            g_level=g_lvl,
            r_level=r_lvl,
            s_level=s_lvl,
            wind_speed=wind_speed,
        )

        metrics = [
            MetricCardData(
                id="kp_index",
                label="Planetary Kp Index",
                value=round(kp_val, 2) if kp_val is not None else None,
                unit="Kp (0–9)",
                observation_time=kp_ts,
                retrieved_at=kp_status.last_retrieved_at,
                source="NOAA SWPC Planetary K-Index",
                status=kp_status.status,
                information_type="Observed",
                brief_explanation=(
                    "Measures global geomagnetic disturbance on a 0–9 scale. "
                    "Values >= 5 correspond to official NOAA G1+ geomagnetic storms."
                ),
            ),
            MetricCardData(
                id="solar_wind_speed",
                label="Solar Wind Speed",
                value=round(wind_speed, 1) if wind_speed is not None else None,
                unit="km/s",
                observation_time=wind_speed_ts,
                retrieved_at=plasma_status.last_retrieved_at,
                source="NOAA SWPC DSCOVR Plasma",
                status=plasma_status.status,
                information_type="Observed",
                brief_explanation=(
                    "Speed of charged solar plasma passing the L1 spacecraft (~1.5M km sunward of Earth). "
                    "Typical quiet speeds are 300–450 km/s."
                ),
            ),
            MetricCardData(
                id="solar_wind_density",
                label="Solar Wind Density",
                value=round(wind_density, 2) if wind_density is not None else None,
                unit="protons/cm³",
                observation_time=wind_density_ts,
                retrieved_at=plasma_status.last_retrieved_at,
                source="NOAA SWPC DSCOVR Plasma",
                status=plasma_status.status,
                information_type="Observed",
                brief_explanation=(
                    "Proton particle density in the solar wind. Sudden spikes can indicate compressed plasma ahead of CMEs or high-speed streams."
                ),
            ),
            MetricCardData(
                id="xray_activity",
                label="Solar X-Ray Activity",
                value=(
                    f"{flare_class} ({xray_val:.2e})"
                    if flare_class and xray_val is not None
                    else None
                ),
                unit="W/m² (0.1–0.8 nm)",
                observation_time=xray_ts,
                retrieved_at=xray_status.last_retrieved_at,
                source="NOAA SWPC GOES Primary X-Ray",
                status=xray_status.status,
                information_type="Observed",
                brief_explanation=(
                    "Soft solar X-ray flux measured by GOES satellites. M1+ (1e-5 W/m²) reaches NOAA R1+ radio blackout thresholds."
                ),
            ),
            MetricCardData(
                id="imf_bz",
                label="IMF Bz (North–South)",
                value=round(bz_val, 2) if bz_val is not None else None,
                unit="nT (GSM)",
                observation_time=bz_ts,
                retrieved_at=mag_status.last_retrieved_at,
                source="NOAA SWPC DSCOVR Magnetometer",
                status=mag_status.status,
                information_type="Observed",
                brief_explanation=(
                    "North–south component of the interplanetary magnetic field. Sustained negative (southward) Bz couples more strongly with Earth's magnetic field."
                ),
            ),
        ]

        normalized_alerts = normalize_noaa_alerts(
            raw_alerts, alerts_status.last_retrieved_at or retrieved_at
        )
        latest_alert = normalized_alerts[0] if normalized_alerts else None

        donki_events = _combine_events_with_flare_fallback(
            donki_raw, noaa_flares_raw, retrieved_at
        )
        if donki_events:
            self.db.upsert_events(
                [e.model_dump() for e in donki_events], retrieved_at
            )

        return OverviewResponse(
            overall_status=overall_status,
            overall_status_note=status_note,
            status_disclaimer=(
                "Simplified dashboard summary for readability; it does not replace official NOAA G/R/S space weather alerts."
            ),
            retrieved_at=retrieved_at,
            data_freshness=freshness,
            stale_warning=_build_stale_warning(
                all_sources, self.settings.nasa_key_configured
            ),
            metrics=metrics,
            latest_alert=latest_alert,
            current_scales=scales,
            recent_events=donki_events[:8],
            sources=all_sources,
        )

    async def get_events(
        self,
        category: Optional[str] = None,
        limit: int = 50,
    ) -> EventsResponse:
        retrieved_at = utc_now_iso()
        async with self._new_http_client() as client:
            (
                (noaa_flares_raw, noaa_flares_status),
                (donki_raw, donki_statuses),
            ) = await asyncio.gather(
                self.noaa.fetch_xray_flares(client),
                self.nasa.fetch_all_events(client, days_back=30),
            )

        events = _combine_events_with_flare_fallback(
            donki_raw, noaa_flares_raw, retrieved_at
        )

        if events:
            self.db.upsert_events([e.model_dump() for e in events], retrieved_at)
        else:
            # Fallback to persisted SQLite events if upstream returned nothing/failed
            cached_rows = self.db.query_events_since(
                (utc_now() - timedelta(days=30)).isoformat().replace("+00:00", "Z")
            )
            events = [SpaceWeatherEvent(**row) for row in cached_rows]

        if category and category != "All":
            events = [e for e in events if e.category == category]

        filtered_donki_statuses = _filter_donki_statuses(
            donki_statuses, noaa_flares_status
        )
        effective_statuses = [noaa_flares_status, *filtered_donki_statuses]
        freshness = aggregate_freshness(effective_statuses)
        return EventsResponse(
            retrieved_at=retrieved_at,
            data_freshness=freshness,
            stale_warning=_build_stale_warning(
                effective_statuses, self.settings.nasa_key_configured
            ),
            total_count=len(events),
            events=events[:limit],
            sources=effective_statuses,
        )

    async def get_alerts(self, limit: int = 25) -> AlertsResponse:
        retrieved_at = utc_now_iso()
        async with self._new_http_client() as client:
            raw_alerts, status = await self.noaa.fetch_alerts(client)
        alerts = normalize_noaa_alerts(
            raw_alerts, status.last_retrieved_at or retrieved_at
        )
        return AlertsResponse(
            retrieved_at=retrieved_at,
            data_freshness=status.status,
            stale_warning=_build_stale_warning([status]),
            alerts=alerts[:limit],
            sources=[status],
        )

    async def get_scales(self) -> ScalesResponse:
        retrieved_at = utc_now_iso()
        async with self._new_http_client() as client:
            raw_scales, status = await self.noaa.fetch_scales(client)
        scales = build_noaa_scales_list(raw_scales, status.latest_observation_time)
        return ScalesResponse(
            retrieved_at=retrieved_at,
            data_freshness=status.status,
            stale_warning=_build_stale_warning([status]),
            current_scales=scales,
            scale_reference=get_scale_reference_tables(),
            sources=[status],
        )

    async def get_impact_analysis(self) -> ImpactAnalysisResponse:
        retrieved_at = utc_now_iso()
        async with self._new_http_client() as client:
            (kp_rows, kp_status), (raw_scales, scales_status) = await asyncio.gather(
                self.noaa.fetch_kp_history(client),
                self.noaa.fetch_scales(client),
            )

        kp_val, _ = _latest_non_null(kp_rows, "kp")
        scales = build_noaa_scales_list(raw_scales, scales_status.latest_observation_time)
        g_lvl = scales[0].level if scales else kp_to_g_scale(kp_val)
        explanation = explain_geomagnetic_condition(
            g_level=g_lvl,
            kp_value=kp_val,
            observed_or_forecast="Observed",
            source_reference="NOAA SWPC Planetary Kp & Official Scales",
        )
        sources = [kp_status, scales_status]
        return ImpactAnalysisResponse(
            retrieved_at=retrieved_at,
            data_freshness=aggregate_freshness(sources),
            stale_warning=_build_stale_warning(
                sources, self.settings.nasa_key_configured
            ),
            active_summary=explanation,
            sector_details=explanation.potential_technology_impacts,
            sources=sources,
        )

    async def get_history(
        self, window: Literal["24h", "7d", "30d"] = "7d"
    ) -> HistoryResponse:
        retrieved_at = utc_now_iso()
        async with self._new_http_client() as client:
            (
                (kp_rows, kp_status),
                (plasma_rows, plasma_status),
                (xray_rows, xray_status),
                (noaa_flares_raw, noaa_flares_status),
                (donki_raw, donki_statuses),
            ) = await asyncio.gather(
                self.noaa.fetch_kp_history(client),
                self.noaa.fetch_solar_wind_plasma(client),
                self.noaa.fetch_xray_flux(client),
                self.noaa.fetch_xray_flares(client),
                self.nasa.fetch_all_events(client, days_back=30),
            )

        delta = (
            timedelta(hours=24)
            if window == "24h"
            else timedelta(days=7)
            if window == "7d"
            else timedelta(days=30)
        )
        cutoff = utc_now() - delta
        cutoff_iso = cutoff.isoformat().replace("+00:00", "Z")

        # For 30d, merge persisted SQLite snapshots with live 7d NOAA telemetry
        if window == "30d":
            kp_source = self._merge_db_and_live(
                self.db.query_observations("kp_index", cutoff_iso), kp_rows, "kp"
            )
            wind_source = self._merge_db_and_live(
                self.db.query_observations("solar_wind_speed", cutoff_iso),
                plasma_rows,
                "speed",
            )
            xray_source = self._merge_db_and_live(
                self.db.query_observations("xray_flux", cutoff_iso), xray_rows, "flux"
            )
        else:
            kp_source = kp_rows
            wind_source = plasma_rows
            xray_source = xray_rows

        kp_series = self._filter_and_sample(kp_source, "kp", cutoff, max_points=120)
        wind_series = self._filter_and_sample(
            wind_source, "speed", cutoff, max_points=160
        )
        xray_series = self._filter_and_sample(
            xray_source, "flux", cutoff, max_points=160
        )

        # Event frequency over window
        donki_events = _combine_events_with_flare_fallback(
            donki_raw, noaa_flares_raw, retrieved_at
        )
        freq_map: Dict[str, Dict[str, int]] = defaultdict(
            lambda: {
                "solar_flares": 0,
                "cmes": 0,
                "geomagnetic_storms": 0,
                "solar_wind_events": 0,
            }
        )
        for ev in donki_events:
            dt = parse_utc_iso(ev.start_time)
            if dt is None or dt < cutoff:
                continue
            day_key = dt.strftime("%Y-%m-%d")
            if ev.category == "Solar Flare":
                freq_map[day_key]["solar_flares"] += 1
            elif ev.category == "Coronal Mass Ejection":
                freq_map[day_key]["cmes"] += 1
            elif ev.category == "Geomagnetic Storm":
                freq_map[day_key]["geomagnetic_storms"] += 1
            elif ev.category == "Solar Wind Event":
                freq_map[day_key]["solar_wind_events"] += 1

        event_frequency = [
            EventFrequencyPoint(date=day, **counts)
            for day, counts in sorted(freq_map.items())
        ]

        missing_wind = sum(1 for p in wind_series if p.missing)
        coverage_note = (
            f"Showing verified NOAA SWPC & NASA DONKI records for the selected {window} window. "
            + (
                f"Detected {missing_wind} missing solar-wind sensor interval(s); gaps are shown explicitly without interpolation. "
                if missing_wind > 0
                else "No missing intervals in sampled solar-wind series. "
            )
            + (
                "Note: Live NOAA SWPC JSON feeds cover up to 7 days; older points in the 30-day window populate from persisted SQLite snapshots."
                if window == "30d"
                else ""
            )
        ).strip()

        filtered_donki_statuses = _filter_donki_statuses(
            donki_statuses, noaa_flares_status
        )
        sources = [kp_status, plasma_status, xray_status, noaa_flares_status, *filtered_donki_statuses]
        return HistoryResponse(
            window=window,
            retrieved_at=retrieved_at,
            data_freshness=aggregate_freshness(sources),
            stale_warning=_build_stale_warning(
                sources, self.settings.nasa_key_configured
            ),
            data_coverage_note=coverage_note,
            kp_series=kp_series,
            solar_wind_speed_series=wind_series,
            xray_flux_series=xray_series,
            event_frequency=event_frequency,
            sources=sources,
        )

    @staticmethod
    def _merge_db_and_live(
        db_rows: List[Dict[str, Any]],
        live_rows: List[Dict[str, Any]],
        value_key: str,
    ) -> List[Dict[str, Any]]:
        merged: Dict[str, Optional[float]] = {}
        for row in db_rows:
            ts = row.get("observed_at")
            if ts:
                merged[ts] = row.get("value")
        for row in live_rows:
            ts = row.get("timestamp")
            if ts:
                merged[ts] = row.get(value_key)
        return [
            {"timestamp": ts, value_key: merged[ts]} for ts in sorted(merged.keys())
        ]

    @staticmethod
    def _filter_and_sample(
        rows: List[Dict[str, Any]],
        value_key: str,
        cutoff: Any,
        max_points: int = 150,
    ) -> List[TimeSeriesPoint]:
        filtered: List[Dict[str, Any]] = []
        for row in rows:
            dt = parse_utc_iso(row.get("timestamp"))
            if dt is not None and dt >= cutoff:
                filtered.append(row)

        if not filtered:
            return []

        if len(filtered) > max_points:
            step = max(1, len(filtered) // max_points)
            filtered = filtered[::step]

        points: List[TimeSeriesPoint] = []
        for row in filtered:
            val = row.get(value_key)
            points.append(
                TimeSeriesPoint(
                    timestamp=row["timestamp"],
                    value=float(val) if val is not None else None,
                    missing=val is None,
                )
            )
        return points

    @staticmethod
    def compute_observed_statistics(
        series: List[TimeSeriesPoint],
    ) -> Dict[str, Optional[float]]:
        """Exploratory descriptive stats on real non-null observations using Pandas/NumPy."""
        valid_values = [p.value for p in series if p.value is not None]
        if not valid_values:
            return {"count": 0, "mean": None, "median": None, "p90": None, "max": None}
        arr = pd.Series(valid_values, dtype="float64")
        return {
            "count": int(arr.count()),
            "mean": round(float(arr.mean()), 4),
            "median": round(float(arr.median()), 4),
            "p90": round(float(np.percentile(arr.to_numpy(), 90)), 4),
            "max": round(float(arr.max()), 4),
        }
