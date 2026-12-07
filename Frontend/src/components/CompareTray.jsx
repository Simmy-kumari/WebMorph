import { Trash2 } from 'lucide-react'

export function CompareTray({ data, selectedIds = [], products = [], onToggleCompare, onClearCompare }) {
  const maxItems = data?.max_items || 3
  const selected = products.filter((p) => selectedIds.includes(p.id))

  return (
    <div
      className="card"
      style={{
        position: 'sticky',
        bottom: 10,
        zIndex: 15,
        borderColor: 'var(--intent-accent)',
        display: 'flex',
        flexWrap: 'wrap',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 10,
      }}
    >
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
        <strong style={{ fontSize: '0.86rem' }}>
          Compare Tray ({selected.length}/{maxItems}):
        </strong>
        {selected.length === 0 ? (
          <span style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
            Tick Compare on up to {maxItems} products.
          </span>
        ) : (
          selected.map((p) => (
            <button
              key={p.id}
              type="button"
              className="chip-btn"
              onClick={() => onToggleCompare && onToggleCompare(p.id)}
              title="Click to remove"
            >
              {p.name} ×
            </button>
          ))
        )}
      </div>

      {selected.length > 0 && (
        <button type="button" className="btn" onClick={onClearCompare}>
          <Trash2 size={14} />
          Clear
        </button>
      )}
    </div>
  )
}
