import React, { useMemo, useState } from 'react';
import { ExternalLink, Filter, Search, X } from 'lucide-react';
import type { EventCategory, EventsResponse, SpaceWeatherEvent } from '../types/spaceWeather';
import { FreshnessWarningBanner, InfoTypeBadge, formatUtcTime } from './StatusAndBadges';
import { SpaceLoadingState } from './SpaceLoadingState';

interface LiveEventsSectionProps {
  data: EventsResponse | null;
  loading: boolean;
  error: string | null;
  selectedEvent: SpaceWeatherEvent | null;
  onSelectEvent: (ev: SpaceWeatherEvent | null) => void;
}

const CATEGORIES: Array<'All' | EventCategory> = [
  'All',
  'Solar Flare',
  'Coronal Mass Ejection',
  'Geomagnetic Storm',
  'Solar Wind Event',
];

export const LiveEventsSection: React.FC<LiveEventsSectionProps> = ({
  data,
  loading,
  error,
  selectedEvent,
  onSelectEvent,
}) => {
  const [categoryFilter, setCategoryFilter] = useState<'All' | EventCategory>('All');
  const [search, setSearch] = useState('');

  const filteredEvents = useMemo(() => {
    const events = data?.events || [];
    return events.filter((ev) => {
      if (categoryFilter !== 'All' && ev.category !== categoryFilter) return false;
      if (!search.trim()) return true;
      const q = search.toLowerCase();
      return (
        ev.name.toLowerCase().includes(q) ||
        ev.description.toLowerCase().includes(q) ||
        ev.official_classification.toLowerCase().includes(q) ||
        ev.category.toLowerCase().includes(q)
      );
    });
  }, [data, categoryFilter, search]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-space-900/90 p-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">Live Space Weather Event Feed</h1>
          <p className="mt-1 text-sm text-slate-400">
            Chronological NASA DONKI detections with official classifications and SpaceGuard plain-language explanations.
          </p>
        </div>
        {data && (
          <div className="text-xs text-slate-400">
            Retrieved:{' '}
            <span className="font-mono text-slate-200">{formatUtcTime(data.retrieved_at)}</span>
          </div>
        )}
      </div>

      {data && <FreshnessWarningBanner warning={data.stale_warning} />}

      {/* Filter & Search Bar */}
      <div className="flex flex-col gap-3 rounded-2xl border border-slate-800 bg-space-900/70 p-4 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex flex-wrap items-center gap-2">
          <Filter className="mr-1 h-4 w-4 text-slate-400" />
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setCategoryFilter(cat)}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                categoryFilter === cat
                  ? 'bg-cyan-500/20 text-cyan-300 ring-1 ring-cyan-500/40'
                  : 'bg-space-950/70 text-slate-300 hover:bg-slate-800'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="relative w-full lg:w-72">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search classification, region, event..."
            className="w-full rounded-lg border border-slate-700 bg-space-950 py-2 pl-9 pr-3 text-xs text-slate-100 placeholder:text-slate-500 focus:border-cyan-500 focus:outline-none"
          />
        </div>
      </div>

      {loading && (
        <SpaceLoadingState
          title="Loading Live Space Weather Event Stream"
          subtitle="Retrieving recent solar flares, CMEs, geomagnetic storms, and solar wind events..."
        />
      )}

      {error && (
        <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
          Failed to load events: {error}
        </div>
      )}

      {!loading && !error && filteredEvents.length === 0 && (
        <div className="rounded-2xl border border-slate-800 bg-space-900/70 p-10 text-center text-sm text-slate-400">
          No events match the selected filter in the last 30 days.
        </div>
      )}

      <div className="space-y-3">
        {filteredEvents.map((ev) => (
          <article
            key={ev.event_id}
            className="rounded-2xl border border-slate-800 bg-space-900/85 p-5 transition hover:border-cyan-500/35"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-md bg-slate-800 px-2.5 py-0.5 text-xs font-medium text-cyan-300">
                    {ev.category}
                  </span>
                  <InfoTypeBadge type={ev.information_type} />
                  <span className="rounded-md border border-slate-700 bg-space-950 px-2 py-0.5 font-mono text-xs text-slate-200">
                    {ev.official_classification}
                  </span>
                </div>
                <h3 className="mt-2 text-base font-semibold text-white">{ev.name}</h3>
              </div>
              <button
                type="button"
                onClick={() => onSelectEvent(ev)}
                className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-3 py-1.5 text-xs font-medium text-cyan-300 transition hover:bg-cyan-500/20"
              >
                Inspect &amp; Explain
              </button>
            </div>

            <p className="mt-3 text-sm leading-relaxed text-slate-300">
              {ev.explanation.simple_explanation}
            </p>

            <div className="mt-4 grid gap-2 border-t border-slate-800/80 pt-3 text-xs text-slate-400 sm:grid-cols-3">
              <div>
                Start: <span className="font-mono text-slate-200">{formatUtcTime(ev.start_time)}</span>
              </div>
              <div>
                End:{' '}
                <span className="font-mono text-slate-200">
                  {ev.end_time ? formatUtcTime(ev.end_time) : 'Not reported'}
                </span>
              </div>
              <div>
                Source: <span className="text-slate-200">{ev.source}</span>
              </div>
            </div>
          </article>
        ))}
      </div>

      {/* Event Detail Modal */}
      {selectedEvent && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
          role="dialog"
          aria-modal="true"
          aria-label={selectedEvent.name}
        >
          <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl border border-slate-700 bg-space-900 p-6 shadow-2xl">
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-md bg-slate-800 px-2.5 py-0.5 text-xs font-medium text-cyan-300">
                    {selectedEvent.category}
                  </span>
                  <InfoTypeBadge type={selectedEvent.information_type} />
                  <span className="font-mono text-xs text-slate-300">
                    Official: {selectedEvent.official_classification}
                  </span>
                </div>
                <h2 className="mt-2 text-lg font-bold text-white">{selectedEvent.name}</h2>
              </div>
              <button
                type="button"
                onClick={() => onSelectEvent(null)}
                className="rounded-lg border border-slate-700 p-1.5 text-slate-400 hover:text-white"
                aria-label="Close detail view"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="mt-4 space-y-4">
              <div className="rounded-xl border border-violet-500/30 bg-violet-950/20 p-4">
                <div className="mb-1.5 flex items-center justify-between">
                  <span className="text-xs font-semibold text-violet-300">
                    Simple Language Explanation
                  </span>
                  <InfoTypeBadge type="Explained" />
                </div>
                <p className="text-sm leading-relaxed text-slate-100">
                  {selectedEvent.explanation.simple_explanation}
                </p>
              </div>

              <div className="rounded-xl border border-slate-800 bg-space-950/70 p-4">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  Technical Scientific Record
                </h3>
                <p className="mt-1.5 text-sm text-slate-200">
                  {selectedEvent.explanation.technical_explanation}
                </p>
                <p className="mt-2 text-xs text-slate-400">{selectedEvent.description}</p>
                <div className="mt-3 grid gap-2 text-xs text-slate-400 sm:grid-cols-2">
                  <div>
                    Start: <span className="font-mono text-slate-200">{formatUtcTime(selectedEvent.start_time)}</span>
                  </div>
                  <div>
                    Retrieved: <span className="font-mono text-slate-200">{formatUtcTime(selectedEvent.retrieved_at)}</span>
                  </div>
                </div>
              </div>

              <div>
                <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-400">
                  Potential Technology Impacts
                </h3>
                <div className="space-y-2">
                  {selectedEvent.explanation.potential_technology_impacts.map((imp) => (
                    <div
                      key={imp.sector}
                      className="rounded-xl border border-slate-800 bg-space-950/60 p-3"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-white">{imp.sector}</span>
                        <span className="rounded-full border border-slate-700 bg-space-900 px-2 py-0.5 text-[11px] text-cyan-300">
                          {imp.relevance}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-300">{imp.summary}</p>
                      <p className="mt-1 text-[11px] text-slate-400">{imp.uncertainty_note}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-xl border border-slate-800 bg-space-950/60 p-3 text-xs text-slate-400">
                <p>
                  <strong className="text-slate-200">Confidence &amp; Limitations:</strong>{' '}
                  {selectedEvent.explanation.confidence_and_limitations}
                </p>
                <p className="mt-1">
                  <strong className="text-slate-200">Source Reference:</strong>{' '}
                  {selectedEvent.explanation.source_reference}
                </p>
                {selectedEvent.source_url && (
                  <a
                    href={selectedEvent.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="mt-2 inline-flex items-center gap-1 text-cyan-400 hover:underline"
                  >
                    Open official NASA DONKI record <ExternalLink className="h-3 w-3" />
                  </a>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
