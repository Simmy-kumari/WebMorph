import { CheckCircle2, Circle, ExternalLink, FileCode2 } from 'lucide-react'
import { LearningVideoCard } from './LearningVideoCard'
import { ReadingResourceCard } from './ReadingResourceCard'

export function LessonCards({ learningData, completedLessons = [], onToggleLesson }) {
  const track = learningData?.selected_track
  const roadmap = track?.roadmap || []
  const lessons = roadmap.flatMap((stage) =>
    (stage.lessons || []).map((l) => ({ ...l, phase: stage.phase }))
  )
  if (lessons.length === 0) return null

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
        <FileCode2 size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Interactive Lesson Cards</h3>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        {lessons.map((lesson) => {
          const done = completedLessons.includes(lesson.id)
          return (
            <div
              key={lesson.id}
              style={{
                padding: 14,
                borderRadius: 12,
                border: `1px solid ${done ? 'var(--intent-accent)' : 'var(--border-color)'}`,
                background: done ? 'rgba(13, 148, 136, 0.08)' : 'transparent',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
                <div>
                  <span className="badge">{lesson.phase} • {lesson.duration}</span>
                  <div style={{ fontWeight: 700, fontSize: '0.94rem', marginTop: 6 }}>{lesson.title}</div>
                </div>
                <button
                  type="button"
                  className={`btn ${done ? 'btn-primary' : 'btn-secondary'}`}
                  onClick={() => onToggleLesson && onToggleLesson(lesson.id)}
                >
                  {done ? <CheckCircle2 size={15} /> : <Circle size={15} />}
                  {done ? 'Completed' : 'Mark Complete'}
                </button>
              </div>

              <p style={{ fontSize: '0.83rem', color: 'var(--text-secondary)', margin: '8px 0' }}>
                {lesson.notes}
              </p>

              {lesson.example && (
                <pre
                  style={{
                    margin: '8px 0',
                    padding: 10,
                    borderRadius: 8,
                    background: '#0F172A',
                    color: '#E2E8F0',
                    fontSize: '0.78rem',
                    overflowX: 'auto',
                  }}
                >
                  <code>{lesson.example}</code>
                </pre>
              )}

              {lesson.doc_url && (
                <a
                  href={lesson.doc_url}
                  target="_blank"
                  rel="noreferrer"
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 5,
                    fontSize: '0.8rem',
                    color: 'var(--intent-accent)',
                    fontWeight: 600,
                    textDecoration: 'none',
                  }}
                >
                  <ExternalLink size={13} />
                  {lesson.doc_label || 'Official Documentation'}
                </a>
              )}
            </div>
          )
        })}
      </div>

      <div style={{ marginTop: 14, display: 'flex', flexDirection: 'column', gap: 12 }}>
        <LearningVideoCard videos={track?.videos || []} />
        <ReadingResourceCard materials={track?.reading_materials || []} />
      </div>
    </div>
  )
}
