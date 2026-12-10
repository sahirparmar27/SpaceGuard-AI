import React from 'react';
import { Radio } from 'lucide-react';

interface SpaceLoadingStateProps {
  title?: string;
  subtitle?: string;
}

export const SpaceLoadingState: React.FC<SpaceLoadingStateProps> = ({
  title = 'Acquiring Space Weather Telemetry',
  subtitle = 'Fetching authentic observations from NOAA SWPC & NASA DONKI...',
}) => {
  return (
    <div
      role="status"
      aria-live="polite"
      className="space-y-6 rounded-2xl border border-slate-800 bg-space-900/90 p-8 shadow-lg"
    >
      <div className="flex flex-col items-center justify-center py-4 text-center">
        {/* Orbital Radar Animation */}
        <div className="relative flex h-24 w-24 items-center justify-center">
          <div className="absolute inset-0 rounded-full border border-cyan-500/20" />
          <div
            className="absolute inset-0 animate-spin rounded-full border-2 border-transparent border-t-cyan-400 border-r-violet-400"
            style={{ animationDuration: '2.2s' }}
          />
          <div
            className="absolute inset-3 animate-spin rounded-full border-2 border-transparent border-b-sky-400 border-l-cyan-300/60"
            style={{ animationDuration: '1.5s', animationDirection: 'reverse' }}
          />
          <div className="flex h-11 w-11 items-center justify-center rounded-full bg-gradient-to-br from-cyan-500/25 to-violet-600/30 ring-1 ring-cyan-400/40">
            <Radio className="h-5 w-5 animate-pulse text-cyan-300" />
          </div>
        </div>

        <h2 className="mt-5 text-base font-semibold text-white">{title}</h2>
        <p className="mt-1 max-w-md text-xs leading-relaxed text-slate-400">{subtitle}</p>
        
      </div>

      {/* Subtle Telemetry Skeleton Placeholders */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[1, 2, 3, 4].map((idx) => (
          <div
            key={idx}
            className="animate-pulse rounded-xl border border-slate-800/80 bg-space-950/70 p-4"
          >
            <div className="h-3 w-24 rounded bg-slate-800" />
            <div className="mt-3 h-7 w-16 rounded bg-slate-800/90" />
            <div className="mt-3 h-2.5 w-full rounded bg-slate-800/70" />
            <div className="mt-1.5 h-2.5 w-2/3 rounded bg-slate-800/70" />
          </div>
        ))}
      </div>
    </div>
  );
};
