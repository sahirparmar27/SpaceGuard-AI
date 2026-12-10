"""SQLite database initialization, TTL cache, and normalized history storage."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    return utc_now().isoformat().replace("+00:00", "Z")


def parse_utc_iso(value: Optional[str]) -> Optional[datetime]:
    if not value or not isinstance(value, str):
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    # Handle common NOAA/NASA formats: "2026-12-09 05:30:00.000", "2026-12-09T05:30Z", etc.
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    for candidate in (cleaned, cleaned.replace(" ", "T")):
        try:
            dt = datetime.fromisoformat(candidate)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except ValueError:
            continue
    return None


def normalize_utc_iso(value: Optional[str]) -> Optional[str]:
    dt = parse_utc_iso(value)
    if dt is None:
        return None
    return dt.isoformat().replace("+00:00", "Z")


class DatabaseManager:
    """Thread-safe SQLite manager for API caching and historical snapshots."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self.connection() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS api_cache (
                    cache_key TEXT PRIMARY KEY,
                    source_name TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    retrieved_at TEXT NOT NULL,
                    latest_observation_time TEXT,
                    expires_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS space_weather_events (
                    event_id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    source TEXT NOT NULL,
                    start_time TEXT,
                    end_time TEXT,
                    official_classification TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    retrieved_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_events_start_time
                    ON space_weather_events(start_time DESC);

                CREATE TABLE IF NOT EXISTS observation_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_type TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    value REAL,
                    unit TEXT NOT NULL,
                    source TEXT NOT NULL,
                    metadata_json TEXT,
                    retrieved_at TEXT NOT NULL,
                    UNIQUE(metric_type, observed_at, source)
                );

                CREATE INDEX IF NOT EXISTS idx_obs_metric_time
                    ON observation_snapshots(metric_type, observed_at DESC);
                """
            )

    def get_cache(
        self, cache_key: str
    ) -> Optional[Tuple[Any, str, Optional[str], bool]]:
        """Return (payload, retrieved_at, latest_observation_time, is_expired)."""
        with self.connection() as conn:
            row = conn.execute(
                """
                SELECT payload_json, retrieved_at, latest_observation_time, expires_at
                FROM api_cache
                WHERE cache_key = ?
                """,
                (cache_key,),
            ).fetchone()
            if not row:
                return None
            expires_dt = parse_utc_iso(row["expires_at"])
            is_expired = expires_dt is None or utc_now() >= expires_dt
            return (
                json.loads(row["payload_json"]),
                row["retrieved_at"],
                row["latest_observation_time"],
                is_expired,
            )

    def set_cache(
        self,
        cache_key: str,
        source_name: str,
        payload: Any,
        ttl_seconds: int,
        latest_observation_time: Optional[str] = None,
    ) -> str:
        now = utc_now()
        retrieved_at = now.isoformat().replace("+00:00", "Z")
        expires_at = (now + timedelta(seconds=ttl_seconds)).isoformat().replace(
            "+00:00", "Z"
        )
        with self.connection() as conn:
            conn.execute(
                """
                INSERT INTO api_cache (
                    cache_key, source_name, payload_json, retrieved_at,
                    latest_observation_time, expires_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    source_name = excluded.source_name,
                    payload_json = excluded.payload_json,
                    retrieved_at = excluded.retrieved_at,
                    latest_observation_time = excluded.latest_observation_time,
                    expires_at = excluded.expires_at
                """,
                (
                    cache_key,
                    source_name,
                    json.dumps(payload),
                    retrieved_at,
                    latest_observation_time,
                    expires_at,
                ),
            )
        return retrieved_at

    def upsert_events(self, events: List[Dict[str, Any]], retrieved_at: str) -> None:
        if not events:
            return
        with self.connection() as conn:
            for ev in events:
                conn.execute(
                    """
                    INSERT INTO space_weather_events (
                        event_id, category, source, start_time, end_time,
                        official_classification, payload_json, retrieved_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(event_id) DO UPDATE SET
                        category = excluded.category,
                        source = excluded.source,
                        start_time = excluded.start_time,
                        end_time = excluded.end_time,
                        official_classification = excluded.official_classification,
                        payload_json = excluded.payload_json,
                        retrieved_at = excluded.retrieved_at
                    """,
                    (
                        ev["event_id"],
                        ev["category"],
                        ev["source"],
                        ev.get("start_time"),
                        ev.get("end_time"),
                        ev.get("official_classification", "Not classified"),
                        json.dumps(ev),
                        retrieved_at,
                    ),
                )

    def upsert_observations(
        self,
        metric_type: str,
        records: List[Tuple[str, Optional[float], str, str, Optional[Dict[str, Any]]]],
        retrieved_at: str,
    ) -> None:
        """Persist validated observations without overwriting missing points with fake data."""
        if not records:
            return
        with self.connection() as conn:
            for observed_at, value, unit, source, metadata in records:
                conn.execute(
                    """
                    INSERT INTO observation_snapshots (
                        metric_type, observed_at, value, unit, source, metadata_json, retrieved_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(metric_type, observed_at, source) DO UPDATE SET
                        value = excluded.value,
                        unit = excluded.unit,
                        metadata_json = excluded.metadata_json,
                        retrieved_at = excluded.retrieved_at
                    """,
                    (
                        metric_type,
                        observed_at,
                        value,
                        unit,
                        source,
                        json.dumps(metadata) if metadata else None,
                        retrieved_at,
                    ),
                )

    def query_observations(
        self, metric_type: str, since_iso: str
    ) -> List[Dict[str, Any]]:
        with self.connection() as conn:
            rows = conn.execute(
                """
                SELECT observed_at, value, unit, source, metadata_json
                FROM observation_snapshots
                WHERE metric_type = ? AND observed_at >= ?
                ORDER BY observed_at ASC
                """,
                (metric_type, since_iso),
            ).fetchall()
            return [dict(r) for r in rows]

    def query_events_since(self, since_iso: str) -> List[Dict[str, Any]]:
        with self.connection() as conn:
            rows = conn.execute(
                """
                SELECT payload_json
                FROM space_weather_events
                WHERE start_time IS NULL OR start_time >= ?
                ORDER BY start_time DESC
                """,
                (since_iso,),
            ).fetchall()
            return [json.loads(r["payload_json"]) for r in rows]

    def health_check(self) -> bool:
        try:
            with self.connection() as conn:
                conn.execute("SELECT 1").fetchone()
            return True
        except sqlite3.Error:
            return False
