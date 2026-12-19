export interface HealthResponse {
  status: string;
  service: string;
}

export interface MetricResponse {
  id: number;
  timestamp: string;
  cpu_usage: number | null;
  ram_usage: number | null;
  disk_usage: number | null;
  upload_speed: number | null;
  download_speed: number | null;
  battery_percent: number | null;
}

export interface HistoryResponse {
  count: number;
  data: MetricResponse[];
}

export interface SummaryResponse {
  total_records: number;
  avg_cpu: number | null;
  max_cpu: number | null;
  min_cpu: number | null;
  avg_ram: number | null;
  max_ram: number | null;
  min_ram: number | null;
  avg_disk: number | null;
  max_disk: number | null;
  min_disk: number | null;
}

export type HealthStatus = 'checking' | 'healthy' | 'degraded' | 'unreachable';

export type TelemetryStatus = 'loading' | 'awaiting_metrics' | 'ready' | 'error';

export type AnalyticsStatus = 'loading' | 'ready' | 'error';

export type TimeRangeMinutes = 5 | 15 | 30;
