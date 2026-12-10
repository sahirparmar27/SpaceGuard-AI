"""NASA DONKI API acquisition and validation client."""

import asyncio
from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple
import httpx

from app.config import Settings
from app.db.database import DatabaseManager, normalize_utc_iso, utc_now
from app.models.schemas import SourceStatus
from app.services.http_client import fetch_json_with_cache


class NASADONKIClient:
    """Fetches solar and heliospheric events from NASA DONKI API."""

    SOURCE_NAME = "NASA DONKI (Space Weather Database Of Notifications, Knowledge, Information)"

    def __init__(self, settings: Settings, db: DatabaseManager):
        self.settings = settings
        self.db = db
        self.base_url = settings.nasa_donki_base_url.rstrip("/")

    async def fetch_all_events(
        self, client: httpx.AsyncClient, days_back: int = 30
    ) -> Tuple[Dict[str, List[Dict[str, Any]]], List[SourceStatus]]:
        end_date = utc_now().strftime("%Y-%m-%d")
        start_date = (utc_now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

        endpoints = {
            "FLR": "Solar Flares",
            "CME": "Coronal Mass Ejections",
            "GST": "Geomagnetic Storms",
            "IPS": "Interplanetary Shocks",
            "HSS": "High-Speed Streams",
        }

        async def _fetch_one(
            endpoint: str, label: str
        ) -> Tuple[str, List[Dict[str, Any]], SourceStatus]:
            # NOAA SWPC GOES flares already provide fast real-time fallback for FLR,
            # so avoid slow repeated retries if DONKI/FLR stalls.
            retries = 0 if endpoint == "FLR" else self.settings.spaceguard_max_retries
            raw, status = await fetch_json_with_cache(
                client=client,
                db=self.db,
                cache_key=f"nasa_donki_{endpoint}_{days_back}d",
                source_name=f"NASA DONKI ({label})",
                url=f"{self.base_url}/{endpoint}",
                params={
                    "startDate": start_date,
                    "endDate": end_date,
                    "api_key": self.settings.nasa_api_key,
                },
                ttl_seconds=max(self.settings.spaceguard_cache_ttl_seconds, 900),
                max_retries=retries,
                extract_latest_obs=lambda d: self._latest_donki_time(d),
            )
            return endpoint, (raw if isinstance(raw, list) else []), status

        fetched = await asyncio.gather(
            *[_fetch_one(endpoint, label) for endpoint, label in endpoints.items()]
        )

        results: Dict[str, List[Dict[str, Any]]] = {}
        statuses: List[SourceStatus] = []
        for endpoint, payload, status in fetched:
            results[endpoint] = payload
            statuses.append(status)

        return results, statuses

    @staticmethod
    def _latest_donki_time(raw: Any) -> Optional[str]:
        if not isinstance(raw, list) or not raw:
            return None
        latest: Optional[str] = None
        for item in raw:
            if not isinstance(item, dict):
                continue
            for field in ("peakTime", "beginTime", "startTime", "eventTime"):
                ts = normalize_utc_iso(item.get(field))
                if ts and (latest is None or ts > latest):
                    latest = ts
        return latest
