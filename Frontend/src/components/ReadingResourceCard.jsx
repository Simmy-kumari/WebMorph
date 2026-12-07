import { BookMarked, ExternalLink } from 'lucide-react'
import { EmptyResultsState } from './EmptyResultsState'

export function ReadingResourceCard({ materials = [] }) {
  if (!materials || materials.length === 0) {
    return (
      <EmptyResultsState
        title="No reading materials found for this topic right now."
        suggestion="Try a different topic or search phrase."
      />
    )
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <BookMarked size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Reading Materials &amp; Documentation</h3>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {materials.map((m) => (
          <div
            key={m.url}
            style={{
              padding: 12,
              borderRadius: 10,
              border: '1px solid var(--border-color)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 12,
              flexWrap: 'wrap',
            }}
          >
            <div style={{ flex: 1, minWidth: 200 }}>
              <div style={{ display: 'flex', gap: 6, alignItems: 'center', marginBottom: 4 }}>
                <span className="badge">Reading • {m.source}</span>
                {m.read_time && (
                  <span style={{ fontSize: '0.74rem', color: 'var(--text-secondary)' }}>{m.read_time}</span>
                )}
              </div>
              <div style={{ fontWeight: 700, fontSize: '0.88rem' }}>{m.title}</div>
              <p style={{ margin: '4px 0 0', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                {m.description}
              </p>
            </div>
            <a
              href={m.url}
              target="_blank"
              rel="noreferrer"
              className="btn btn-secondary"
              style={{ fontSize: '0.78rem', textDecoration: 'none' }}
            >
              Read <ExternalLink size={13} />
            </a>
          </div>
        ))}
      </div>
    </div>
  )
}
