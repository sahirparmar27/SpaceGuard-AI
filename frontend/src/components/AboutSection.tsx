import React from 'react';
import { Database, Eye, ShieldCheck } from 'lucide-react';
import type { SourceStatus } from '../types/spaceWeather';
import { formatUtcTime } from './StatusAndBadges';

interface AboutSectionProps {
  sources: SourceStatus[];
}

export const AboutSection: React.FC<AboutSectionProps> = ({ sources }) => {
  return (
    <div className="space-y-6">
      <section className="rounded-2xl border border-slate-800 bg-space-900/90 p-6">
        <h1 className="text-xl font-bold text-white">About SpaceGuard AI</h1>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-300">
          SpaceGuard AI is an educational and operational space-weather awareness platform. It ingests authentic scientific telemetry from NOAA’s Space Weather Prediction Center (SWPC) and NASA’s Space Weather Database Of Notifications, Knowledge, Information (DONKI), validates every observation in UTC, and translates technical indices into clear, responsible explanations.
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <div className="rounded-xl border border-slate-800 bg-space-950/70 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-cyan-300">
              <Eye className="h-4 w-4" />
              Observed vs. Forecast vs. Explained
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-300">
              Every card separates direct instrument measurements (<strong className="text-white">Observed</strong>), official agency watches/outlooks (<strong className="text-white">Forecast</strong>), and SpaceGuard AI’s plain-language summary (<strong className="text-white">Explained</strong>).
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-space-950/70 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-violet-300">
              <ShieldCheck className="h-4 w-4" />
              Scientific Responsibility
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-300">
              SpaceGuard AI never invents composite severity scores, never fabricates missing sensor intervals, and never claims guaranteed blackouts or outages. Unclassified events are labeled <span className="font-mono text-white">Not classified</span>.
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-space-950/70 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-emerald-300">
              <Database className="h-4 w-4" />
              Official Public Data Sources
            </div>
            <p className="mt-2 text-xs leading-relaxed text-slate-300">
              Telemetry is retrieved server-side from NOAA SWPC JSON feeds (Kp, DSCOVR solar wind &amp; IMF, GOES X-ray, NOAA Alerts &amp; Scales) and NASA DONKI (FLR, CME, GST, IPS, HSS).
            </p>
          </div>
        </div>
      </section>

      {/* Live Upstream Source Provenance Table */}
      <section className="rounded-2xl border border-slate-800 bg-space-900/90 p-6">
        <h2 className="text-base font-semibold text-white">Connected Upstream Feed Status</h2>
        <p className="mt-1 text-xs text-slate-400">
          Real-time transparency into observation timestamps, retrieval timestamps, and cache state.
        </p>

        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="py-2.5 pr-4 font-semibold">Feed</th>
                <th className="py-2.5 pr-4 font-semibold">Status</th>
                <th className="py-2.5 pr-4 font-semibold">Latest Observation</th>
                <th className="py-2.5 pr-4 font-semibold">Retrieved At</th>
                <th className="py-2.5 font-semibold">Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {sources.map((src) => (
                <tr key={src.source_name}>
                  <td className="py-2.5 pr-4 font-medium text-slate-200">{src.source_name}</td>
                  <td className="py-2.5 pr-4 font-mono text-cyan-300">{src.status}</td>
                  <td className="py-2.5 pr-4 font-mono text-slate-300">
                    {formatUtcTime(src.latest_observation_time)}
                  </td>
                  <td className="py-2.5 pr-4 font-mono text-slate-300">
                    {formatUtcTime(src.last_retrieved_at)}
                  </td>
                  <td className="py-2.5 text-slate-400">
                    {src.error_message || (src.using_cache ? 'Served from fresh TTL cache' : 'Direct upstream response')}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
