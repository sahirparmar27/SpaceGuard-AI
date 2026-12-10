import React, { useState } from 'react';
import { Compass, Cpu, Plane, Radio, Satellite, Zap } from 'lucide-react';
import type { ImpactAnalysisResponse, ScalesResponse } from '../types/spaceWeather';
import { FreshnessWarningBanner, InfoTypeBadge, formatUtcTime } from './StatusAndBadges';
import { SpaceLoadingState } from './SpaceLoadingState';

interface ImpactAndSeveritySectionProps {
  impactData: ImpactAnalysisResponse | null;
  scalesData: ScalesResponse | null;
  loading: boolean;
  error: string | null;
}

const SECTOR_ICONS: Record<string, React.ReactNode> = {
  'GPS & GNSS Systems': <Compass className="h-5 w-5 text-cyan-400" />,
  'High-Frequency Radio Communication': <Radio className="h-5 w-5 text-sky-400" />,
  'Satellite Operations': <Satellite className="h-5 w-5 text-violet-400" />,
  'Power Infrastructure': <Zap className="h-5 w-5 text-amber-400" />,
  'Aviation & Polar Routes': <Plane className="h-5 w-5 text-indigo-400" />,
};

function relevanceBadgeClass(rel: string): string {
  if (rel === 'None expected') return 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300';
  if (rel === 'Possible minor effects') return 'border-sky-500/30 bg-sky-500/10 text-sky-300';
  if (rel === 'Possible moderate effects')
    return 'border-amber-500/30 bg-amber-500/15 text-amber-300';
  if (rel === 'Possible significant effects')
    return 'border-rose-500/40 bg-rose-500/15 text-rose-300';
  return 'border-slate-700 bg-slate-800 text-slate-300';
}

