import { History, RotateCcw, Trash2 } from 'lucide-react'

export function HistoryPanel({ items = [], onRestore, onDelete }) {
  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <History size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.95rem' }}>Adaptation History ({items.length})</h3>
      </div>

      {items.length === 0 ? (
        <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          No adaptations recorded yet for this guest session.
        </p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {items.map((item) => (
            <div
              key={item.id}
              style={{
                display: 'flex',
                flexWrap: 'wrap',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 8,
                padding: '10px 12px',
                borderRadius: 12,
                border: '1px solid var(--border-color)',
                background: '#FAF8F5',
              }}
            >
              <div>
                <div style={{ fontWeight: 600, fontSize: '0.86rem' }}>{item.prompt}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: 2 }}>
                  <code>{item.intent}</code> • Variant {item.variant} • {item.source} • {item.duration_ms} ms
                </div>
              </div>
              <div style={{ display: 'flex', gap: 6 }}>
                <button
                  type="button"
                  className="btn"
                  onClick={() => onRestore && onRestore(item)}
                  aria-label={`Restore ${item.prompt}`}
                >
                  <RotateCcw size={14} />
                  Restore
                </button>
                <button
                  type="button"
                  className="btn"
                  onClick={() => onDelete && onDelete(item.id)}
                  aria-label={`Delete ${item.prompt}`}
                >
                  <Trash2 size={14} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
