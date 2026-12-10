import type {
  EventsResponse,
  HistoryResponse,
  ImpactAnalysisResponse,
  OverviewResponse,
  ScalesResponse,
} from '../types/spaceWeather';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

async function requestJson<T>(path: string): Promise<T> {
  const url = `${API_BASE}${path}`;
  const response = await fetch(url, {
    headers: { Accept: 'application/json' },
  });
  if (!response.ok) {
    throw new Error(`API request failed (${response.status}): ${response.statusText}`);
  }
  return (await response.json()) as T;
}

export const spaceWeatherApi = {
  getOverview: () => requestJson<OverviewResponse>('/api/overview'),
  getEvents: (category?: string, limit = 60) => {
    const params = new URLSearchParams({ limit: String(limit) });
    if (category && category !== 'All') {
      params.set('category', category);
    }
    return requestJson<EventsResponse>(`/api/events?${params.toString()}`);
  },
  getScales: () => requestJson<ScalesResponse>('/api/scales'),
  getImpactAnalysis: () => requestJson<ImpactAnalysisResponse>('/api/impact-analysis'),
  getHistory: (window: '24h' | '7d' | '30d') =>
    requestJson<HistoryResponse>(`/api/history?window=${window}`),
};
