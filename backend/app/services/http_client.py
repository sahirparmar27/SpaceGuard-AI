"""Resilient HTTP client with timeouts, bounded retries, caching, and safe logging."""

import asyncio
import logging
import re
from typing import Any, Callable, Optional, Tuple

import httpx

from app.db.database import DatabaseManager
from app.models.schemas import DataFreshnessStatus, SourceStatus

logger = logging.getLogger("spaceguard.http")

_KEY_REDACTION_RE = re.compile(r"(api_key=)[^&\s]+", re.IGNORECASE)


def sanitize_error_text(text: str) -> str:
    """Ensure API credentials are never leaked into logs or API responses."""
    return _KEY_REDACTION_RE.sub(r"\1[REDACTED]", text)


async def fetch_json_with_cache(
    *,
    client: httpx.AsyncClient,
    db: DatabaseManager,
    cache_key: str,
    source_name: str,
    url: str,
    params: Optional[dict] = None,
    ttl_seconds: int = 300,
    max_retries: int = 2,
    extract_latest_obs: Optional[Callable[[Any], Optional[str]]] = None,
) -> Tuple[Optional[Any], SourceStatus]:
    """Fetch JSON from an upstream API with TTL cache and explicit stale fallback.

    Never fabricates data when upstream is unreachable. If fresh cache exists,
    returns it as 'cached_fresh'. If upstream fails and expired cache exists,
    returns expired cache explicitly marked as 'stale' with an error message.
    """
    cached = db.get_cache(cache_key)
    if cached is not None:
        payload, retrieved_at, latest_obs, is_expired = cached
        if not is_expired:
            return payload, SourceStatus(
                source_name=source_name,
                status="cached_fresh",
                last_retrieved_at=retrieved_at,
                latest_observation_time=latest_obs,
                using_cache=True,
            )

    last_error: Optional[str] = None
    for attempt in range(max_retries + 1):
        try:
            response = await client.get(url, params=params)
            if response.status_code == 429:
                last_error = f"{source_name} rate limit reached (HTTP 429)."
                break
            response.raise_for_status()
            data = response.json()
            latest_obs = extract_latest_obs(data) if extract_latest_obs else None
            retrieved_at = db.set_cache(
                cache_key=cache_key,
                source_name=source_name,
                payload=data,
                ttl_seconds=ttl_seconds,
                latest_observation_time=latest_obs,
            )
            return data, SourceStatus(
                source_name=source_name,
                status="live",
                last_retrieved_at=retrieved_at,
                latest_observation_time=latest_obs,
                using_cache=False,
            )
        except httpx.TimeoutException:
            last_error = f"{source_name} request timed out."
        except httpx.HTTPStatusError as exc:
            last_error = sanitize_error_text(
                f"{source_name} returned HTTP {exc.response.status_code}."
            )
        except (httpx.RequestError, ValueError) as exc:
            last_error = sanitize_error_text(f"{source_name} request error: {exc}")

        if attempt < max_retries:
            await asyncio.sleep(0.5 * (attempt + 1))

    logger.warning("Upstream fetch failed for %s: %s", cache_key, last_error)

    if cached is not None:
        payload, retrieved_at, latest_obs, _ = cached
        return payload, SourceStatus(
            source_name=source_name,
            status="stale",
            last_retrieved_at=retrieved_at,
            latest_observation_time=latest_obs,
            using_cache=True,
            error_message=last_error,
        )

    return None, SourceStatus(
        source_name=source_name,
        status="unavailable",
        last_retrieved_at=None,
        latest_observation_time=None,
        using_cache=False,
        error_message=last_error,
    )


def aggregate_freshness(statuses: list[SourceStatus]) -> DataFreshnessStatus:
    """Compute conservative overall freshness across multiple data feeds."""
    if not statuses:
        return "unavailable"
    states = {s.status for s in statuses}
    if states == {"unavailable"}:
        return "unavailable"
    if "stale" in states or "unavailable" in states:
        return "stale"
    if "live" in states:
        return "live"
    return "cached_fresh"
