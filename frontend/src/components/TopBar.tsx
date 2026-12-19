import type { HealthResponse, HealthStatus } from '../types/metrics';
import { formatTimestamp } from '../utils/formatters';
import { HealthBadge } from './HealthBadge';

interface TopBarProps {
  health: HealthResponse | null;
  healthStatus: HealthStatus;
  latestTimestamp: string | null;
  lastPolledAt: string | null;
  pollIntervalMs: number;
  isRefreshing: boolean;
  onRefresh: () => void;
}

export function TopBar({
  health,
  healthStatus,
  latestTimestamp,
  lastPolledAt,
  pollIntervalMs,
  isRefreshing,
  onRefresh,
}: TopBarProps) {
  const sampleTime = formatTimestamp(latestTimestamp);
  const pollTime = formatTimestamp(lastPolledAt);
  const intervalLabel = `${(pollIntervalMs / 1000).toFixed(0)}s`;

  return (
    <header className="topbar">
      <div className="topbar-title-group">
        <h1 className="topbar-title">Host Overview</h1>
        <p className="topbar-subtitle">
          Live resource utilization and interface throughput
        </p>
      </div>

      <div className="topbar-controls">
        <HealthBadge status={healthStatus} health={health} />

        <div className="topbar-timestamps" title={`Last poll: ${pollTime}`}>
          <span className="timestamp-label">Sample</span>
          <span className="timestamp-value mono">{sampleTime}</span>
          <span className="timestamp-sep" aria-hidden="true">
            /
          </span>
          <span className="timestamp-cadence mono">{intervalLabel}</span>
        </div>

        <button
          type="button"
          className="refresh-button"
          onClick={onRefresh}
          disabled={isRefreshing}
        >
          {isRefreshing ? 'Syncing…' : 'Refresh'}
        </button>
      </div>
    </header>
  );
}
