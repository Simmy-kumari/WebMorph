import { PlayCircle } from 'lucide-react'
import { EmptyResultsState } from './EmptyResultsState'

export function LearningVideoCard({ videos = [] }) {
  if (!videos || videos.length === 0) {
    return (
      <EmptyResultsState
        title="No relevant videos found right now."
        suggestion="Try a broader topic or check the reading materials below."
      />
    )
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <PlayCircle size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Recommended Learning Videos</h3>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 12 }}>
        {videos.map((v) => (
          <a
            key={v.url}
            href={v.url}
            target="_blank"
            rel="noreferrer"
            style={{
              display: 'flex',
              flexDirection: 'column',
              borderRadius: 12,
              border: '1px solid var(--border-color)',
              overflow: 'hidden',
              textDecoration: 'none',
              color: 'inherit',
            }}
          >
            {v.thumbnail_url && (
              <img
                src={v.thumbnail_url}
                alt={v.title}
                style={{ width: '100%', height: 120, objectFit: 'cover', display: 'block', background: '#0F172A' }}
              />
            )}
            <div style={{ padding: 10 }}>
              <span className="badge" style={{ marginBottom: 4 }}>Video • {v.channel}</span>
              <div style={{ fontWeight: 700, fontSize: '0.86rem', lineHeight: 1.35 }}>{v.title}</div>
            </div>
          </a>
        ))}
      </div>
    </div>
  )
}
