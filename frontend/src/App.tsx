import { useCallback, useMemo, useState } from 'react';
import './App.css';
import { HistoryTable } from './components/HistoryTable';
import { KpiCards } from './components/KpiCards';
import { MetricChart } from './components/MetricChart';
import { Sidebar } from './components/Sidebar';
import { SummaryStats } from './components/SummaryStats';
import { TimeRangeSelector } from './components/TimeRangeSelector';
import { TopBar } from './components/TopBar';
import { useAnalytics } from './hooks/useAnalytics';
import {
  TELEMETRY_POLL_INTERVAL_MS,
  useTelemetry,
} from './hooks/useTelemetry';
import type { TimeRangeMinutes } from './types/metrics';
import { filterHistoryChronological } from './utils/formatters';

function App() {
  const {
    health,
    healthStatus,
    latest,
    telemetryStatus,
    error: telemetryError,
    lastPolledAt,
    isRefreshing,
    refresh: refreshTelemetry,
  } = useTelemetry(TELEMETRY_POLL_INTERVAL_MS);

  const {
    history,
    summary,
    status: analyticsStatus,
    error: analyticsError,
    fetchedAtMs,
    refresh: refreshAnalytics,
  } = useAnalytics();

  const [timeRange, setTimeRange] = useState<TimeRangeMinutes>(15);
  const [rangeAnchorMs, setRangeAnchorMs] = useState<number>(0);

  const handleTimeRangeChange = useCallback((nextRange: TimeRangeMinutes) => {
    setTimeRange(nextRange);
    setRangeAnchorMs(Date.now());
  }, []);

  const handleRefresh = useCallback(() => {
    refreshTelemetry();
    refreshAnalytics();
  }, [refreshTelemetry, refreshAnalytics]);

  const chartData = useMemo(() => {
    if (fetchedAtMs === null) {
      return [];
    }
    const cutoffAnchor = Math.max(fetchedAtMs, rangeAnchorMs);
    return filterHistoryChronological(history, timeRange, cutoffAnchor);
  }, [fetchedAtMs, history, rangeAnchorMs, timeRange]);

  return (
    <div className="dashboard-shell">
      <Sidebar
        serviceName={health?.service ?? null}
        pollIntervalMs={TELEMETRY_POLL_INTERVAL_MS}
      />

      <div className="dashboard-main">
        <TopBar
          health={health}
          healthStatus={healthStatus}
          latestTimestamp={latest?.timestamp ?? null}
          lastPolledAt={lastPolledAt}
          pollIntervalMs={TELEMETRY_POLL_INTERVAL_MS}
          isRefreshing={isRefreshing}
          onRefresh={handleRefresh}
        />

        <main className="dashboard-content">
          <KpiCards
            latest={latest}
            status={telemetryStatus}
            error={telemetryError}
          />

          <SummaryStats summary={summary} status={analyticsStatus} />

          <section
            className="analytics-section"
            aria-label="Historical resource charts"
          >
            <div className="section-header">
              <div>
                <h2 className="section-title">Historical Trends</h2>
                <p className="section-subtitle">
                  {chartData.length} samples in the last {timeRange} minutes
                </p>
              </div>
              <TimeRangeSelector
                value={timeRange}
                onChange={handleTimeRangeChange}
              />
            </div>

            {analyticsError ? (
              <div className="status-banner status-banner-error" role="alert">
                <span className="banner-title">Historical data error</span>
                <span className="banner-detail">{analyticsError}</span>
              </div>
            ) : null}

            <div className="charts-grid">
              <MetricChart
                title="CPU Usage (%)"
                data={chartData}
                dataKey="cpu_usage"
                strokeColor="#3b82f6"
                status={analyticsStatus}
              />
              <MetricChart
                title="RAM Usage (%)"
                data={chartData}
                dataKey="ram_usage"
                strokeColor="#10b981"
                status={analyticsStatus}
              />
              <MetricChart
                title="Disk Usage (%)"
                data={chartData}
                dataKey="disk_usage"
                strokeColor="#06b6d4"
                status={analyticsStatus}
              />
            </div>
          </section>

          <HistoryTable records={history} status={analyticsStatus} />
        </main>
      </div>
    </div>
  );
}

export default App;
