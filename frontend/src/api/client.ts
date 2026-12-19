import type {
  HealthResponse,
  HistoryResponse,
  MetricResponse,
  SummaryResponse,
} from '../types/metrics';

export class ApiError extends Error {
  readonly status: number;
  readonly detail: string | null;

  constructor(status: number, message: string, detail: string | null = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.detail = detail;
  }
}

async function extractErrorDetail(response: Response): Promise<string | null> {
  try {
    const body: unknown = await response.json();
    if (
      typeof body === 'object' &&
      body !== null &&
      'detail' in body &&
      typeof body.detail === 'string'
    ) {
      return body.detail;
    }
  } catch {
    // Non-JSON error bodies are expected for proxy/server failures.
  }
  return null;
}

async function requestJson<T>(url: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(url, {
    signal,
    headers: { Accept: 'application/json' },
  });

  if (!response.ok) {
    const detail = await extractErrorDetail(response);
    throw new ApiError(
      response.status,
      detail ?? `Request failed with HTTP ${response.status}`,
      detail,
    );
  }

  return (await response.json()) as T;
}

export async function fetchHealth(signal?: AbortSignal): Promise<HealthResponse> {
  return requestJson<HealthResponse>('/health', signal);
}

export async function fetchLatestMetrics(
  signal?: AbortSignal,
): Promise<MetricResponse | null> {
  const response = await fetch('/metrics/latest', {
    signal,
    headers: { Accept: 'application/json' },
  });

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    const detail = await extractErrorDetail(response);
    throw new ApiError(
      response.status,
      detail ?? `Failed to load latest metrics (HTTP ${response.status})`,
      detail,
    );
  }

  return (await response.json()) as MetricResponse;
}

export async function fetchMetricsHistory(
  limit = 1000,
  signal?: AbortSignal,
): Promise<HistoryResponse> {
  const clampedLimit = Math.max(1, Math.min(1000, Math.trunc(limit)));
  return requestJson<HistoryResponse>(
    `/metrics/history?limit=${clampedLimit}`,
    signal,
  );
}

export async function fetchMetricsSummary(
  signal?: AbortSignal,
): Promise<SummaryResponse> {
  return requestJson<SummaryResponse>('/metrics/summary', signal);
}
