"""Typed Pydantic schemas ensuring data validation, provenance, and explainability."""

from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, Field

DataFreshnessStatus = Literal["live", "cached_fresh", "stale", "unavailable"]
DashboardStatusLevel = Literal[
    "Quiet", "Unsettled", "Active", "Storm conditions", "Unavailable"
]
EventCategory = Literal[
    "Solar Flare",
    "Coronal Mass Ejection",
    "Geomagnetic Storm",
    "Solar Wind Event",
    "Official Alert",
]


class SourceStatus(BaseModel):
    source_name: str
    status: DataFreshnessStatus
    last_retrieved_at: Optional[str] = None
    latest_observation_time: Optional[str] = None
    using_cache: bool = False
    error_message: Optional[str] = None


class MetricCardData(BaseModel):
    id: str
    label: str
    value: Optional[Union[float, str]] = None
    unit: str
    observation_time: Optional[str] = None
    retrieved_at: Optional[str] = None
    source: str
    status: DataFreshnessStatus
    information_type: Literal["Observed", "Forecast"] = "Observed"
    brief_explanation: str


class NOAAScaleInfo(BaseModel):
    scale_type: Literal["G", "R", "S"]
    level: Optional[int] = Field(default=None, ge=0, le=5)
    code: str
    label: str
    official_description: str
    observed_or_forecast: Literal["Observed", "Forecast"] = "Observed"
    timestamp: Optional[str] = None
    source: str


class TechnologyImpactItem(BaseModel):
    sector: Literal[
        "GPS & GNSS Systems",
        "High-Frequency Radio Communication",
        "Satellite Operations",
        "Power Infrastructure",
        "Aviation & Polar Routes",
    ]
    relevance: Literal[
        "None expected",
        "Possible minor effects",
        "Possible moderate effects",
        "Possible significant effects",
        "Not applicable / Unclassified",
    ]
    summary: str
    uncertainty_note: str


class SpaceWeatherExplanation(BaseModel):
    official_classification: str
    observed_or_forecast: Literal["Observed", "Forecast", "Mixed"]
    information_type: Literal["Explained"] = "Explained"
    technical_explanation: str
    simple_explanation: str
    potential_technology_impacts: List[TechnologyImpactItem]
    confidence_and_limitations: str
    source_reference: str


class SpaceWeatherEvent(BaseModel):
    event_id: str
    name: str
    category: EventCategory
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    peak_time: Optional[str] = None
    retrieved_at: str
    source: str
    source_url: Optional[str] = None
    official_classification: str = "Not classified"
    information_type: Literal["Observed", "Forecast"] = "Observed"
    description: str
    raw_metrics: Dict[str, Any] = Field(default_factory=dict)
    explanation: SpaceWeatherExplanation


class NOAAAlertItem(BaseModel):
    alert_id: str
    product_id: str
    issue_datetime: Optional[str] = None
    retrieved_at: str
    source: str = "NOAA Space Weather Prediction Center (SWPC)"
    message: str
    parsed_scale: str = "Not classified"
    information_type: Literal["Observed", "Forecast"] = "Observed"
    explanation: SpaceWeatherExplanation


class OverviewResponse(BaseModel):
    overall_status: DashboardStatusLevel
    overall_status_note: str
    status_disclaimer: str
    retrieved_at: str
    data_freshness: DataFreshnessStatus
    stale_warning: Optional[str] = None
    metrics: List[MetricCardData]
    latest_alert: Optional[NOAAAlertItem] = None
    current_scales: List[NOAAScaleInfo]
    recent_events: List[SpaceWeatherEvent]
    sources: List[SourceStatus]


class EventsResponse(BaseModel):
    retrieved_at: str
    data_freshness: DataFreshnessStatus
    stale_warning: Optional[str] = None
    total_count: int
    events: List[SpaceWeatherEvent]
    sources: List[SourceStatus]


class AlertsResponse(BaseModel):
    retrieved_at: str
    data_freshness: DataFreshnessStatus
    stale_warning: Optional[str] = None
    alerts: List[NOAAAlertItem]
    sources: List[SourceStatus]


class ScalesResponse(BaseModel):
    retrieved_at: str
    data_freshness: DataFreshnessStatus
    stale_warning: Optional[str] = None
    current_scales: List[NOAAScaleInfo]
    scale_reference: Dict[str, List[Dict[str, str]]]
    sources: List[SourceStatus]


class ImpactAnalysisResponse(BaseModel):
    retrieved_at: str
    data_freshness: DataFreshnessStatus
    stale_warning: Optional[str] = None
    active_summary: SpaceWeatherExplanation
    sector_details: List[TechnologyImpactItem]
    sources: List[SourceStatus]


class TimeSeriesPoint(BaseModel):
    timestamp: str
    value: Optional[float] = None
    label: Optional[str] = None
    missing: bool = False


class EventFrequencyPoint(BaseModel):
    date: str
    solar_flares: int = 0
    cmes: int = 0
    geomagnetic_storms: int = 0
    solar_wind_events: int = 0


class HistoryResponse(BaseModel):
    window: Literal["24h", "7d", "30d"]
    retrieved_at: str
    data_freshness: DataFreshnessStatus
    stale_warning: Optional[str] = None
    data_coverage_note: str
    kp_series: List[TimeSeriesPoint]
    solar_wind_speed_series: List[TimeSeriesPoint]
    xray_flux_series: List[TimeSeriesPoint]
    event_frequency: List[EventFrequencyPoint]
    sources: List[SourceStatus]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    environment: str
    nasa_api_key_configured: bool
    database_ready: bool
    timestamp_utc: str
