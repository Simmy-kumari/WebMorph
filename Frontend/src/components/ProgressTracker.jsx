import { Target } from 'lucide-react'

export function ProgressTracker({
  config,
  learningData,
  completedLessons = [],
  quizStats = { correct: 0, total: 0 },
  careerData,
  completedMilestones = [],
}) {
  const isCareer = config?.selected_workspace === 'career_workspace'

  let completedCount = 0
  let totalCount = 0
  let label = 'Lessons Completed'
  let subtext = ''

  if (isCareer && careerData?.selected_profile) {
    const milestones = careerData.selected_profile.milestones || []
    totalCount = milestones.length
    completedCount = milestones.filter((m) => completedMilestones.includes(m.id)).length
    label = 'Career Milestones'
    const readiness = careerData.skill_gap?.readiness_pct ?? 0
    subtext = `Skill readiness: ${readiness}%`
  } else if (learningData?.selected_track) {
    const allLessons = (learningData.selected_track.roadmap || []).flatMap((s) => s.lessons || [])
    totalCount = allLessons.length
    completedCount = allLessons.filter((l) => completedLessons.includes(l.id)).length
    label = 'Lessons Completed'
    const quizTotal = quizStats.total || (learningData.selected_track.quiz || []).length
    subtext = `Quiz score: ${quizStats.correct}/${quizTotal}`
  }

  const pct = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Target size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Progress Tracker</h3>
        </div>
        <span className="badge">{pct}%</span>
      </div>

      <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', marginBottom: 8 }}>
        {label}: <strong>{completedCount}</strong> / {totalCount}
      </div>

      <div style={{ height: 10, borderRadius: 999, background: 'rgba(148, 163, 184, 0.2)', overflow: 'hidden' }}>
        <div
          style={{
            width: `${pct}%`,
            height: '100%',
            background: 'var(--intent-accent)',
            transition: 'width 0.25s ease',
          }}
        />
      </div>

      {subtext && (
        <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginTop: 8 }}>
          {subtext}
        </div>
      )}
    </div>
  )
}
