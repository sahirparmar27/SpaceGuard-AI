import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from '../App';

const MOCK_OVERVIEW = {
  overall_status: 'Active',
  overall_status_note: 'Solar wind speed is elevated above typical background levels.',
  status_disclaimer:
    'Simplified dashboard summary for readability; it does not replace official NOAA G/R/S space weather alerts.',
  retrieved_at: '2026-12-09T05:00:00Z',
  data_freshness: 'live',
  stale_warning: null,
  metrics: [
    {
      id: 'kp_index',
      label: 'Planetary Kp Index',
      value: 4.33,
      unit: 'Kp (0–9)',
      observation_time: '2026-12-09T04:55:00Z',
      retrieved_at: '2026-12-09T05:00:00Z',
      source: 'NOAA SWPC Planetary K-Index',
      status: 'live',
      information_type: 'Observed',
      brief_explanation: 'Measures global geomagnetic disturbance.',
    },
  ],
  latest_alert: {
    alert_id: 'noaa-WATA50-1',
    product_id: 'WATA50',
    issue_datetime: '2026-12-09T04:30:00Z',
    retrieved_at: '2026-12-09T05:00:00Z',
    source: 'NOAA Space Weather Prediction Center (SWPC)',
    message: 'WATCH: Geomagnetic Storm Category G3 Predicted',
    parsed_scale: 'G3',
    information_type: 'Forecast',
    explanation: {
      official_classification: 'G3 (Strong)',
      observed_or_forecast: 'Forecast',
      information_type: 'Explained',
      technical_explanation: 'Kp = 7.',
      simple_explanation: 'An official G3 (Strong) geomagnetic storm level has been reported.',
      potential_technology_impacts: [],
      confidence_and_limitations: 'Based on official NOAA G-scale thresholds.',
      source_reference: 'NOAA SWPC Alert (WATA50)',
    },
  },
  current_scales: [
    {
      scale_type: 'G',
      level: 0,
      code: 'G0',
      label: 'None',
      official_description: 'Geomagnetic activity is below storm thresholds.',
      observed_or_forecast: 'Observed',
      timestamp: '2026-12-09T04:55:00Z',
      source: 'NOAA SWPC',
    },
  ],
  recent_events: [],
  sources: [],
};

describe('SpaceGuard AI Dashboard', () => {
  beforeEach(() => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => MOCK_OVERVIEW,
      })
    );
  });

  it('renders overview metrics, timestamps, and plain-language alert interpretation', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText('Planetary Kp Index')).toBeInTheDocument();
    });
    expect(screen.getByText('4.33')).toBeInTheDocument();
    expect(screen.getByText(/An official G3 \(Strong\) geomagnetic storm/i)).toBeInTheDocument();
    expect(screen.getByText('Forecast')).toBeInTheDocument();
  });

  it('supports glossary search and interactive educational quiz in Learn tab', async () => {
    render(<App />);
    await waitFor(() => expect(screen.getByText('Planetary Kp Index')).toBeInTheDocument());

    fireEvent.click(screen.getByRole('button', { name: 'Learn' }));
    expect(screen.getByText('How Solar Activity Interacts With Earth')).toBeInTheDocument();

    const searchInput = screen.getByPlaceholderText('Search glossary...');
    fireEvent.change(searchInput, { target: { value: 'Magnetosphere' } });
    expect(screen.getAllByText('Magnetosphere').length).toBeGreaterThan(0);

    fireEvent.click(screen.getByText('About 8 minutes (at the speed of light)'));
    expect(screen.getByText(/Next Question/i)).toBeInTheDocument();
  });

  it('displays animated SpaceLoadingState while initial fetch is pending', () => {
    vi.stubGlobal('fetch', vi.fn(() => new Promise(() => {})));
    render(<App />);
    expect(screen.getByRole('status')).toBeInTheDocument();
    expect(screen.getByText('Connecting to SpaceGuard AI Telemetry')).toBeInTheDocument();
  });
});
