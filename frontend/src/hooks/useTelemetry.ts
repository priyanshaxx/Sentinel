import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiError, fetchHealth, fetchLatestMetrics } from '../api/client';
import type {
  HealthResponse,
  HealthStatus,
  MetricResponse,
  TelemetryStatus,
} from '../types/metrics';

export const TELEMETRY_POLL_INTERVAL_MS = 2000;

export interface TelemetryState {
  health: HealthResponse | null;
  healthStatus: HealthStatus;
  latest: MetricResponse | null;
  telemetryStatus: TelemetryStatus;
  error: string | null;
  lastPolledAt: string | null;
  isRefreshing: boolean;
  refresh: () => void;
}

function describeError(err: unknown): string {
  if (err instanceof ApiError) {
    return err.detail ?? err.message;
  }
  if (err instanceof Error) {
    return err.message;
  }
  return 'Unable to reach telemetry service.';
}

function isAbortError(err: unknown): boolean {
  return err instanceof DOMException && err.name === 'AbortError';
}

export function useTelemetry(
  pollIntervalMs: number = TELEMETRY_POLL_INTERVAL_MS,
): TelemetryState {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthStatus, setHealthStatus] = useState<HealthStatus>('checking');
  const [latest, setLatest] = useState<MetricResponse | null>(null);
  const [telemetryStatus, setTelemetryStatus] =
    useState<TelemetryStatus>('loading');
  const [error, setError] = useState<string | null>(null);
  const [lastPolledAt, setLastPolledAt] = useState<string | null>(null);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [refreshTick, setRefreshTick] = useState<number>(0);

  const latestRef = useRef<MetricResponse | null>(null);

  const refresh = useCallback(() => {
    setIsRefreshing(true);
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

      const [healthResult, metricsResult] = await Promise.allSettled([
        fetchHealth(controller.signal),
        fetchLatestMetrics(controller.signal),
      ]);

      if (disposed || controller.signal.aborted) {
        return;
      }

      let nextError: string | null = null;

      if (healthResult.status === 'fulfilled') {
        const payload = healthResult.value;
        setHealth(payload);
        setHealthStatus(
          payload.status.toLowerCase() === 'healthy' ? 'healthy' : 'degraded',
        );
      } else if (!isAbortError(healthResult.reason)) {
        setHealth(null);
        setHealthStatus(
          healthResult.reason instanceof ApiError ? 'degraded' : 'unreachable',
        );
        nextError = describeError(healthResult.reason);
      }

      if (metricsResult.status === 'fulfilled') {
        const snapshot = metricsResult.value;
        if (snapshot === null) {
          if (latestRef.current === null) {
            setTelemetryStatus('awaiting_metrics');
          }
        } else {
          latestRef.current = snapshot;
          setLatest(snapshot);
          setTelemetryStatus('ready');
        }
        setLastPolledAt(new Date().toISOString());
      } else if (!isAbortError(metricsResult.reason)) {
        nextError = nextError ?? describeError(metricsResult.reason);
        if (latestRef.current === null) {
          setTelemetryStatus('error');
        }
      }

      setError(nextError);
      setIsRefreshing(false);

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
    health,
    healthStatus,
    latest,
    telemetryStatus,
    error,
    lastPolledAt,
    isRefreshing,
    refresh,
  };
}
