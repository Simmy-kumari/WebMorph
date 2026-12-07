import { Briefcase, CheckCircle2, Circle } from 'lucide-react'

export function CareerRoadmap({
  careerData,
  completedMilestones = [],
  onSelectRole,
  onToggleMilestone,
}) {
  const profile = careerData?.selected_profile
  const roles = careerData?.available_roles || []
  if (!profile) return null

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Briefcase size={18} color="var(--intent-accent)" />
          <div>
            <h3 style={{ fontSize: '0.98rem', margin: 0 }}>{profile.role}</h3>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>Career Guidance Roadmap</span>
          </div>
        </div>

        <select
          aria-label="Select target career role"
          className="input"
          style={{ width: 'auto', minWidth: 210, padding: '6px 10px' }}
          value={profile.id}
          onChange={(e) => onSelectRole && onSelectRole(e.target.value)}
        >
          {roles.map((r) => (
            <option key={r.id} value={r.id}>{r.role}</option>
          ))}
        </select>
      </div>

      <p style={{ fontSize: '0.84rem', color: 'var(--text-secondary)', margin: '0 0 12px' }}>
        {profile.summary}
      </p>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {(profile.milestones || []).map((m) => {
          const done = completedMilestones.includes(m.id)
          return (
            <div
              key={m.id}
              style={{
                padding: 12,
                borderRadius: 12,
                border: `1px solid ${done ? 'var(--intent-accent)' : 'var(--border-color)'}`,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: 12,
                flexWrap: 'wrap',
              }}
            >
              <div>
                <span className="badge">{m.phase}</span>
                <div style={{ fontWeight: 700, fontSize: '0.9rem', marginTop: 6 }}>{m.title}</div>
                <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginTop: 3 }}>
                  Portfolio Project: <strong>{m.project}</strong>
                </div>
              </div>
              <button
                type="button"
                className={`btn ${done ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => onToggleMilestone && onToggleMilestone(m.id)}
              >
                {done ? <CheckCircle2 size={15} /> : <Circle size={15} />}
                {done ? 'Done' : 'Complete'}
              </button>
            </div>
          )
        })}
      </div>

      {profile.interview_focus?.length > 0 && (
        <div style={{ marginTop: 14 }}>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: 6 }}>
            Interview Focus Areas
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {profile.interview_focus.map((topic) => (
              <span key={topic} className="badge">{topic}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
