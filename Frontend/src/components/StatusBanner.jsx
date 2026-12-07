import { AlertTriangle, Info } from 'lucide-react'

export function StatusBanner({ data }) {
  if (!data) return null
  const isCritical = data.level === 'critical'
  return (
    <div
      className="card"
      style={{
        borderLeft: `5px solid ${isCritical ? '#DC2626' : 'var(--intent-accent)'}`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 12,
        flexWrap: 'wrap',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        {isCritical ? <AlertTriangle size={20} color="#DC2626" /> : <Info size={20} color="var(--intent-accent)" />}
        <div>
          <div style={{ fontWeight: 700, fontSize: '0.95rem' }}>{data.title}</div>
          <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', marginTop: 2 }}>{data.detail}</div>
        </div>
      </div>
      <span className={`badge ${isCritical ? 'badge-critical' : ''}`}>
        {isCritical ? 'Active Incident' : 'Status'}
      </span>
    </div>
  )
}
