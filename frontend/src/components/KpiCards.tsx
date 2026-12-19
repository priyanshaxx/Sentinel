import type { MetricResponse, TelemetryStatus } from '../types/metrics';
import {
  clampPercent,
  formatPercent,
  formatSpeedMbps,
} from '../utils/formatters';

interface KpiCardsProps {
  latest: MetricResponse | null;
  status: TelemetryStatus;
  error: string | null;
}

interface KpiDescriptor {
  key: string;
  label: string;
  formattedValue: string;
  sublabel: string;
  percentValue: number | null;
  unavailable: boolean;
}

function getUtilizationTone(percent: number | null): 'normal' | 'warn' | 'crit' {
  if (percent === null) {
    return 'normal';
  }
  if (percent >= 90) {
    return 'crit';
  }
  if (percent >= 75) {
    return 'warn';
  }
  return 'normal';
}

function buildDescriptors(latest: MetricResponse | null): KpiDescriptor[] {
  const cpu = latest?.cpu_usage ?? null;
  const ram = latest?.ram_usage ?? null;
  const disk = latest?.disk_usage ?? null;
  const upload = latest?.upload_speed ?? null;
  const download = latest?.download_speed ?? null;
  const battery = latest?.battery_percent ?? null;

  return [
    {
      key: 'cpu',
      label: 'CPU Usage',
      formattedValue: formatPercent(cpu),
      sublabel: cpu === null ? 'Metric unavailable' : 'Aggregate processor load',
      percentValue: cpu,
      unavailable: latest !== null && cpu === null,
    },
    {
      key: 'ram',
      label: 'RAM Usage',
      formattedValue: formatPercent(ram),
      sublabel: ram === null ? 'Metric unavailable' : 'Physical memory allocated',
      percentValue: ram,
      unavailable: latest !== null && ram === null,
    },
    {
      key: 'disk',
      label: 'Disk Usage',
      formattedValue: formatPercent(disk),
      sublabel: disk === null ? 'Disk metric unavailable' : 'Primary volume C:\\',
      percentValue: disk,
      unavailable: latest !== null && disk === null,
    },
    {
      key: 'upload',
      label: 'Upload Speed',
      formattedValue: formatSpeedMbps(upload),
      sublabel: upload === null ? 'Metric unavailable' : 'Outbound network rate',
      percentValue: null,
      unavailable: latest !== null && upload === null,
    },
    {
      key: 'download',
      label: 'Download Speed',
      formattedValue: formatSpeedMbps(download),
      sublabel: download === null ? 'Metric unavailable' : 'Inbound network rate',
      percentValue: null,
      unavailable: latest !== null && download === null,
    },
    {
      key: 'battery',
      label: 'Battery',
      formattedValue: formatPercent(battery, 0),
      sublabel: battery === null ? 'No battery sensor' : 'Current charge level',
      percentValue: battery,
      unavailable: latest !== null && battery === null,
    },
  ];
}

export function KpiCards({ latest, status, error }: KpiCardsProps) {
  const isInitialLoading = status === 'loading' && latest === null;
  const descriptors = buildDescriptors(latest);

  return (
    <section className="kpi-section" aria-label="Latest system metrics">
      {error ? (
        <div className="status-banner status-banner-error" role="alert">
          <span className="banner-title">Telemetry request error</span>
          <span className="banner-detail">{error}</span>
        </div>
      ) : null}

      {!error && status === 'awaiting_metrics' ? (
        <div className="status-banner status-banner-info" role="status">
          <span className="banner-title">Awaiting first sample</span>
          <span className="banner-detail">
            Backend is online. The collector writes the initial telemetry snapshot after its first 2-second interval.
          </span>
        </div>
      ) : null}

      <div className="kpi-grid">
        {descriptors.map((item) => {
          const tone =
            item.key === 'battery'
              ? item.percentValue !== null && item.percentValue <= 15
                ? 'crit'
                : 'normal'
              : getUtilizationTone(item.percentValue);

          return (
            <article
              key={item.key}
              className={`kpi-card${isInitialLoading ? ' kpi-card-loading' : ''}`}
            >
              <div className="kpi-card-header">
                <span className="kpi-label">{item.label}</span>
                {item.unavailable ? (
                  <span className="kpi-badge-muted">N/A</span>
                ) : null}
              </div>

              <div className="kpi-value mono">
                {isInitialLoading ? '—' : item.formattedValue}
              </div>

              <div className="kpi-footer">
                <span className="kpi-sublabel">
                  {isInitialLoading ? 'Loading telemetry…' : item.sublabel}
                </span>

                {item.percentValue !== null ? (
                  <div className="kpi-bar-track" aria-hidden="true">
                    <div
                      className={`kpi-bar-fill kpi-bar-fill-${tone}`}
                      style={{ width: `${clampPercent(item.percentValue)}%` }}
                    />
                  </div>
                ) : null}
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
