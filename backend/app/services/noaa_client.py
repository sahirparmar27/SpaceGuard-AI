"""NOAA Space Weather Prediction Center (SWPC) data acquisition and validation."""

from typing import Any, Dict, List, Optional, Tuple
import math
import httpx

from app.config import Settings
from app.db.database import DatabaseManager, normalize_utc_iso
from app.models.schemas import SourceStatus
from app.services.http_client import fetch_json_with_cache


def _safe_float(value: Any) -> Optional[float]:
    if value is None or value == "":
        return None
    try:
        num = float(value)
        if math.isnan(num) or math.isinf(num):
            return None
        return num
    except (TypeError, ValueError):
        return None


def _parse_swpc_records(raw: Any) -> List[Dict[str, Any]]:
    """Parse NOAA SWPC payloads whether formatted as list-of-dicts or legacy header+rows."""
    if not isinstance(raw, list) or not raw:
        return []
    if isinstance(raw[0], dict):
        return [item for item in raw if isinstance(item, dict)]
    if isinstance(raw[0], list) and len(raw) >= 2:
        header = raw[0]
        records: List[Dict[str, Any]] = []
        for row in raw[1:]:
            if isinstance(row, list) and len(row) == len(header):
                records.append(dict(zip(header, row)))
        return records
    return []


