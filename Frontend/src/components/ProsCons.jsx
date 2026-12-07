export function ProsCons({ data }) {
  const products = data?.products || []
  if (products.length === 0) return null
  return (
    <div className="card">
      <h3 style={{ fontSize: '0.95rem', marginBottom: 10 }}>Pros &amp; Cons Snapshot</h3>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {products.map((p) => (
          <div key={p.id} style={{ padding: 10, borderRadius: 10, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
            <strong style={{ fontSize: '0.85rem' }}>{p.name}</strong>
            <div style={{ fontSize: '0.78rem', color: '#065F46', marginTop: 4 }}>+ {(p.pros || []).join(' • ')}</div>
            <div style={{ fontSize: '0.78rem', color: '#991B1B', marginTop: 2 }}>- {(p.cons || []).join(' • ')}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
