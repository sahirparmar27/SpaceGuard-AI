import React from 'react';
import { AlertTriangle, CheckCircle2, Clock, HelpCircle, WifiOff } from 'lucide-react';
import type { DashboardStatusLevel, DataFreshnessStatus } from '../types/spaceWeather';

export function formatUtcTime(iso: string | null | undefined): string {
  if (!iso) return 'Unavailable';
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return 'Invalid timestamp';
  return dt.toISOString().replace('T', ' ').slice(0, 19) + ' UTC';
}

export const InfoTypeBadge: React.FC<{ type: 'Observed' | 'Forecast' | 'Explained' | 'Mixed' }> = ({
  type,
}) => {
  const styles: Record<string, string> = {
    Observed: 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30',
    Forecast: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
    Explained: 'bg-violet-500/15 text-violet-300 border-violet-500/30',
    Mixed: 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
  };
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[11px] font-medium tracking-wide ${
        styles[type] || styles.Observed
      }`}
    >
      {type}
    </span>
  );
};

export const DashboardStatusBadge: React.FC<{ status: DashboardStatusLevel }> = ({ status }) => {
  const map: Record<DashboardStatusLevel, { cls: string; dot: string }> = {
    Quiet: { cls: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30', dot: 'bg-emerald-400' },
    Unsettled: { cls: 'bg-sky-500/15 text-sky-300 border-sky-500/30', dot: 'bg-sky-400' },
    Active: { cls: 'bg-amber-500/15 text-amber-300 border-amber-500/30', dot: 'bg-amber-400' },
    'Storm conditions': {
      cls: 'bg-rose-500/15 text-rose-300 border-rose-500/40',
      dot: 'bg-rose-400',
    },
    Unavailable: { cls: 'bg-slate-700/40 text-slate-300 border-slate-600', dot: 'bg-slate-400' },
  };
  const cfg = map[status] || map.Unavailable;
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-sm font-semibold ${cfg.cls}`}
    >
      <span className={`h-2.5 w-2.5 rounded-full ${cfg.dot}`} />
      {status}
    </span>
  );
};

export const FreshnessPill: React.FC<{ status: DataFreshnessStatus }> = ({ status }) => {
  if (status === 'live') {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-300">
        <CheckCircle2 className="h-3.5 w-3.5" />
        Live Upstream
      </span>
    );
  }
  if (status === 'cached_fresh') {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-2.5 py-1 text-xs font-medium text-cyan-300">
        <Clock className="h-3.5 w-3.5" />
        Cached (Fresh)
      </span>
    );
  }
  if (status === 'stale') {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/40 bg-amber-500/15 px-2.5 py-1 text-xs font-medium text-amber-300">
        <AlertTriangle className="h-3.5 w-3.5" />
        Stale / Partial Cache
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-rose-500/40 bg-rose-500/15 px-2.5 py-1 text-xs font-medium text-rose-300">
      <WifiOff className="h-3.5 w-3.5" />
      Feed Unavailable
    </span>
  );
};

export const FreshnessWarningBanner: React.FC<{ warning: string | null }> = ({ warning }) => {
  if (!warning) return null;
  return (
    <div
      role="alert"
      className="flex items-start gap-3 rounded-xl border border-amber-500/40 bg-amber-950/35 px-4 py-3 text-sm text-amber-200"
    >
      <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
      <div>
        <p className="font-semibold text-amber-100">Data Freshness Notice</p>
        <p className="mt-0.5 text-xs leading-relaxed text-amber-200/90">{warning}</p>
      </div>
    </div>
  );
};

export const TooltipTerm: React.FC<{ term: string; tip: string }> = ({ term, tip }) => (
  <span className="group relative inline-flex items-center gap-1 border-b border-dotted border-cyan-400/50 cursor-help">
    <span>{term}</span>
    <HelpCircle className="h-3.5 w-3.5 text-cyan-400/80" />
    <span className="pointer-events-none absolute bottom-full left-1/2 z-30 mb-2 w-64 -translate-x-1/2 rounded-lg border border-slate-700 bg-space-900 p-2.5 text-xs font-normal leading-relaxed text-slate-200 opacity-0 shadow-xl transition-opacity group-hover:opacity-100">
      {tip}
    </span>
  </span>
);
