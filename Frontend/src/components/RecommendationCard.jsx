import { Award } from 'lucide-react'

export function RecommendationCard({ recommendations }) {
  if (!recommendations) return null
  const picks = [
    { key: 'best_overall', title: 'Best Overall Match' },
    { key: 'best_budget', title: 'Best Budget Option' },
    { key: 'best_performance', title: 'Best Performance' },
  ]

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Award size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.95rem' }}>Transparent Recommendations</h3>
        </div>
        <span className="badge badge-sample">{recommendations.label || 'Sample data'}</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(185px, 1fr))', gap: 12 }}>
        {picks.map(({ key, title }) => {
          const item = recommendations[key]
          if (!item) return null
          return (
            <div key={key} style={{ padding: 12, borderRadius: 12, border: '1px solid var(--border-color)', background: '#FAF8F5' }}>
              <span className="badge">{title}</span>
              <div style={{ fontWeight: 700, fontSize: '0.92rem', marginTop: 8 }}>{item.name}</div>
              <div style={{ fontWeight: 700, color: 'var(--intent-accent)', fontSize: '0.86rem', marginTop: 2 }}>
                ₹{Number(item.price).toLocaleString('en-IN')}
              </div>
              <p style={{ margin: '6px 0 0', fontSize: '0.78rem', color: 'var(--text-secondary)', lineHeight: 1.4 }}>
                {item.reason}
              </p>
              {item.trade_off && (
                <p style={{ margin: '4px 0 0', fontSize: '0.74rem', color: '#991B1B' }}>
                  Trade-off: {item.trade_off}
                </p>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
