import { Clock } from 'lucide-react'

export function TimelineWidget({ data }) {
  const items = data?.items || []
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Clock size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.95rem' }}>{data?.label || 'Timeline'}</h3>
        </div>
        <span className="badge badge-sample">Sample data</span>
      </div>

      <div style={{ borderLeft: '2px solid var(--border-color)', paddingLeft: 14, display: 'flex', flexDirection: 'column', gap: 12 }}>
        {items.map((evt) => (
          <div key={evt.id}>
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--intent-accent)' }}>{evt.timestamp}</div>
            <div style={{ fontSize: '0.85rem', marginTop: 2 }}>{evt.message}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