def _prefer_active_spacecraft(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """For RTSW feeds containing both active and backup spacecraft, prefer active=True."""
    has_active_flag = any("active" in r for r in rows)
    if not has_active_flag:
        return rows
    active_rows = [r for r in rows if r.get("active") is True]
    return active_rows if active_rows else rows


class NOAASWPCClient:
    """Fetches and normalizes official JSON feeds from NOAA SWPC."""

    SOURCE_NAME = "NOAA Space Weather Prediction Center (SWPC)"

    def __init__(self, settings: Settings, db: DatabaseManager):
        self.settings = settings
        self.db = db
        self.base_url = settings.noaa_swpc_base_url.rstrip("/")

    async def fetch_kp_history(
        self, client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_kp_3h",
            source_name=f"{self.SOURCE_NAME} (Planetary Kp)",
            url=f"{self.base_url}/products/noaa-planetary-k-index.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=self._latest_record_time,
        )
        rows = _parse_swpc_records(raw)
        normalized: List[Dict[str, Any]] = []
        db_records = []
        for row in rows:
            ts = normalize_utc_iso(row.get("time_tag"))
            kp = _safe_float(
                row.get("Kp") if row.get("Kp") is not None else row.get("kp_index")
            )
            if ts is None:
                continue
            normalized.append(
                {
                    "timestamp": ts,
                    "kp": kp,
                    "a_running": _safe_float(row.get("a_running")),
                    "station_count": row.get("station_count"),
                }
            )
            db_records.append((ts, kp, "Kp", self.SOURCE_NAME, None))

        normalized.sort(key=lambda r: r["timestamp"])
        if db_records and status.last_retrieved_at:
            self.db.upsert_observations("kp_index", db_records, status.last_retrieved_at)
        return normalized, status

    async def fetch_solar_wind_plasma(
        self, client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_rtsw_wind_1m",
            source_name=f"{self.SOURCE_NAME} (RTSW Solar Wind Plasma)",
            url=f"{self.base_url}/json/rtsw/rtsw_wind_1m.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=self._latest_record_time,
        )
        rows = _prefer_active_spacecraft(_parse_swpc_records(raw))
        normalized: List[Dict[str, Any]] = []
        speed_records = []
        density_records = []
        for row in rows:
            ts = normalize_utc_iso(row.get("time_tag"))
            if ts is None:
                continue
            speed = _safe_float(
                row.get("proton_speed")
                if "proton_speed" in row
                else row.get("speed")
            )
            density = _safe_float(
                row.get("proton_density")
                if "proton_density" in row
                else row.get("density")
            )
            temperature = _safe_float(
                row.get("proton_temperature")
                if "proton_temperature" in row
                else row.get("temperature")
            )
            normalized.append(
                {
                    "timestamp": ts,
                    "speed": speed,
                    "density": density,
                    "temperature": temperature,
                    "spacecraft": row.get("source"),
                }
            )
            speed_records.append((ts, speed, "km/s", self.SOURCE_NAME, None))
            density_records.append(
                (ts, density, "protons/cm³", self.SOURCE_NAME, None)
            )

        normalized.sort(key=lambda r: r["timestamp"])
        if status.last_retrieved_at and speed_records:
            self.db.upsert_observations(
                "solar_wind_speed", speed_records[::15], status.last_retrieved_at
            )
            self.db.upsert_observations(
                "solar_wind_density", density_records[::15], status.last_retrieved_at
            )
        return normalized, status

    async def fetch_solar_wind_mag(
        self, client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_rtsw_mag_1m",
            source_name=f"{self.SOURCE_NAME} (RTSW Magnetometer)",
            url=f"{self.base_url}/json/rtsw/rtsw_mag_1m.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=self._latest_record_time,
        )
        rows = _prefer_active_spacecraft(_parse_swpc_records(raw))
        normalized: List[Dict[str, Any]] = []
        bz_records = []
        for row in rows:
            ts = normalize_utc_iso(row.get("time_tag"))
            if ts is None:
                continue
            bz = _safe_float(row.get("bz_gsm"))
            bt = _safe_float(row.get("bt"))
            normalized.append({"timestamp": ts, "bz_gsm": bz, "bt": bt})
            bz_records.append((ts, bz, "nT", self.SOURCE_NAME, {"bt": bt}))

        normalized.sort(key=lambda r: r["timestamp"])
        if status.last_retrieved_at and bz_records:
            self.db.upsert_observations(
                "imf_bz", bz_records[::15], status.last_retrieved_at
            )
        return normalized, status

    async def fetch_xray_flux(
        self, client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_goes_xrays_7d",
            source_name=f"{self.SOURCE_NAME} (GOES X-Ray Flux)",
            url=f"{self.base_url}/json/goes/primary/xrays-7-day.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=lambda d: self._latest_dict_time(d, "time_tag"),
        )
        if not isinstance(raw, list):
            return [], status
        normalized: List[Dict[str, Any]] = []
        db_records = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            if item.get("energy") != "0.1-0.8nm":
                continue
            ts = normalize_utc_iso(item.get("time_tag"))
            flux = _safe_float(
                item.get("flux") if item.get("flux") is not None else item.get("observed_flux")
            )
            if ts is None:
                continue
            normalized.append(
                {
                    "timestamp": ts,
                    "flux": flux,
                    "satellite": item.get("satellite"),
                    "energy": item.get("energy"),
                }
            )
            db_records.append((ts, flux, "W/m²", self.SOURCE_NAME, None))

        normalized.sort(key=lambda r: r["timestamp"])
        if status.last_retrieved_at and db_records:
            self.db.upsert_observations(
                "xray_flux", db_records[::15], status.last_retrieved_at
            )
        return normalized, status

    async def fetch_xray_flares(
        self, client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_goes_flares_7d",
            source_name=f"{self.SOURCE_NAME} (GOES X-Ray Flares)",
            url=f"{self.base_url}/json/goes/primary/xray-flares-7-day.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=lambda d: self._latest_dict_time(d, "max_time"),
        )
        if not isinstance(raw, list):
            return [], status
        flares: List[Dict[str, Any]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            begin_t = normalize_utc_iso(item.get("begin_time") or item.get("time_tag"))
            max_t = normalize_utc_iso(item.get("max_time"))
            end_t = normalize_utc_iso(item.get("end_time"))
            max_class = str(item.get("max_class") or "").strip()
            if not begin_t or not max_class:
                continue
            flares.append(
                {
                    "begin_time": begin_t,
                    "max_time": max_t,
                    "end_time": end_t,
                    "max_class": max_class,
                    "satellite": item.get("satellite"),
                    "max_xrlong": item.get("max_xrlong"),
                }
            )
        return flares, status

    async def fetch_alerts(
        self, client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_alerts",
            source_name=f"{self.SOURCE_NAME} (Official Alerts)",
            url=f"{self.base_url}/products/alerts.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=lambda d: self._latest_dict_time(d, "issue_datetime"),
        )
        if not isinstance(raw, list):
            return [], status
        alerts: List[Dict[str, Any]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            message = str(item.get("message") or "").strip()
            product_id = str(item.get("product_id") or "").strip()
            issue_dt = normalize_utc_iso(item.get("issue_datetime"))
            if not message:
                continue
            alerts.append(
                {
                    "product_id": product_id or "UNKNOWN",
                    "issue_datetime": issue_dt,
                    "message": message,
                }
            )
        return alerts, status

    async def fetch_scales(
        self, client: httpx.AsyncClient
    ) -> Tuple[Dict[str, Any], SourceStatus]:
        raw, status = await fetch_json_with_cache(
            client=client,
            db=self.db,
            cache_key="noaa_scales",
            source_name=f"{self.SOURCE_NAME} (NOAA Scales)",
            url=f"{self.base_url}/products/noaa-scales.json",
            ttl_seconds=self.settings.spaceguard_cache_ttl_seconds,
            max_retries=self.settings.spaceguard_max_retries,
            extract_latest_obs=self._extract_scale_time,
        )
        if not isinstance(raw, dict):
            return {}, status
        return raw, status

    @staticmethod
    def _latest_record_time(raw: Any) -> Optional[str]:
        rows = _parse_swpc_records(raw)
        latest: Optional[str] = None
        for row in rows:
            ts = normalize_utc_iso(row.get("time_tag"))
            if ts and (latest is None or ts > latest):
                latest = ts
        return latest

    @staticmethod
    def _latest_dict_time(raw: Any, key: str) -> Optional[str]:
        if not isinstance(raw, list):
            return None
        latest: Optional[str] = None
        for item in raw:
            if isinstance(item, dict):
                ts = normalize_utc_iso(item.get(key))
                if ts and (latest is None or ts > latest):
                    latest = ts
        return latest

    @staticmethod
    def _extract_scale_time(raw: Any) -> Optional[str]:
        if not isinstance(raw, dict):
            return None
        current = raw.get("0")
        if isinstance(current, dict):
            date_s = current.get("DateStamp")
            time_s = current.get("TimeStamp")
            if date_s and time_s:
                return normalize_utc_iso(f"{date_s}T{time_s}")
        return None