export const ImpactAndSeveritySection: React.FC<ImpactAndSeveritySectionProps> = ({
  impactData,
  scalesData,
  loading,
  error,
}) => {
  const [activeScaleTab, setActiveScaleTab] = useState<'G' | 'R' | 'S'>('G');

  if (loading) {
    return (
      <SpaceLoadingState
        title="Loading Severity Scales & Impact Analysis"
        subtitle="Mapping official NOAA G/R/S thresholds across GPS, HF radio, satellites, power, and aviation..."
      />
    );
  }

  if (error) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        Failed to load impact analysis: {error}
      </div>
    );
  }

  const referenceRows = scalesData?.scale_reference?.[activeScaleTab] || [];

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-800 bg-space-900/90 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h1 className="text-xl font-bold text-white">
              Intelligent Impact &amp; Official Severity Intelligence
            </h1>
            <p className="mt-1 text-sm text-slate-400">
              Evidence-based translation of official NOAA G, R, and S scales into potential technological considerations—without invented scores or outage claims.
            </p>
          </div>
          {impactData && (
            <span className="font-mono text-xs text-slate-400">
              Retrieved: {formatUtcTime(impactData.retrieved_at)}
            </span>
          )}
        </div>
      </div>

      <FreshnessWarningBanner
        warning={impactData?.stale_warning || scalesData?.stale_warning || null}
      />

      {/* Current Official Scales */}
      {scalesData && (
        <section className="grid gap-4 md:grid-cols-3">
          {scalesData.current_scales.map((scale) => (
            <div
              key={scale.scale_type}
              className="rounded-2xl border border-slate-800 bg-space-900/85 p-5"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
                  {scale.scale_type === 'G'
                    ? 'Geomagnetic Storm (G)'
                    : scale.scale_type === 'R'
                    ? 'Radio Blackout (R)'
                    : 'Radiation Storm (S)'}
                </span>
                <InfoTypeBadge type={scale.observed_or_forecast} />
              </div>
              <div className="mt-3 flex items-baseline gap-2">
                <span className="font-mono text-3xl font-bold text-white">{scale.code}</span>
                <span className="text-sm font-medium text-slate-300">{scale.label}</span>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-slate-300">
                {scale.official_description}
              </p>
              <div className="mt-3 text-[11px] text-slate-500">
                Observed: {formatUtcTime(scale.timestamp)} • {scale.source}
              </div>
            </div>
          ))}
        </section>
      )}

      {/* Active Plain-Language Interpretation */}
      {impactData && (
        <section className="rounded-2xl border border-violet-500/30 bg-gradient-to-br from-violet-950/25 via-space-900 to-space-900 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Cpu className="h-5 w-5 text-violet-400" />
              <h2 className="text-base font-semibold text-white">
                SpaceGuard AI Interpretation Summary
              </h2>
            </div>
            <div className="flex items-center gap-2">
              <InfoTypeBadge type={impactData.active_summary.observed_or_forecast} />
              <InfoTypeBadge type="Explained" />
            </div>
          </div>

          <div className="mt-3 text-xs font-mono text-cyan-300">
            Official Classification: {impactData.active_summary.official_classification}
          </div>
          <p className="mt-3 text-sm leading-relaxed text-slate-100">
            {impactData.active_summary.simple_explanation}
          </p>
          <p className="mt-3 text-xs leading-relaxed text-slate-300">
            <strong className="text-slate-200">Technical Basis:</strong>{' '}
            {impactData.active_summary.technical_explanation}
          </p>
          <p className="mt-2 text-xs leading-relaxed text-slate-400">
            <strong className="text-slate-300">Confidence &amp; Uncertainty:</strong>{' '}
            {impactData.active_summary.confidence_and_limitations}
          </p>
          <p className="mt-1 text-[11px] text-slate-500">
            Source Reference: {impactData.active_summary.source_reference}
          </p>
        </section>
      )}

      {/* 5 Technology Infrastructure Sectors */}
      {impactData && (
        <section>
          <h2 className="mb-3 text-base font-semibold text-white">
            Technology Sector Assessment (5 Infrastructure Domains)
          </h2>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {impactData.sector_details.map((sector) => (
              <article
                key={sector.sector}
                className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-space-900/90 p-5"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2.5">
                      {SECTOR_ICONS[sector.sector]}
                      <h3 className="text-sm font-semibold text-white">{sector.sector}</h3>
                    </div>
                  </div>
                  <div className="mt-3">
                    <span
                      className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-medium ${relevanceBadgeClass(
                        sector.relevance
                      )}`}
                    >
                      {sector.relevance}
                    </span>
                  </div>
                  <p className="mt-3 text-xs leading-relaxed text-slate-200">{sector.summary}</p>
                </div>
                <p className="mt-4 border-t border-slate-800/80 pt-2.5 text-[11px] leading-relaxed text-slate-400">
                  {sector.uncertainty_note}
                </p>
              </article>
            ))}
          </div>
        </section>
      )}

      {/* Official NOAA Scale Reference Table */}
      {scalesData && (
        <section className="rounded-2xl border border-slate-800 bg-space-900/85 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-semibold text-white">
                Official NOAA Space Weather Scale Explorer
              </h2>
              <p className="text-xs text-slate-400">
                Flare X-ray classes, CME speeds, and geomagnetic storms are kept on their distinct official scales—never merged into a synthetic score.
              </p>
            </div>
            <div className="flex gap-1.5 rounded-lg border border-slate-800 bg-space-950 p-1">
              {(['G', 'R', 'S'] as const).map((tab) => (
                <button
                  key={tab}
                  type="button"
                  onClick={() => setActiveScaleTab(tab)}
                  className={`rounded-md px-3 py-1.5 text-xs font-semibold transition ${
                    activeScaleTab === tab
                      ? 'bg-cyan-500/20 text-cyan-300'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  {tab}-Scale
                </button>
              ))}
            </div>
          </div>

          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400">
                  <th className="py-2.5 pr-4 font-semibold">Level</th>
                  <th className="py-2.5 pr-4 font-semibold">Category</th>
                  <th className="py-2.5 font-semibold">Official NOAA Description &amp; Potential Effects</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {referenceRows.map((row) => (
                  <tr key={row.code} className="hover:bg-space-850/40">
                    <td className="py-3 pr-4 font-mono font-bold text-cyan-300">{row.code}</td>
                    <td className="py-3 pr-4 font-medium text-white">{row.label}</td>
                    <td className="py-3 leading-relaxed text-slate-300">{row.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
};
