import { useState } from 'react'

export function NotesPanel({ data }) {
  const [text, setText] = useState(data?.initial_notes || '')
  return (
    <div className="card">
      <label htmlFor="study-notes-box" style={{ fontSize: '0.95rem', fontWeight: 700, display: 'block', marginBottom: 8 }}>
        Study Notes
      </label>
      <textarea
        id="study-notes-box"
        rows={4}
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Write your notes here..."
        style={{
          width: '100%',
          borderRadius: 12,
          border: '1px solid var(--border-color)',
          padding: 10,
          fontSize: '0.85rem',
        }}
      />
    </div>
  )
}
