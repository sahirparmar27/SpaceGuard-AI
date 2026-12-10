import React, { useState } from 'react';
import { Menu, RefreshCw, X } from 'lucide-react';
import type { DataFreshnessStatus } from '../types/spaceWeather';
import { FreshnessPill, formatUtcTime } from './StatusAndBadges';

const SpaceGuardLogo: React.FC = () => (
  <svg
    viewBox="0 0 64 64"
    className="h-9 w-9 shrink-0 rounded-xl ring-1 ring-cyan-400/40"
    aria-hidden="true"
  >
    <defs>
      <linearGradient id="navBg" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#080f24" />
        <stop offset="100%" stopColor="#132047" />
      </linearGradient>
      <linearGradient id="navShield" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="#22d3ee" />
        <stop offset="100%" stopColor="#8b5cf6" />
      </linearGradient>
    </defs>
    <rect width="64" height="64" rx="16" fill="url(#navBg)" />
    <path
      d="M32 12 L48 18 V31 C48 41.5 41 49.5 32 53 C23 49.5 16 41.5 16 31 V18 Z"
      fill="none"
      stroke="url(#navShield)"
      strokeWidth="3.5"
      strokeLinejoin="round"
    />
    <circle cx="32" cy="31" r="6" fill="#22d3ee" />
    <ellipse
      cx="32"
      cy="31"
      rx="13"
      ry="5.5"
      transform="rotate(-24 32 31)"
      fill="none"
      stroke="#a5f3fc"
      strokeWidth="2"
      strokeOpacity="0.85"
    />
  </svg>
);

export type NavTab =
  | 'overview'
  | 'events'
  | 'impact'
  | 'history'
  | 'learn'
  | 'about';

interface NavbarProps {
  activeTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  freshness: DataFreshnessStatus;
  lastUpdated: string | null;
  onRefresh: () => void;
  refreshing: boolean;
}

const NAV_ITEMS: Array<{ id: NavTab; label: string }> = [
  { id: 'overview', label: 'Overview' },
  { id: 'events', label: 'Live Events' },
  { id: 'impact', label: 'Impact Analysis' },
  { id: 'history', label: 'Historical Data' },
  { id: 'learn', label: 'Learn' },
  { id: 'about', label: 'About' },
];

export const Navbar: React.FC<NavbarProps> = ({
  activeTab,
  onSelectTab,
  freshness,
  lastUpdated,
  onRefresh,
  refreshing,
}) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-slate-800/80 bg-space-950/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <button
          type="button"
          onClick={() => onSelectTab('overview')}
          className="flex items-center gap-2.5 text-left"
        >
          <SpaceGuardLogo />
          <div>
            <span className="block text-base font-bold tracking-tight text-white">
              SpaceGuard <span className="text-cyan-400">AI</span>
            </span>
            <span className="hidden text-[11px] text-slate-400 sm:block">
              Space Weather Intelligence
            </span>
          </div>
        </button>

        <nav className="hidden items-center gap-1 md:flex" aria-label="Primary Navigation">
          {NAV_ITEMS.map((item) => {
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectTab(item.id)}
                className={`rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  active
                    ? 'bg-cyan-500/15 text-cyan-300 ring-1 ring-cyan-500/30'
                    : 'text-slate-300 hover:bg-slate-800/70 hover:text-white'
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="flex items-center gap-2.5">
          <div className="hidden text-right lg:block">
            <div className="text-[11px] text-slate-400">Retrieved</div>
            <div className="font-mono text-[11px] text-slate-200">
              {formatUtcTime(lastUpdated)}
            </div>
          </div>
          <FreshnessPill status={freshness} />
          <button
            type="button"
            onClick={onRefresh}
            disabled={refreshing}
            title="Refresh space weather data"
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-space-900 px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-cyan-500/50 hover:text-cyan-200 disabled:opacity-50"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${refreshing ? 'animate-spin' : ''}`} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
          <button
            type="button"
            onClick={() => setMobileOpen((v) => !v)}
            className="rounded-lg border border-slate-700 p-2 text-slate-300 md:hidden"
            aria-label="Toggle Menu"
          >
            {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-slate-800 bg-space-900 px-4 py-3 md:hidden">
          <div className="grid grid-cols-2 gap-2">
            {NAV_ITEMS.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  onSelectTab(item.id);
                  setMobileOpen(false);
                }}
                className={`rounded-lg px-3 py-2 text-left text-sm font-medium ${
                  activeTab === item.id
                    ? 'bg-cyan-500/15 text-cyan-300 ring-1 ring-cyan-500/30'
                    : 'text-slate-300 hover:bg-slate-800'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>
        </div>
      )}
      {refreshing && (
        <div className="h-0.5 w-full overflow-hidden bg-space-900">
          <div className="h-full w-1/3 animate-loading-sweep bg-gradient-to-r from-transparent via-cyan-400 to-violet-400" />
        </div>
      )}
    </header>
  );
};
