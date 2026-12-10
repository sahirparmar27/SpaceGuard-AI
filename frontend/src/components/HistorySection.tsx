import React from 'react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertCircle } from 'lucide-react';
import type { HistoryResponse } from '../types/spaceWeather';
import { FreshnessWarningBanner, formatUtcTime } from './StatusAndBadges';
import { SpaceLoadingState } from './SpaceLoadingState';

interface HistorySectionProps {
  data: HistoryResponse | null;
  windowValue: '24h' | '7d' | '30d';
  onChangeWindow: (w: '24h' | '7d' | '30d') => void;
  loading: boolean;
  error: string | null;
}

function shortAxisTime(iso: string): string {
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return iso;
  return `${String(dt.getUTCMonth() + 1).padStart(2, '0')}/${String(dt.getUTCDate()).padStart(
    2,
    '0'
  )} ${String(dt.getUTCHours()).padStart(2, '0')}:00`;
}

export const HistorySection: React.FC<HistorySectionProps> = ({
  data,
  windowValue,
  onChangeWindow,
  loading,
  error,
}) => {
  const missingWindCount =
    data?.solar_wind_speed_series.filter((p) => p.missing || p.value === null).length || 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-space-900/90 p-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">Historical Activity &amp; Timeline</h1>
          <p className="mt-1 text-sm text-slate-400">
            Observed Kp index, solar wind speed, GOES X-ray flux, and NASA DONKI event frequency. Missing observations remain visible as gaps.
          </p>
        </div>

        <div className="flex items-center gap-1.5 rounded-xl border border-slate-800 bg-space-950 p-1">
          {(['24h', '7d', '30d'] as const).map((w) => (
            <button
              key={w}
              type="button"
              onClick={() => onChangeWindow(w)}
              className={`rounded-lg px-3.5 py-1.5 text-xs font-semibold transition ${
                windowValue === w
                  ? 'bg-cyan-500/20 text-cyan-300 ring-1 ring-cyan-500/40'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Last {w}
            </button>
          ))}
        </div>
      </div>

      {data && <FreshnessWarningBanner warning={data.stale_warning} />}

      {data && (
        <div className="flex items-start gap-2.5 rounded-xl border border-cyan-500/25 bg-cyan-950/20 px-4 py-3 text-xs text-cyan-200">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-cyan-400" />
          <div>
            <p>{data.data_coverage_note}</p>
            <p className="mt-1 text-slate-400">
              Retrieved: <span className="font-mono text-slate-300">{formatUtcTime(data.retrieved_at)}</span>
              {missingWindCount > 0 && (
                <span className="ml-2 text-amber-300">
                  • {missingWindCount} unrecorded solar-wind gap(s) preserved (not interpolated)
                </span>
              )}
            </p>
          </div>
        </div>
      )}

      {loading && (
        <SpaceLoadingState
          title="Loading Historical Telemetry & Timelines"
          subtitle="Assembling observed Kp, solar wind speed, GOES X-ray flux, and event frequency..."
        />
      )}

      {error && (
        <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
          Failed to load historical charts: {error}
        </div>
      )}

      {!loading && !error && data && (
        <div className="grid gap-6 lg:grid-cols-2">
          {/* Kp Index Chart */}
          <section className="rounded-2xl border border-slate-800 bg-space-900/85 p-5">
            <h2 className="text-sm font-semibold text-white">Planetary Kp Index History</h2>
            <p className="mb-4 text-xs text-slate-400">
              Kp ≥ 5 (dashed line) marks the NOAA G1 geomagnetic storm threshold.
            </p>
            <div className="h-64 w-full">
              {data.kp_series.length === 0 ? (
                <div className="flex h-full items-center justify-center text-xs text-slate-500">
                  No Kp observations available for this window.
                </div>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data.kp_series}>
                    <defs>
                      <linearGradient id="kpGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#22d3ee" stopOpacity={0.45} />
                        <stop offset="95%" stopColor="#22d3ee" stopOpacity={0.02} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={shortAxisTime}
                      stroke="#64748b"
                      fontSize={11}
                      minTickGap={24}
                    />
                    <YAxis domain={[0, 9]} stroke="#64748b" fontSize={11} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#080f24',
                        borderColor: '#334155',
                        fontSize: '12px',
                      }}
                      labelFormatter={(val) => formatUtcTime(String(val))}
                    />
                    <ReferenceLine y={5} stroke="#f59e0b" strokeDasharray="4 4" />
                    <Area
                      type="monotone"
                      dataKey="value"
                      name="Kp Index"
                      stroke="#22d3ee"
                      fill="url(#kpGrad)"
                      connectNulls={false}
                      strokeWidth={2}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              )}
            </div>
          </section>

          {/* Solar Wind Speed Chart */}
          <section className="rounded-2xl border border-slate-800 bg-space-900/85 p-5">
            <h2 className="text-sm font-semibold text-white">Solar Wind Speed Trends (km/s)</h2>
            <p className="mb-4 text-xs text-slate-400">
              DSCOVR L1 plasma observations. Line breaks indicate genuine spacecraft telemetry gaps.
            </p>
            <div className="h-64 w-full">
              {data.solar_wind_speed_series.length === 0 ? (
                <div className="flex h-full items-center justify-center text-xs text-slate-500">
                  No solar wind observations available for this window.
                </div>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.solar_wind_speed_series}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={shortAxisTime}
                      stroke="#64748b"
                      fontSize={11}
                      minTickGap={24}
                    />
                    <YAxis stroke="#64748b" fontSize={11} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#080f24',
                        borderColor: '#334155',
                        fontSize: '12px',
                      }}
                      labelFormatter={(val) => formatUtcTime(String(val))}
                    />
                    <Line
                      type="monotone"
                      dataKey="value"
                      name="Speed (km/s)"
                      stroke="#38bdf8"
                      dot={false}
                      connectNulls={false}
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </div>
          </section>

          {/* GOES X-Ray Flux */}
          <section className="rounded-2xl border border-slate-800 bg-space-900/85 p-5">
            <h2 className="text-sm font-semibold text-white">
              GOES Solar X-Ray Flux (0.1–0.8 nm, W/m²)
            </h2>
            <p className="mb-4 text-xs text-slate-400">
              1e-5 W/m² marks M1 (R1) flare intensity; 1e-4 W/m² marks X1 (R3).
            </p>
            <div className="h-64 w-full">
              {data.xray_flux_series.length === 0 ? (
                <div className="flex h-full items-center justify-center text-xs text-slate-500">
                  No GOES X-ray observations available for this window.
                </div>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.xray_flux_series}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={shortAxisTime}
                      stroke="#64748b"
                      fontSize={11}
                      minTickGap={24}
                    />
                    <YAxis
                      stroke="#64748b"
                      fontSize={11}
                      tickFormatter={(v) => Number(v).toExponential(0)}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#080f24',
                        borderColor: '#334155',
                        fontSize: '12px',
                      }}
                      formatter={(val: number) => [val.toExponential(2) + ' W/m²', 'X-Ray Flux']}
                      labelFormatter={(val) => formatUtcTime(String(val))}
                    />
                    <Line
                      type="monotone"
                      dataKey="value"
                      name="X-Ray Flux"
                      stroke="#a78bfa"
                      dot={false}
                      connectNulls={false}
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </div>
          </section>

          {/* Event Frequency Bar Chart */}
          <section className="rounded-2xl border border-slate-800 bg-space-900/85 p-5">
            <h2 className="text-sm font-semibold text-white">
              Recorded Space Weather Event Frequency
            </h2>
            <p className="mb-4 text-xs text-slate-400">
              Daily counts of NASA DONKI solar flares, CMEs, geomagnetic storms, and solar wind events.
            </p>
            <div className="h-64 w-full">
              {data.event_frequency.length === 0 ? (
                <div className="flex h-full items-center justify-center text-xs text-slate-500">
                  No NASA DONKI events recorded during this window.
                </div>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.event_frequency}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
                    <YAxis allowDecimals={false} stroke="#64748b" fontSize={11} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#080f24',
                        borderColor: '#334155',
                        fontSize: '12px',
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: '11px' }} />
                    <Bar dataKey="solar_flares" name="Flares" stackId="a" fill="#f59e0b" />
                    <Bar dataKey="cmes" name="CMEs" stackId="a" fill="#22d3ee" />
                    <Bar dataKey="geomagnetic_storms" name="Geo Storms" stackId="a" fill="#f43f5e" />
                    <Bar dataKey="solar_wind_events" name="Solar Wind" stackId="a" fill="#8b5cf6" />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>
          </section>
        </div>
      )}
    </div>
  );
};
