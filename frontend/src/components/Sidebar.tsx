interface SidebarProps {
  serviceName: string | null;
  pollIntervalMs: number;
}

export function Sidebar({ serviceName, pollIntervalMs }: SidebarProps) {
  const intervalSeconds = (pollIntervalMs / 1000).toFixed(0);

  return (
    <aside className="sidebar" aria-label="Primary navigation">
      <div className="sidebar-brand">
        <div className="brand-mark" aria-hidden="true">
          S
        </div>
        <div className="brand-text">
          <span className="brand-name">Sentinel</span>
          <span className="brand-sub">System Monitor</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        <span className="nav-section-label">Telemetry</span>
        <div className="nav-item nav-item-active" aria-current="page">
          <span className="nav-indicator" aria-hidden="true" />
          <span>Overview</span>
        </div>
      </nav>

      <div className="sidebar-footer">
        <div className="meta-row">
          <span className="meta-label">Service</span>
          <span className="meta-value">{serviceName ?? 'Sentinel API'}</span>
        </div>
        <div className="meta-row">
          <span className="meta-label">Cadence</span>
          <span className="meta-value mono">{intervalSeconds}s poll</span>
        </div>
      </div>
    </aside>
  );
}
