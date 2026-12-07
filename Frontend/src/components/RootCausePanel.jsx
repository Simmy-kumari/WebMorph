import { Cpu } from 'lucide-react'

export function RootCausePanel({ data }) {
  if (!data) return null
  const byCode = Object.entries(data.by_code || {})
  const byGateway = Object.entries(data.by_gateway || {})

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Cpu size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.95rem' }}>Computed Root Cause</h3>
        </div>
        <span className="badge badge-sample">{data.label || 'Sample data'}</span>
      </div>

      <p style={{ margin: '6px 0 12px', fontSize: '0.92rem', fontWeight: 600 }}>
        {data.summary}
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12 }}>
        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>By Failure Code</div>
          {byCode.map(([code, cnt]) => (
            <div key={code} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginTop: 4 }}>
              <span>{code}</span>
              <strong>{cnt}</strong>
            </div>
          ))}
        </div>

        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', fontWeight: 600 }}>By Gateway</div>
          {byGateway.map(([gw, cnt]) => (
            <div key={gw} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginTop: 4 }}>
              <span>{gw}</span>
              <strong>{cnt}</strong>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
