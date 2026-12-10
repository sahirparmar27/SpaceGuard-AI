import React from 'react';
import {
  Activity,
  ArrowRight,
  Bell,
  Clock,
  Database,
  Gauge,
  Radio,
  Sun,
  Wind,
} from 'lucide-react';
import type { OverviewResponse, SpaceWeatherEvent } from '../types/spaceWeather';
import {
  DashboardStatusBadge,
  FreshnessWarningBanner,
  InfoTypeBadge,
  TooltipTerm,
  formatUtcTime,
} from './StatusAndBadges';
import type { NavTab } from './Navbar';

interface OverviewSectionProps {
  data: OverviewResponse;
  onNavigate: (tab: NavTab) => void;
  onSelectEvent: (event: SpaceWeatherEvent) => void;
}

const METRIC_ICONS: Record<string, React.ReactNode> = {
  kp_index: <Gauge className="h-4 w-4 text-cyan-400" />,
  solar_wind_speed: <Wind className="h-4 w-4 text-sky-400" />,
  solar_wind_density: <Activity className="h-4 w-4 text-indigo-400" />,
  xray_activity: <Sun className="h-4 w-4 text-amber-400" />,
  imf_bz: <Radio className="h-4 w-4 text-violet-400" />,
};

export const OverviewSection: React.FC<OverviewSectionProps> = ({
  data,
  onNavigate,
  onSelectEvent,
}) => {
  return (
    <div className="space-y-6">
      <FreshnessWarningBanner warning={data.stale_warning} />

      {/* Top Status & Official Alert Row */}
      <div className="grid gap-6 lg:grid-cols-12">
        <section className="rounded-2xl border border-slate-800 bg-gradient-to-br from-space-900 via-space-900 to-space-850 p-6 shadow-lg lg:col-span-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
              Space Weather Overview
            </span>
            <InfoTypeBadge type="Explained" />
          </div>

          <div className="mt-4 flex flex-wrap items-center gap-3">
            <DashboardStatusBadge status={data.overall_status} />
            <span className="text-xs text-slate-400">
              Retrieved: <span className="font-mono text-slate-300">{formatUtcTime(data.retrieved_at)}</span>
            </span>
          </div>

          <p className="mt-4 text-sm leading-relaxed text-slate-200">{data.overall_status_note}</p>
          <p className="mt-3 rounded-lg border border-slate-800 bg-space-950/60 px-3 py-2 text-xs text-slate-400">
            {data.status_disclaimer}
          </p>

          {/* Current Official NOAA Scales Strip */}
          <div className="mt-5 grid grid-cols-3 gap-2.5">
            {data.current_scales.map((scale) => (
              <button
                key={scale.scale_type}
                type="button"
                onClick={() => onNavigate('impact')}
                className="rounded-xl border border-slate-800 bg-space-950/70 p-3 text-left transition hover:border-cyan-500/40"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-400">
                    NOAA {scale.scale_type}-Scale
                  </span>
                  <span className="font-mono text-sm font-bold text-cyan-300">{scale.code}</span>
                </div>
                <div className="mt-1 text-xs text-slate-300">{scale.label}</div>
              </button>
            ))}
          </div>
        </section>

        {/* Latest Official Alert */}
        <section className="rounded-2xl border border-slate-800 bg-space-900/90 p-6 shadow-lg lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Bell className="h-4 w-4 text-amber-400" />
              <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-200">
                Latest Official NOAA Alert / Watch
              </h2>
            </div>
            {data.latest_alert && (
              <div className="flex items-center gap-2">
                <InfoTypeBadge type={data.latest_alert.information_type} />
                <span className="rounded-md border border-slate-700 bg-space-950 px-2 py-0.5 font-mono text-xs text-cyan-300">
                  {data.latest_alert.parsed_scale}
                </span>
              </div>
            )}
          </div>

          {data.latest_alert ? (
            <div className="mt-4 space-y-4">
              <div className="rounded-xl border border-violet-500/25 bg-violet-950/20 p-4">
                <div className="mb-1.5 flex items-center justify-between text-xs text-violet-300">
                  <span className="font-semibold">SpaceGuard Plain-Language Interpretation</span>
                  <InfoTypeBadge type="Explained" />
                </div>
                <p className="text-sm leading-relaxed text-slate-100">
                  {data.latest_alert.explanation.simple_explanation}
                </p>
              </div>

              <div className="grid gap-3 text-xs text-slate-400 sm:grid-cols-2">
                <div className="flex items-center gap-1.5">
                  <Clock className="h-3.5 w-3.5 text-slate-500" />
                  Issued:{' '}
                  <span className="font-mono text-slate-200">
                    {formatUtcTime(data.latest_alert.issue_datetime)}
                  </span>
                </div>
                <div className="flex items-center gap-1.5">
                  <Database className="h-3.5 w-3.5 text-slate-500" />
                  Source: <span className="text-slate-200">{data.latest_alert.source}</span>
                </div>
              </div>

              <details className="rounded-lg border border-slate-800 bg-space-950/70 p-3">
                <summary className="cursor-pointer text-xs font-medium text-cyan-300">
                  View original NOAA bulletin ({data.latest_alert.product_id})
                </summary>
                <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-slate-300">
                  {data.latest_alert.message}
                </pre>
              </details>
            </div>
          ) : (
            <div className="mt-6 rounded-xl border border-slate-800 bg-space-950/50 p-6 text-center text-sm text-slate-400">
              No recent official NOAA SWPC alerts were returned from upstream.
            </div>
          )}
        </section>
      </div>

      {/* Telemetry Metrics Grid */}
      <section>
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold text-white">
            Real-Time Space Environment Telemetry
          </h2>
          <span className="text-xs text-slate-400">
            Hover <TooltipTerm term="technical terms" tip="Each metric separates observation time from data retrieval time and shows its official scientific source." /> for context
          </span>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
          {data.metrics.map((metric) => (
            <article
              key={metric.id}
              className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-space-900/90 p-4 transition hover:border-slate-700"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-xs font-medium text-slate-300">
                    {METRIC_ICONS[metric.id] || <Activity className="h-4 w-4 text-cyan-400" />}
                    <span>{metric.label}</span>
                  </div>
                  <InfoTypeBadge type={metric.information_type} />
                </div>

                <div className="mt-3">
                  <div className="font-mono text-2xl font-bold tracking-tight text-white">
                    {metric.value !== null && metric.value !== undefined ? metric.value : '—'}
                  </div>
                  <div className="text-xs text-cyan-300/90">{metric.unit}</div>
                </div>

                <p className="mt-3 text-xs leading-relaxed text-slate-300">
                  {metric.brief_explanation}
                </p>
              </div>

              <div className="mt-4 space-y-1 border-t border-slate-800/80 pt-2.5 text-[11px] text-slate-400">
                <div>
                  Observed:{' '}
                  <span className="font-mono text-slate-300">
                    {formatUtcTime(metric.observation_time)}
                  </span>
                </div>
                <div>
                  Retrieved:{' '}
                  <span className="font-mono text-slate-300">
                    {formatUtcTime(metric.retrieved_at)}
                  </span>
                </div>
                <div className="truncate text-slate-500" title={metric.source}>
                  Source: {metric.source}
                </div>
              </div>
            </article>
          ))}
        </div>
      </section>

      {/* Recent Events Preview */}
      <section className="rounded-2xl border border-slate-800 bg-space-900/80 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">Recent Solar & Geomagnetic Events</h2>
            <p className="text-xs text-slate-400">
              Latest events from NASA DONKI with official classifications and simplified interpretations
            </p>
          </div>
          <button
            type="button"
            onClick={() => onNavigate('events')}
            className="inline-flex items-center gap-1.5 rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-3 py-1.5 text-xs font-medium text-cyan-300 transition hover:bg-cyan-500/20"
          >
            View full feed
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>

        {data.recent_events.length === 0 ? (
          <div className="mt-4 rounded-xl border border-slate-800 bg-space-950/60 p-6 text-center text-sm text-slate-400">
            No NASA DONKI events were returned in the recent window or the upstream feed is currently unavailable.
          </div>
        ) : (
          <div className="mt-4 grid gap-3 md:grid-cols-2">
            {data.recent_events.slice(0, 6).map((ev) => (
              <button
                key={ev.event_id}
                type="button"
                onClick={() => onSelectEvent(ev)}
                className="flex flex-col justify-between rounded-xl border border-slate-800 bg-space-950/70 p-4 text-left transition hover:border-cyan-500/40"
              >
                <div>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="rounded-md bg-slate-800 px-2 py-0.5 text-[11px] font-medium text-cyan-300">
                      {ev.category}
                    </span>
                    <div className="flex items-center gap-1.5">
                      <InfoTypeBadge type={ev.information_type} />
                      <span className="font-mono text-xs text-slate-300">
                        {ev.official_classification}
                      </span>
                    </div>
                  </div>
                  <h3 className="mt-2 text-sm font-semibold text-white">{ev.name}</h3>
                  <p className="mt-1 line-clamp-2 text-xs text-slate-300">
                    {ev.explanation.simple_explanation}
                  </p>
                </div>
                <div className="mt-3 flex items-center justify-between text-[11px] text-slate-400">
                  <span className="font-mono">{formatUtcTime(ev.start_time)}</span>
                  <span className="text-cyan-400">Inspect details →</span>
                </div>
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
