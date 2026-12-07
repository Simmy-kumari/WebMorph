import { DollarSign, Package, ShoppingCart, TrendingUp } from 'lucide-react'

function formatInr(val) {
  return `₹${Number(val || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 })}`
}

export function KpiCards({ salesAnalytics }) {
  if (!salesAnalytics?.kpis) return null
  const { kpis, dataset_name: datasetName, is_sample: isSample } = salesAnalytics

  const cards = [
    {
      label: 'Total Revenue',
      value: formatInr(kpis.total_revenue),
      sub: kpis.growth_pct !== null && kpis.growth_pct !== undefined
        ? `${kpis.growth_pct >= 0 ? '+' : ''}${kpis.growth_pct}% vs prev month`
        : `${kpis.row_count} records`,
      icon: DollarSign,
    },
    {
      label: 'Total Profit',
      value: formatInr(kpis.total_profit),
      sub: `${kpis.profit_margin_pct}% margin`,
      icon: TrendingUp,
    },
    {
      label: 'Units Sold',
      value: Number(kpis.total_units || 0).toLocaleString('en-IN'),
      sub: `Top: ${kpis.top_product}`,
      icon: Package,
    },
    {
      label: 'Avg Order Value',
      value: formatInr(kpis.average_order_value),
      sub: `Top region: ${kpis.top_region}`,
      icon: ShoppingCart,
    },
  ]

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
        <div>
          <h3 style={{ fontSize: '0.98rem', margin: 0 }}>Sales KPIs</h3>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>{datasetName}</span>
        </div>
        <span className={`badge ${isSample ? 'badge-sample' : ''}`}>
          {isSample ? 'Sample Demo Dataset' : 'Uploaded Dataset'}
        </span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: 12 }}>
        {cards.map((item) => {
          const Icon = item.icon
          return (
            <div
              key={item.label}
              style={{
                padding: 14,
                borderRadius: 12,
                border: '1px solid var(--border-color)',
                background: 'rgba(6, 182, 212, 0.06)',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                <span style={{ fontSize: '0.76rem', color: 'var(--text-secondary)', fontWeight: 600 }}>{item.label}</span>
                <Icon size={16} color="var(--intent-accent)" />
              </div>
              <div style={{ fontSize: '1.22rem', fontWeight: 700, color: 'var(--text-primary)' }}>{item.value}</div>
              <div style={{ fontSize: '0.74rem', color: 'var(--text-secondary)', marginTop: 4 }}>{item.sub}</div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
