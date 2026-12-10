import type {
  EventsResponse,
  HistoryResponse,
  ImpactAnalysisResponse,
  OverviewResponse,
  ScalesResponse,
} from '../types/spaceWeather';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
const REQUEST_TIMEOUT_MS = 45_000;

async function fetchWithTimeout(url: string, timeoutMs: number): Promise<Response> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, {
      headers: { Accept: 'application/json' },
      signal: controller.signal,
    });
  } finally {
    clearTimeout(timer);
  }
}

async function requestJson<T>(path: string, retries = 1): Promise<T> {
  const url = `${API_BASE}${path}`;
  let lastError: Error | null = null;

  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      const response = await fetchWithTimeout(url, REQUEST_TIMEOUT_MS);
      if (!response.ok) {
        if (response.status >= 502 && response.status <= 504 && attempt < retries) {
          await new Promise((r) => setTimeout(r, 1500));
          continue;
        }
        throw new Error(`API request failed (${response.status}): ${response.statusText}`);
      }
      return (await response.json()) as T;
    } catch (err) {
      lastError =
        err instanceof Error
          ? err.name === 'AbortError'
            ? new Error('Request timed out while waiting for the backend service.')
            : err
          : new Error('Unable to reach SpaceGuard API');
      if (attempt < retries) {
        await new Promise((r) => setTimeout(r, 1500));
      }
    }
  }

  throw lastError || new Error('Unable to reach SpaceGuard API');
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
