"""REST API endpoints for SpaceGuard AI."""

from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.config import Settings
from app.db.database import DatabaseManager, utc_now_iso
from app.models.schemas import (
    AlertsResponse,
    EventsResponse,
    HealthResponse,
    HistoryResponse,
    ImpactAnalysisResponse,
    OverviewResponse,
    ScalesResponse,
    SpaceWeatherEvent,
)
from app.services.aggregator import SpaceWeatherService

router = APIRouter(prefix="/api", tags=["SpaceGuard AI"])


def get_active_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_service(request: Request) -> SpaceWeatherService:
    return request.app.state.space_weather_service


def get_db(request: Request) -> DatabaseManager:
    return request.app.state.db


@router.get("/health", response_model=HealthResponse)
async def health_check(
    settings: Settings = Depends(get_active_settings),
    db: DatabaseManager = Depends(get_db),
) -> HealthResponse:
    return HealthResponse(
        status="ok",
        environment=settings.spaceguard_env,
        nasa_api_key_configured=settings.nasa_key_configured,
        database_ready=db.health_check(),
        timestamp_utc=utc_now_iso(),
    )


@router.get("/overview", response_model=OverviewResponse)
async def get_overview(
    service: SpaceWeatherService = Depends(get_service),
) -> OverviewResponse:
    return await service.get_overview()


@router.get("/events", response_model=EventsResponse)
async def get_events(
    category: Optional[str] = Query(
        default=None,
        description="Filter by Solar Flare, Coronal Mass Ejection, Geomagnetic Storm, Solar Wind Event",
    ),
    limit: int = Query(default=50, ge=1, le=200),
    service: SpaceWeatherService = Depends(get_service),
) -> EventsResponse:
    return await service.get_events(category=category, limit=limit)


@router.get("/events/{event_id}", response_model=SpaceWeatherEvent)
async def get_event_detail(
    event_id: str,
    service: SpaceWeatherService = Depends(get_service),
) -> SpaceWeatherEvent:
    response = await service.get_events(limit=200)
    for event in response.events:
        if event.event_id == event_id:
            return event
    raise HTTPException(status_code=404, detail=f"Event '{event_id}' not found.")


@router.get("/alerts", response_model=AlertsResponse)
async def get_alerts(
    limit: int = Query(default=25, ge=1, le=100),
    service: SpaceWeatherService = Depends(get_service),
) -> AlertsResponse:
    return await service.get_alerts(limit=limit)


@router.get("/scales", response_model=ScalesResponse)
async def get_scales(
    service: SpaceWeatherService = Depends(get_service),
) -> ScalesResponse:
    return await service.get_scales()


@router.get("/impact-analysis", response_model=ImpactAnalysisResponse)
async def get_impact_analysis(
    service: SpaceWeatherService = Depends(get_service),
) -> ImpactAnalysisResponse:
    return await service.get_impact_analysis()


@router.get("/history", response_model=HistoryResponse)
async def get_history(
    window: Literal["24h", "7d", "30d"] = Query(default="7d"),
    service: SpaceWeatherService = Depends(get_service),
) -> HistoryResponse:
    return await service.get_history(window=window)
