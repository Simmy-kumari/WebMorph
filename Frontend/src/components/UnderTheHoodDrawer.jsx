import { X } from 'lucide-react'

export function UnderTheHoodDrawer({ isOpen, onClose, plan }) {
  if (!isOpen || !plan) return null
  return (
    <div className="drawer-backdrop" onClick={onClose} role="dialog" aria-modal="true" aria-label="Under the hood plan inspector">
      <div className="drawer-panel" onClick={(e) => e.stopPropagation()}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
          <h2 style={{ fontSize: '1.15rem' }}>Under the hood</h2>
          <button type="button" className="btn" onClick={onClose} aria-label="Close drawer">
            <X size={16} />
          </button>
        </div>

        <h3 style={{ fontSize: '0.85rem', marginBottom: 8 }}>Component Priority &amp; Slots</h3>
        <div className="table-scroll" style={{ marginBottom: 16 }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Component ID</th>
                <th>Priority</th>
                <th>Slot</th>
              </tr>
            </thead>
            <tbody>
              {(plan.components || []).map((c) => (
                <tr key={c.id}>
                  <td><code>{c.id}</code></td>
                  <td>{c.priority}</td>
                  <td>{c.slot}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h3 style={{ fontSize: '0.85rem', marginBottom: 8 }}>Validator &amp; Signal Adaptations</h3>
        <ul style={{ margin: '0 0 16px', paddingLeft: 18, fontSize: '0.83rem', color: 'var(--text-secondary)' }}>
          {(plan.adaptations || []).length === 0
            ? <li>No repairs needed; plan matched recipe directly.</li>
            : plan.adaptations.map((a, idx) => <li key={idx}>{a}</li>)}
        </ul>

        <h3 style={{ fontSize: '0.85rem', marginBottom: 8 }}>Validated Plan JSON</h3>
        <pre
          style={{
            background: '#18181B',
            color: '#F4F4F5',
            padding: 14,
            borderRadius: 12,
            fontSize: '0.75rem',
            overflowX: 'auto',
          }}
        >
          {JSON.stringify(plan, null, 2)}
        </pre>
      </div>
    </div>
  )
}
