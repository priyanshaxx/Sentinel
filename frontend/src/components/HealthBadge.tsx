import type { HealthResponse, HealthStatus } from '../types/metrics';

interface HealthBadgeProps {
  status: HealthStatus;
  health: HealthResponse | null;
}

const STATUS_LABELS: Record<HealthStatus, string> = {
  checking: 'Checking API',
  healthy: 'API Healthy',
  degraded: 'API Degraded',
  unreachable: 'API Unreachable',
};

export function HealthBadge({ status, health }: HealthBadgeProps) {
  const label = STATUS_LABELS[status];
  const service = health?.service;

  return (
    <div
      className={`health-badge health-badge-${status}`}
      role="status"
      aria-live="polite"
    >
      <span className="health-dot" aria-hidden="true" />
      <span className="health-label">{label}</span>
      {service ? <span className="health-service">· {service}</span> : null}
    </div>
  );
}
