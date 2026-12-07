import { BookOpen, Clock } from 'lucide-react'

export function LearningRoadmap({ learningData, onSelectTopic }) {
  const track = learningData?.selected_track
  const tracks = learningData?.available_tracks || []
  if (!track) return null

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <BookOpen size={18} color="var(--intent-accent)" />
          <div>
            <h3 style={{ fontSize: '0.98rem', margin: 0 }}>{track.title}</h3>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
              {track.level} • ~{track.estimated_days} days
            </span>
          </div>
        </div>

        <select
          aria-label="Select learning topic"
          className="input"
          style={{ width: 'auto', minWidth: 180, padding: '6px 10px' }}
          value={track.id}
          onChange={(e) => onSelectTopic && onSelectTopic(e.target.value)}
        >
          {tracks.map((t) => (
            <option key={t.id} value={t.id}>{t.title}</option>
          ))}
        </select>
      </div>

      {track.prerequisites?.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 12 }}>
          <span style={{ fontSize: '0.76rem', color: 'var(--text-secondary)', fontWeight: 600 }}>Prerequisites:</span>
          {track.prerequisites.map((pre) => (
            <span key={pre} className="badge">{pre}</span>
          ))}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 12 }}>
        {(track.roadmap || []).map((stage) => (
          <div
            key={stage.step}
            style={{
              padding: 12,
              borderRadius: 12,
              border: '1px solid var(--border-color)',
              background: 'rgba(13, 148, 136, 0.06)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
              <span className="badge">Step {stage.step}</span>
              <span style={{ fontSize: '0.74rem', color: 'var(--text-secondary)', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                <Clock size={12} /> {stage.phase}
              </span>
            </div>
            <div style={{ fontWeight: 700, fontSize: '0.9rem', marginBottom: 4 }}>{stage.title}</div>
            <p style={{ margin: 0, fontSize: '0.79rem', color: 'var(--text-secondary)', lineHeight: 1.45 }}>
              {stage.summary}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}
