import { Activity } from 'lucide-react'

export function RelatedEventsList({ data }) {
  const items = data?.items || []
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Activity size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.95rem' }}>Related Events (Spike Window)</h3>
        </div>
        <span className="badge badge-sample">{data?.label || 'Sample data'}</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {items.map((evt) => (
          <div
            key={evt.id}
            style={{
              padding: 12,
              borderRadius: 12,
              border: '1px solid var(--border-color)',
              background: '#FAF8F5',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
              <span><strong>{evt.type}</strong> • {evt.service}</span>
              <span>{evt.timestamp}</span>
            </div>
            <div style={{ fontSize: '0.86rem', marginTop: 4 }}>{evt.message}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
