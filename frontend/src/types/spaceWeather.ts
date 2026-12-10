export type DataFreshnessStatus = 'live' | 'cached_fresh' | 'stale' | 'unavailable';
export type DashboardStatusLevel =
  | 'Quiet'
  | 'Unsettled'
  | 'Active'
  | 'Storm conditions'
  | 'Unavailable';
export type EventCategory =
  | 'Solar Flare'
  | 'Coronal Mass Ejection'
  | 'Geomagnetic Storm'
  | 'Solar Wind Event'
  | 'Official Alert';

export interface SourceStatus {
  source_name: string;
  status: DataFreshnessStatus;
  last_retrieved_at: string | null;
  latest_observation_time: string | null;
  using_cache: boolean;
  error_message: string | null;
}

export interface MetricCardData {
  id: string;
  label: string;
  value: number | string | null;
  unit: string;
  observation_time: string | null;
  retrieved_at: string | null;
  source: string;
  status: DataFreshnessStatus;
  information_type: 'Observed' | 'Forecast';
  brief_explanation: string;
}

export interface NOAAScaleInfo {
  scale_type: 'G' | 'R' | 'S';
  level: number | null;
  code: string;
  label: string;
  official_description: string;
  observed_or_forecast: 'Observed' | 'Forecast';
  timestamp: string | null;
  source: string;
}

export interface TechnologyImpactItem {
  sector:
    | 'GPS & GNSS Systems'
    | 'High-Frequency Radio Communication'
    | 'Satellite Operations'
    | 'Power Infrastructure'
    | 'Aviation & Polar Routes';
  relevance:
    | 'None expected'
    | 'Possible minor effects'
    | 'Possible moderate effects'
    | 'Possible significant effects'
    | 'Not applicable / Unclassified';
  summary: string;
  uncertainty_note: string;
}

export interface SpaceWeatherExplanation {
  official_classification: string;
  observed_or_forecast: 'Observed' | 'Forecast' | 'Mixed';
  information_type: 'Explained';
  technical_explanation: string;
  simple_explanation: string;
  potential_technology_impacts: TechnologyImpactItem[];
  confidence_and_limitations: string;
  source_reference: string;
}

export interface SpaceWeatherEvent {
  event_id: string;
  name: string;
  category: EventCategory;
  start_time: string | null;
  end_time: string | null;
  peak_time: string | null;
  retrieved_at: string;
  source: string;
  source_url: string | null;
  official_classification: string;
  information_type: 'Observed' | 'Forecast';
  description: string;
  raw_metrics: Record<string, unknown>;
  explanation: SpaceWeatherExplanation;
}

export interface NOAAAlertItem {
  alert_id: string;
  product_id: string;
  issue_datetime: string | null;
  retrieved_at: string;
  source: string;
  message: string;
  parsed_scale: string;
  information_type: 'Observed' | 'Forecast';
  explanation: SpaceWeatherExplanation;
}

export interface OverviewResponse {
  overall_status: DashboardStatusLevel;
  overall_status_note: string;
  status_disclaimer: string;
  retrieved_at: string;
  data_freshness: DataFreshnessStatus;
  stale_warning: string | null;
  metrics: MetricCardData[];
  latest_alert: NOAAAlertItem | null;
  current_scales: NOAAScaleInfo[];
  recent_events: SpaceWeatherEvent[];
  sources: SourceStatus[];
}

export interface EventsResponse {
  retrieved_at: string;
  data_freshness: DataFreshnessStatus;
  stale_warning: string | null;
  total_count: number;
  events: SpaceWeatherEvent[];
  sources: SourceStatus[];
}

export interface ScalesResponse {
  retrieved_at: string;
  data_freshness: DataFreshnessStatus;
  stale_warning: string | null;
  current_scales: NOAAScaleInfo[];
  scale_reference: Record<string, Array<{ code: string; label: string; description: string }>>;
  sources: SourceStatus[];
}

export interface ImpactAnalysisResponse {
  retrieved_at: string;
  data_freshness: DataFreshnessStatus;
  stale_warning: string | null;
  active_summary: SpaceWeatherExplanation;
  sector_details: TechnologyImpactItem[];
  sources: SourceStatus[];
}

export interface TimeSeriesPoint {
  timestamp: string;
  value: number | null;
  label: string | null;
  missing: boolean;
}

export interface EventFrequencyPoint {
  date: string;
  solar_flares: number;
  cmes: number;
  geomagnetic_storms: number;
  solar_wind_events: number;
}

export interface HistoryResponse {
  window: '24h' | '7d' | '30d';
  retrieved_at: string;
  data_freshness: DataFreshnessStatus;
  stale_warning: string | null;
  data_coverage_note: string;
  kp_series: TimeSeriesPoint[];
  solar_wind_speed_series: TimeSeriesPoint[];
  xray_flux_series: TimeSeriesPoint[];
  event_frequency: EventFrequencyPoint[];
  sources: SourceStatus[];
}
