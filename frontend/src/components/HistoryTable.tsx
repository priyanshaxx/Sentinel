import type { AnalyticsStatus, MetricResponse } from '../types/metrics';
import {
  formatDateTime,
  formatPercent,
  formatSpeedNumber,
} from '../utils/formatters';

interface HistoryTableProps {
  records: MetricResponse[];
  status: AnalyticsStatus;
  maxRows?: number;
}

export function HistoryTable({
  records,
  status,
  maxRows = 15,
}: HistoryTableProps) {
  const visibleRecords = records.slice(0, maxRows);
  const isLoading = status === 'loading' && visibleRecords.length === 0;

  return (
    <section className="history-section" aria-label="Recent telemetry history">
      <div className="section-header">
        <div>
          <h2 className="section-title">Recent Telemetry</h2>
          <p className="section-subtitle">
            Latest {visibleRecords.length} recorded snapshots (newest first)
          </p>
        </div>
      </div>

      <div className="table-card">
        {isLoading ? (
          <div className="table-state">Loading telemetry history…</div>
        ) : visibleRecords.length === 0 ? (
          <div className="table-state">
            No historical telemetry records available yet.
          </div>
        ) : (
          <div className="table-scroll">
            <table className="history-table">
              <thead>
                <tr>
                  <th scope="col">Timestamp</th>
                  <th scope="col" className="num-col">
                    CPU (%)
                  </th>
                  <th scope="col" className="num-col">
                    RAM (%)
                  </th>
                  <th scope="col" className="num-col">
                    Disk (%)
                  </th>
                  <th scope="col" className="num-col">
                    Upload (MB/s)
                  </th>
                  <th scope="col" className="num-col">
                    Download (MB/s)
                  </th>
                </tr>
              </thead>
              <tbody>
                {visibleRecords.map((row) => (
                  <tr key={row.id}>
                    <td className="mono" title={row.timestamp}>
                      {formatDateTime(row.timestamp)}
                    </td>
                    <td className="mono num-col">
                      {formatPercent(row.cpu_usage)}
                    </td>
                    <td className="mono num-col">
                      {formatPercent(row.ram_usage)}
                    </td>
                    <td className="mono num-col">
                      {formatPercent(row.disk_usage)}
                    </td>
                    <td className="mono num-col">
                      {formatSpeedNumber(row.upload_speed)}
                    </td>
                    <td className="mono num-col">
                      {formatSpeedNumber(row.download_speed)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}
