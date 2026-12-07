import { ProductImage } from './ProductImage'

export function ComparisonTable({ products = [], selectedIds = [] }) {
  const selected = products.filter((p) => selectedIds.includes(p.id))

  if (selected.length < 2) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: 24 }}>
        <h3 style={{ fontSize: '0.96rem' }}>Side-by-Side Comparison (2–4 Products)</h3>
        <p style={{ margin: '8px 0 0', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          Select at least 2 products above to compare specifications, ratings, and pros/cons.
        </p>
      </div>
    )
  }

  const minPrice = Math.min(...selected.map((p) => p.price))
  const maxRam = Math.max(...selected.map((p) => p.ram))
  const maxRating = Math.max(...selected.map((p) => p.rating))

  const rows = [
    { label: 'Price', render: (p) => `₹${p.price.toLocaleString('en-IN')}`, isBest: (p) => p.price === minPrice },
    { label: 'Rating', render: (p) => `${p.rating}/5 (${p.review_count})`, isBest: (p) => p.rating === maxRating },
    { label: 'Processor', render: (p) => p.processor },
    { label: 'RAM', render: (p) => `${p.ram} GB`, isBest: (p) => p.ram === maxRam },
    { label: 'Storage', render: (p) => p.storage },
    { label: 'Graphics / Camera', render: (p) => p.gpu },
    { label: 'Display', render: (p) => p.display },
    { label: 'Battery', render: (p) => p.battery },
    { label: 'Warranty', render: (p) => p.warranty },
    { label: 'Pros', render: (p) => (p.pros || []).join('; ') },
    { label: 'Cons', render: (p) => (p.cons || []).join('; ') },
  ]

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <h3 style={{ fontSize: '0.95rem' }}>Side-by-Side Comparison ({selected.length})</h3>
        <span className="badge badge-sample">Sample data</span>
      </div>
      <div className="table-scroll">
        <table className="data-table">
          <thead>
            <tr>
              <th>Spec</th>
              {selected.map((p) => (
                <th key={p.id} style={{ minWidth: 165 }}>
                  <div style={{ marginBottom: 8 }}>
                    <ProductImage product={p} />
                  </div>
                  <div style={{ color: 'var(--text-primary)' }}>{p.name}</div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.label}>
                <td><strong>{row.label}</strong></td>
                {selected.map((p) => {
                  const best = row.isBest ? row.isBest(p) : false
                  return (
                    <td
                      key={p.id}
                      style={{
                        background: best ? '#ECFDF5' : 'transparent',
                        fontWeight: best ? 700 : 400,
                        color: best ? '#065F46' : 'inherit',
                      }}
                    >
                      {row.render(p)}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
