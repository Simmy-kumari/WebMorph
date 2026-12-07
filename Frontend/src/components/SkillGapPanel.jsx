import { useState } from 'react'
import { Check, Layers, Plus } from 'lucide-react'

export function SkillGapPanel({ careerData, onUpdateSkills }) {
  const [skillInput, setSkillInput] = useState('')
  const profile = careerData?.selected_profile
  const gap = careerData?.skill_gap
  if (!profile || !gap) return null

  const currentSkills = gap.current_skills || []

  const toggleSkill = (skill) => {
    const exists = currentSkills.some((s) => s.toLowerCase() === skill.toLowerCase())
    const next = exists
      ? currentSkills.filter((s) => s.toLowerCase() !== skill.toLowerCase())
      : [...currentSkills, skill]
    if (onUpdateSkills) onUpdateSkills(profile.id, next)
  }

  const addCustomSkill = (e) => {
    e.preventDefault()
    const trimmed = skillInput.trim()
    if (!trimmed) return
    if (!currentSkills.some((s) => s.toLowerCase() === trimmed.toLowerCase())) {
      onUpdateSkills && onUpdateSkills(profile.id, [...currentSkills, trimmed])
    }
    setSkillInput('')
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Layers size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Skill-Gap Analysis</h3>
        </div>
        <span className="badge">Readiness: {gap.readiness_pct}%</span>
      </div>

      <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0 0 10px' }}>
        Toggle the skills you already know to see your remaining gaps for <strong>{profile.role}</strong>.
      </p>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 12 }}>
        {(profile.required_skills || []).map((skill) => {
          const matched = (gap.matched_skills || []).includes(skill)
          return (
            <button
              key={skill}
              type="button"
              className={`btn ${matched ? 'btn-primary' : 'btn-secondary'}`}
              style={{ padding: '5px 10px', fontSize: '0.78rem' }}
              onClick={() => toggleSkill(skill)}
            >
              {matched && <Check size={13} />}
              {skill}
            </button>
          )
        })}
      </div>

      <form onSubmit={addCustomSkill} style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
        <input
          className="input"
          placeholder="Add another skill (e.g. Docker)"
          value={skillInput}
          onChange={(e) => setSkillInput(e.target.value)}
        />
        <button type="submit" className="btn btn-secondary">
          <Plus size={15} />
          Add
        </button>
      </form>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, fontSize: '0.78rem' }}>
        <div style={{ padding: 10, borderRadius: 10, border: '1px solid var(--border-color)' }}>
          <strong style={{ color: '#047857' }}>Matched ({gap.matched_skills.length})</strong>
          <div style={{ marginTop: 4, color: 'var(--text-secondary)' }}>
            {gap.matched_skills.length ? gap.matched_skills.join(', ') : 'None yet'}
          </div>
        </div>
        <div style={{ padding: 10, borderRadius: 10, border: '1px solid var(--border-color)' }}>
          <strong style={{ color: '#B45309' }}>Priority Gaps ({gap.missing_skills.length})</strong>
          <div style={{ marginTop: 4, color: 'var(--text-secondary)' }}>
            {gap.missing_skills.length ? gap.missing_skills.join(', ') : 'All target skills covered!'}
          </div>
        </div>
      </div>
    </div>
  )
}
