import type { MetricResponse, TimeRangeMinutes } from '../types/metrics';

export function formatPercent(
  value: number | null | undefined,
  decimals = 1,
): string {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return '—';
  }
  return `${value.toFixed(decimals)}%`;
}

export function formatSpeedMbps(value: number | null | undefined): string {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return '—';
  }
  const decimals = value > 0 && value < 0.01 ? 3 : 2;
  return `${value.toFixed(decimals)} MB/s`;
}

export function formatSpeedNumber(value: number | null | undefined): string {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return '—';
  }
  const decimals = value > 0 && value < 0.01 ? 3 : 2;
  return value.toFixed(decimals);
}

export function formatCount(value: number | null | undefined): string {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return '—';
  }
  return new Intl.NumberFormat().format(value);
}

export function formatTimestamp(iso: string | null | undefined): string {
  if (!iso) {
    return '—';
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return '—';
  }
  return date.toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
}

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) {
    return '—';
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return '—';
  }
  return date.toLocaleString([], {
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
}

export function clampPercent(value: number | null | undefined): number {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return 0;
  }
  return Math.min(100, Math.max(0, value));
}

export function filterHistoryChronological(
  newestFirstRecords: MetricResponse[],
  rangeMinutes: TimeRangeMinutes,
  nowMs: number = Date.now(),
): MetricResponse[] {
  const cutoffMs = nowMs - rangeMinutes * 60 * 1000;
  const withinRange: MetricResponse[] = [];

  for (let i = newestFirstRecords.length - 1; i >= 0; i -= 1) {
    const record = newestFirstRecords[i];
    const ts = Date.parse(record.timestamp);
    if (!Number.isNaN(ts) && ts >= cutoffMs) {
      withinRange.push(record);
    }
  }

  return withinRange;
}
