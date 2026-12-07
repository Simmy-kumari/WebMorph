import { NORMAL_DASHBOARD_WIDGETS } from '../data/defaultDashboard'

export function DefaultDashboardWidgets() {
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
        <div>
          <h2 style={{ fontSize: '1.1rem' }}>Standard 20-Widget Static Dashboard</h2>
          <p style={{ margin: '4px 0 0', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            All metrics shown at once without intent prioritization.
          </p>
        </div>
        <span className="badge badge-sample">Sample data</span>
      </div>

      <div className="static-dashboard-grid">
        {NORMAL_DASHBOARD_WIDGETS.map((w) => (
          <div
            key={w.id}
            style={{
              padding: 12,
              borderRadius: 12,
              border: '1px solid var(--border-color)',
              background: '#FAF8F5',
            }}
          >
            <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              {w.category}
            </div>
            <div style={{ fontSize: '0.85rem', fontWeight: 600, marginTop: 4 }}>{w.title}</div>
            <div style={{ fontSize: '1.15rem', fontWeight: 700, marginTop: 6 }}>{w.value}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
