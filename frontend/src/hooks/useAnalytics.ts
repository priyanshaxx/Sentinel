import { useCallback, useEffect, useRef, useState } from 'react';
import {
  ApiError,
  fetchMetricsHistory,
  fetchMetricsSummary,
} from '../api/client';
import type {
  AnalyticsStatus,
  MetricResponse,
  SummaryResponse,
} from '../types/metrics';

export const ANALYTICS_POLL_INTERVAL_MS = 10000;
export const HISTORY_FETCH_LIMIT = 1000;

export interface AnalyticsState {
  history: MetricResponse[];
  summary: SummaryResponse | null;
  status: AnalyticsStatus;
  error: string | null;
  fetchedAtMs: number | null;
  refresh: () => void;
}

function describeAnalyticsError(err: unknown): string {
  if (err instanceof ApiError) {
    return err.detail ?? err.message;
  }
  if (err instanceof Error) {
    return err.message;
  }
  return 'Unable to fetch historical telemetry.';
}

function isAbortError(err: unknown): boolean {
  return err instanceof DOMException && err.name === 'AbortError';
}

export function useAnalytics(
  pollIntervalMs: number = ANALYTICS_POLL_INTERVAL_MS,
): AnalyticsState {
  const [history, setHistory] = useState<MetricResponse[]>([]);
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [status, setStatus] = useState<AnalyticsStatus>('loading');
  const [error, setError] = useState<string | null>(null);
  const [fetchedAtMs, setFetchedAtMs] = useState<number | null>(null);
  const [refreshTick, setRefreshTick] = useState<number>(0);

  const hasLoadedRef = useRef<boolean>(false);

  const refresh = useCallback(() => {
    setRefreshTick((tick) => tick + 1);
  }, []);

  useEffect(() => {
    let disposed = false;
    let timerId: number | null = null;
    let activeController: AbortController | null = null;

    const runPoll = async () => {
      activeController?.abort();
      const controller = new AbortController();
      activeController = controller;

      const [historyResult, summaryResult] = await Promise.allSettled([
        fetchMetricsHistory(HISTORY_FETCH_LIMIT, controller.signal),
        fetchMetricsSummary(controller.signal),
      ]);

      if (disposed || controller.signal.aborted) {
        return;
      }

      let nextError: string | null = null;
      let anySuccess = false;

      if (historyResult.status === 'fulfilled') {
        setHistory(historyResult.value.data);
        setFetchedAtMs(Date.now());
        anySuccess = true;
      } else if (!isAbortError(historyResult.reason)) {
        nextError = describeAnalyticsError(historyResult.reason);
      }

      if (summaryResult.status === 'fulfilled') {
        setSummary(summaryResult.value);
        anySuccess = true;
      } else if (!isAbortError(summaryResult.reason)) {
        nextError = nextError ?? describeAnalyticsError(summaryResult.reason);
      }

      if (anySuccess) {
        hasLoadedRef.current = true;
        setStatus('ready');
      } else if (!hasLoadedRef.current && nextError !== null) {
        setStatus('error');
      }

      setError(nextError);

      if (!disposed) {
        timerId = window.setTimeout(() => {
          void runPoll();
        }, pollIntervalMs);
      }
    };

    void runPoll();

    return () => {
      disposed = true;
      if (timerId !== null) {
        window.clearTimeout(timerId);
      }
      activeController?.abort();
    };
  }, [pollIntervalMs, refreshTick]);

  return {
    history,
    summary,
    status,
    error,
    fetchedAtMs,
    refresh,
  };
}
