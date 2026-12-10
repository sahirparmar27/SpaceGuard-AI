import { useCallback, useEffect, useState } from 'react';
import { spaceWeatherApi } from './api/client';
import { AboutSection } from './components/AboutSection';
import { HistorySection } from './components/HistorySection';
import { ImpactAndSeveritySection } from './components/ImpactAndSeveritySection';
import { LearnSection } from './components/LearnSection';
import { LiveEventsSection } from './components/LiveEventsSection';
import { Navbar, type NavTab } from './components/Navbar';
import { OverviewSection } from './components/OverviewSection';
import { SpaceLoadingState } from './components/SpaceLoadingState';
import type {
  EventsResponse,
  HistoryResponse,
  ImpactAnalysisResponse,
  OverviewResponse,
  ScalesResponse,
  SpaceWeatherEvent,
} from './types/spaceWeather';

export function App() {
  const [activeTab, setActiveTab] = useState<NavTab>('overview');
  const [overview, setOverview] = useState<OverviewResponse | null>(null);
  const [eventsData, setEventsData] = useState<EventsResponse | null>(null);
  const [impactData, setImpactData] = useState<ImpactAnalysisResponse | null>(null);
  const [scalesData, setScalesData] = useState<ScalesResponse | null>(null);
  const [historyData, setHistoryData] = useState<HistoryResponse | null>(null);
  const [historyWindow, setHistoryWindow] = useState<'24h' | '7d' | '30d'>('7d');

  const [selectedEvent, setSelectedEvent] = useState<SpaceWeatherEvent | null>(null);
  const [loadingOverview, setLoadingOverview] = useState(true);
  const [loadingEvents, setLoadingEvents] = useState(false);
  const [loadingImpact, setLoadingImpact] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);

  const [overviewError, setOverviewError] = useState<string | null>(null);
  const [eventsError, setEventsError] = useState<string | null>(null);
  const [impactError, setImpactError] = useState<string | null>(null);
  const [historyError, setHistoryError] = useState<string | null>(null);

  const loadOverview = useCallback(async () => {
    setLoadingOverview(true);
    setOverviewError(null);
    try {
      const res = await spaceWeatherApi.getOverview();
      setOverview(res);
    } catch (err) {
      setOverviewError(err instanceof Error ? err.message : 'Unable to reach SpaceGuard API');
    } finally {
      setLoadingOverview(false);
    }
  }, []);

  const loadEvents = useCallback(async () => {
    setLoadingEvents(true);
    setEventsError(null);
    try {
      const res = await spaceWeatherApi.getEvents();
      setEventsData(res);
    } catch (err) {
      setEventsError(err instanceof Error ? err.message : 'Unable to load events');
    } finally {
      setLoadingEvents(false);
    }
  }, []);

  const loadImpactAndScales = useCallback(async () => {
    setLoadingImpact(true);
    setImpactError(null);
    try {
      const [imp, scl] = await Promise.all([
        spaceWeatherApi.getImpactAnalysis(),
        spaceWeatherApi.getScales(),
      ]);
      setImpactData(imp);
      setScalesData(scl);
    } catch (err) {
      setImpactError(err instanceof Error ? err.message : 'Unable to load impact analysis');
    } finally {
      setLoadingImpact(false);
    }
  }, []);

  const loadHistory = useCallback(async (win: '24h' | '7d' | '30d') => {
    setLoadingHistory(true);
    setHistoryError(null);
    try {
      const res = await spaceWeatherApi.getHistory(win);
      setHistoryData(res);
    } catch (err) {
      setHistoryError(err instanceof Error ? err.message : 'Unable to load historical data');
    } finally {
      setLoadingHistory(false);
    }
  }, []);

  useEffect(() => {
    void loadOverview();
  }, [loadOverview]);

  useEffect(() => {
    if (activeTab === 'events' && !eventsData) {
      void loadEvents();
    } else if (activeTab === 'impact' && (!impactData || !scalesData)) {
      void loadImpactAndScales();
    } else if (activeTab === 'history') {
      void loadHistory(historyWindow);
    }
  }, [activeTab, eventsData, impactData, scalesData, historyWindow, loadEvents, loadImpactAndScales, loadHistory]);

  const handleRefresh = () => {
    void loadOverview();
    if (activeTab === 'events') void loadEvents();
    if (activeTab === 'impact') void loadImpactAndScales();
    if (activeTab === 'history') void loadHistory(historyWindow);
  };

  const handleSelectEventFromOverview = (ev: SpaceWeatherEvent) => {
    setSelectedEvent(ev);
    setActiveTab('events');
    if (!eventsData) void loadEvents();
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        freshness={overview?.data_freshness || 'unavailable'}
        lastUpdated={overview?.retrieved_at || null}
        onRefresh={handleRefresh}
        refreshing={loadingOverview || loadingEvents || loadingImpact || loadingHistory}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:px-8">
        {activeTab === 'overview' && (
          <>
            {loadingOverview && !overview && (
              <SpaceLoadingState
                title="Connecting to SpaceGuard AI Telemetry"
                subtitle="Fetching live Kp index, solar wind, X-ray flux, and official NOAA alerts..."
              />
            )}
            {overviewError && !overview && (
              <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
                <p className="font-semibold">Backend Connection Unavailable</p>
                <p className="mt-1 text-xs">{overviewError}</p>
                <button
                  type="button"
                  onClick={() => void loadOverview()}
                  className="mt-4 rounded-lg border border-rose-400/40 bg-rose-500/15 px-3.5 py-1.5 text-xs font-semibold text-rose-100 transition hover:bg-rose-500/25"
                >
                  Retry Connection
                </button>
              </div>
            )}
            {overview && (
              <OverviewSection
                data={overview}
                onNavigate={setActiveTab}
                onSelectEvent={handleSelectEventFromOverview}
              />
            )}
          </>
        )}

        {activeTab === 'events' && (
          <LiveEventsSection
            data={eventsData}
            loading={loadingEvents}
            error={eventsError}
            selectedEvent={selectedEvent}
            onSelectEvent={setSelectedEvent}
          />
        )}

        {activeTab === 'impact' && (
          <ImpactAndSeveritySection
            impactData={impactData}
            scalesData={scalesData}
            loading={loadingImpact}
            error={impactError}
          />
        )}

        {activeTab === 'history' && (
          <HistorySection
            data={historyData}
            windowValue={historyWindow}
            onChangeWindow={setHistoryWindow}
            loading={loadingHistory}
            error={historyError}
          />
        )}

        {activeTab === 'learn' && <LearnSection />}

        {activeTab === 'about' && <AboutSection sources={overview?.sources || []} />}
      </main>

      <footer className="border-t border-slate-800/80 bg-space-950/90 py-4 text-center text-xs text-slate-500">
        SpaceGuard AI • Authentic telemetry from NOAA SWPC &amp; NASA DONKI • Educational &amp; informational use only
      </footer>
    </div>
  );
}

export default App;
