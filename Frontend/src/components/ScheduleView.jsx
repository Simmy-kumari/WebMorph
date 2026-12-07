import { Calendar } from 'lucide-react'

export function ScheduleView({ data }) {
  const items = data?.items || []
  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <Calendar size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.95rem' }}>Today&apos;s Schedule</h3>
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {items.map((t) => (
          <div key={t.id} style={{ padding: 10, borderRadius: 10, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--intent-accent)' }}>{t.time}</div>
            <div style={{ fontSize: '0.84rem', marginTop: 2 }}>{t.title}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
