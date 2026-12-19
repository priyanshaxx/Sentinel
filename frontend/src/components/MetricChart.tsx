import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type { AnalyticsStatus, MetricResponse } from '../types/metrics';
import {
  formatDateTime,
  formatPercent,
  formatTimestamp,
} from '../utils/formatters';

type PercentageMetricKey = 'cpu_usage' | 'ram_usage' | 'disk_usage';

interface MetricChartProps {
  title: string;
  data: MetricResponse[];
  dataKey: PercentageMetricKey;
  strokeColor: string;
  status: AnalyticsStatus;
}

interface CustomTooltipProps {
  active?: boolean;
  label?: string | number;
  payload?: ReadonlyArray<{
    value?: number | null;
    payload?: MetricResponse;
  }>;
  metricTitle: string;
}

function ChartTooltip({
  active,
  label,
  payload,
  metricTitle,
}: CustomTooltipProps) {
  if (!active || !payload || payload.length === 0) {
    return null;
  }

  const firstItem = payload[0];
  const rawValue = firstItem?.value ?? null;
  const isoTimestamp =
    firstItem?.payload?.timestamp ??
    (typeof label === 'string' ? label : undefined);

  return (
    <div className="chart-tooltip">
      <div className="chart-tooltip-time mono">
        {formatDateTime(isoTimestamp)}
      </div>
      <div className="chart-tooltip-row">
        <span className="chart-tooltip-label">{metricTitle}</span>
        <span className="chart-tooltip-value mono">
          {formatPercent(rawValue)}
        </span>
      </div>
    </div>
  );
}

export function MetricChart({
  title,
  data,
  dataKey,
  strokeColor,
  status,
}: MetricChartProps) {
  const nonNullCount = data.reduce(
    (count, point) => (point[dataKey] !== null ? count + 1 : count),
    0,
  );
  const latestPoint = data.length > 0 ? data[data.length - 1] : null;
  const latestValue = latestPoint ? latestPoint[dataKey] : null;

  return (
    <article className="chart-card">
      <div className="chart-card-header">
        <h3 className="chart-card-title">{title}</h3>
        <span className="chart-card-latest mono">
          {formatPercent(latestValue)}
        </span>
      </div>

      <div className="chart-body">
        {status === 'loading' && data.length === 0 ? (
          <div className="chart-empty">Loading historical data…</div>
        ) : data.length === 0 ? (
          <div className="chart-empty">No samples in selected time range</div>
        ) : nonNullCount === 0 ? (
          <div className="chart-empty">Metric unavailable in selected range</div>
        ) : (
          <ResponsiveContainer width="100%" height={200}>
            <LineChart
              data={data}
              margin={{ top: 8, right: 10, left: 0, bottom: 0 }}
            >
              <CartesianGrid
                stroke="#1e293b"
                strokeDasharray="3 3"
                vertical={false}
              />
              <XAxis
                dataKey="timestamp"
                tickFormatter={(value: string) => formatTimestamp(value)}
                minTickGap={32}
                tick={{ fill: '#64748b', fontSize: 11 }}
                axisLine={{ stroke: '#1e293b' }}
                tickLine={false}
              />
              <YAxis
                domain={[0, 100]}
                width={38}
                tickFormatter={(value: number) => `${value}%`}
                tick={{ fill: '#64748b', fontSize: 11 }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                content={<ChartTooltip metricTitle={title} />}
                cursor={{ stroke: '#334155', strokeWidth: 1 }}
              />
              <Line
                type="monotone"
                dataKey={dataKey}
                stroke={strokeColor}
                strokeWidth={1.75}
                dot={false}
                activeDot={{ r: 3.5, strokeWidth: 0, fill: strokeColor }}
                connectNulls={false}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </article>
  );
}
