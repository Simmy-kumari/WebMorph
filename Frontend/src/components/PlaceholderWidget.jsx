export function PlaceholderWidget({ componentId }) {
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <strong style={{ fontSize: '0.9rem' }}>{componentId}</strong>
        <span className="badge">Stage 3 Widget</span>
      </div>
      <p style={{ margin: '6px 0 0', fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
        Registered in <code>registry.js</code> — full interactive workspace arrives in Stage 3.
      </p>
    </div>
  )
}
