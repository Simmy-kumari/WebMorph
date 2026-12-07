import { useState } from 'react'
import { CheckCircle2, Circle, Plus, Trash2 } from 'lucide-react'

export function TaskList({ data }) {
  const [tasks, setTasks] = useState(data?.tasks || [])
  const [title, setTitle] = useState('')
  const [priority, setPriority] = useState('Medium')

  const handleAdd = (e) => {
    e.preventDefault()
    if (!title.trim()) return
    setTasks((prev) => [
      { id: `t-${Date.now()}`, title: title.trim(), priority, done: false, time: 'Today' },
      ...prev,
    ])
    setTitle('')
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <h3 style={{ fontSize: '0.95rem' }}>Daily Task List</h3>
        <span className="badge badge-sample">{data?.label || 'Sample data'}</span>
      </div>

      <form onSubmit={handleAdd} style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Add a task..."
          aria-label="New task title"
          style={{ flex: 1, minWidth: 160, minHeight: 44, padding: '8px 12px', borderRadius: 10, border: '1px solid var(--border-color)' }}
        />
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value)}
          aria-label="Task priority"
          style={{ minHeight: 44, padding: '8px 10px', borderRadius: 10, border: '1px solid var(--border-color)' }}
        >
          <option value="High">High</option>
          <option value="Medium">Medium</option>
          <option value="Low">Low</option>
        </select>
        <button type="submit" className="btn btn-primary">
          <Plus size={15} />
          Add
        </button>
      </form>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {tasks.map((t) => (
          <div
            key={t.id}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 10,
              padding: '8px 12px',
              borderRadius: 12,
              border: '1px solid var(--border-color)',
              background: '#FAF8F5',
            }}
          >
            <button
              type="button"
              onClick={() => setTasks((prev) => prev.map((x) => (x.id === t.id ? { ...x, done: !x.done } : x)))}
              style={{ display: 'flex', alignItems: 'center', gap: 8, background: 'none', border: 'none', cursor: 'pointer', minHeight: 44, textAlign: 'left', flex: 1 }}
            >
              {t.done ? <CheckCircle2 size={18} color="#059669" /> : <Circle size={18} color="#71717A" />}
              <span style={{ fontSize: '0.86rem', textDecoration: t.done ? 'line-through' : 'none' }}>{t.title}</span>
            </button>
            <span className="badge">{t.priority}</span>
            <button
              type="button"
              className="btn"
              onClick={() => setTasks((prev) => prev.filter((x) => x.id !== t.id))}
              aria-label={`Delete ${t.title}`}
            >
              <Trash2 size={14} />
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
