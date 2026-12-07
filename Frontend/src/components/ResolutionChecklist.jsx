import { useState } from 'react'
import { CheckCircle2, Circle, ShieldCheck } from 'lucide-react'

export function ResolutionChecklist({ data }) {
  const initialItems = data?.items || []
  const [checkedIds, setCheckedIds] = useState([])
  const [resolved, setResolved] = useState(false)

  const toggle = (id) => {
    setCheckedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]))
  }

  const pct = initialItems.length ? Math.round((checkedIds.length / initialItems.length) * 100) : 0

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
        <h3 style={{ fontSize: '0.95rem' }}>{data?.title || 'Resolution Checklist'}</h3>
        <span className="badge">{pct}% Done</span>
      </div>

      <div style={{ height: 8, background: '#E4E0D8', borderRadius: 999, overflow: 'hidden', marginBottom: 14 }}>
        <div style={{ width: `${pct}%`, height: '100%', background: 'var(--intent-accent)', transition: 'width 0.25s ease' }} />
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {initialItems.map((item) => {
          const isDone = checkedIds.includes(item.id)
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => toggle(item.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                minHeight: 44,
                padding: '10px 12px',
                borderRadius: 12,
                border: '1px solid var(--border-color)',
                background: isDone ? '#EEF2FF' : '#FAF8F5',
                textAlign: 'left',
                cursor: 'pointer',
                width: '100%',
              }}
            >
              {isDone ? <CheckCircle2 size={18} color="var(--intent-accent)" /> : <Circle size={18} color="#71717A" />}
              <span style={{ fontSize: '0.86rem', textDecoration: isDone ? 'line-through' : 'none' }}>{item.label}</span>
            </button>
          )
        })}
      </div>

      <div style={{ marginTop: 14, display: 'flex', justifyContent: 'flex-end' }}>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => {
            setCheckedIds(initialItems.map((i) => i.id))
            setResolved(true)
          }}
        >
          <ShieldCheck size={16} />
          {resolved ? 'Incident Marked Resolved' : 'Mark resolved'}
        </button>
      </div>
    </div>
  )
}
