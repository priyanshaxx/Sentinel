import type { AnalyticsStatus, SummaryResponse } from '../types/metrics';
import { formatCount, formatPercent } from '../utils/formatters';

interface SummaryStatsProps {
  summary: SummaryResponse | null;
  status: AnalyticsStatus;
}

export function SummaryStats({ summary, status }: SummaryStatsProps) {
  const isLoading = status === 'loading' && summary === null;

  const items = [
    {
      label: 'Total Samples',
      value: isLoading ? '—' : formatCount(summary?.total_records),
    },
    {
      label: 'Avg CPU',
      value: isLoading ? '—' : formatPercent(summary?.avg_cpu),
    },
    {
      label: 'Max CPU',
      value: isLoading ? '—' : formatPercent(summary?.max_cpu),
    },
    {
      label: 'Avg RAM',
      value: isLoading ? '—' : formatPercent(summary?.avg_ram),
    },
    {
      label: 'Max RAM',
      value: isLoading ? '—' : formatPercent(summary?.max_ram),
    },
  ];

  return (
    <section className="summary-strip" aria-label="Telemetry summary statistics">
      {items.map((item) => (
        <div key={item.label} className="summary-cell">
          <span className="summary-label">{item.label}</span>
          <span className="summary-value mono">{item.value}</span>
        </div>
      ))}
    </section>
  );
}
