import { AlertCircle, CheckCircle2, Gauge } from 'lucide-react'
import { ResumeSkillConfirmation } from './ResumeSkillConfirmation'
import { ResumeSkillLearningResources } from './ResumeSkillLearningResources'

export function SkillMatchPanel({ resumeData, onConfirmResumeSkill, onRemoveConfirmedSkill }) {
  if (!resumeData) return null
  const {
    ats_score: atsScore = 0,
    matched_keywords: matched = [],
    missing_keywords: missing = [],
    suggestions = [],
  } = resumeData

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Gauge size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.96rem', margin: 0 }}>ATS Keyword &amp; Skill Match</h3>
        </div>
        <span className="badge" style={{ fontWeight: 700 }}>ATS Score: {atsScore}%</span>
      </div>

      <div style={{ height: 10, borderRadius: 999, background: 'rgba(148, 163, 184, 0.2)', overflow: 'hidden', marginBottom: 14 }}>
        <div
          style={{
            width: `${atsScore}%`,
            height: '100%',
            background: atsScore >= 75 ? '#059669' : atsScore >= 50 ? '#D97706' : '#DC2626',
            transition: 'width 0.25s ease',
          }}
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: 12, marginBottom: 12 }}>
        <div style={{ padding: 12, borderRadius: 10, border: '1px solid var(--border-color)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem', fontWeight: 700, color: '#059669', marginBottom: 6 }}>
            <CheckCircle2 size={14} /> Matched Keywords ({matched.length})
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {matched.length ? matched.map((kw) => <span key={kw} className="badge">{kw}</span>) : <span style={{ fontSize: '0.78rem' }}>None matched yet</span>}
          </div>
        </div>

        <div style={{ padding: 12, borderRadius: 10, border: '1px solid var(--border-color)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.8rem', fontWeight: 700, color: '#B45309', marginBottom: 6 }}>
            <AlertCircle size={14} /> Missing Keywords ({missing.length})
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {missing.length ? missing.map((kw) => <span key={kw} className="badge">{kw}</span>) : <span style={{ fontSize: '0.78rem' }}>All JD keywords covered!</span>}
          </div>
        </div>
      </div>

      {suggestions.length > 0 && (
        <div style={{ padding: 10, borderRadius: 10, background: 'rgba(5, 150, 105, 0.06)', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, marginBottom: 4 }}>Optimization Suggestions</div>
          <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
            {suggestions.map((s) => <li key={s}>{s}</li>)}
          </ul>
        </div>
      )}

      <ResumeSkillConfirmation
        missingKeywords={missing}
        confirmedSkills={resumeData.confirmed_skills || []}
        onConfirmSkill={onConfirmResumeSkill}
        onRemoveConfirmedSkill={onRemoveConfirmedSkill}
      />

      <ResumeSkillLearningResources resources={resumeData.learning_resources} />
    </div>
  )
}
