import { BookOpen, Check, Undo2, X } from 'lucide-react'

export function ResumeSkillConfirmation({
  missingKeywords = [],
  confirmedSkills = [],
  onConfirmSkill,
  onRemoveConfirmedSkill,
}) {
  if (missingKeywords.length === 0 && confirmedSkills.length === 0) return null

  return (
    <div style={{ marginTop: 12, display: 'flex', flexDirection: 'column', gap: 10 }}>
      {confirmedSkills.length > 0 && (
        <div style={{ padding: 10, borderRadius: 10, border: '1px solid #059669', background: 'rgba(5, 150, 105, 0.06)' }}>
          <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#059669', marginBottom: 6 }}>
            Skills Added With Your Confirmation
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {confirmedSkills.map((skill) => (
              <button
                key={skill}
                type="button"
                className="btn btn-secondary"
                style={{ fontSize: '0.76rem', padding: '4px 8px' }}
                onClick={() => onRemoveConfirmedSkill && onRemoveConfirmedSkill(skill)}
                title="Undo / remove confirmed skill"
              >
                {skill} <Undo2 size={12} />
              </button>
            ))}
          </div>
        </div>
      )}

      {missingKeywords.map((skill) => (
        <div
          key={skill}
          style={{
            padding: 12,
            borderRadius: 10,
            border: '1px solid var(--border-color)',
            background: '#FFFBEB',
          }}
        >
          <p style={{ margin: '0 0 8px', fontSize: '0.82rem', color: '#1C1917' }}>
            Your selected job description mentions <strong>{skill}</strong>, but this skill was not found in your resume. Do you genuinely have this skill and want to add it to your resume?
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <button
              type="button"
              className="btn btn-primary"
              style={{ fontSize: '0.78rem' }}
              onClick={() => onConfirmSkill && onConfirmSkill(skill, true)}
            >
              <Check size={14} /> Yes, I have this skill – Add to resume
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.78rem' }}
              onClick={() => onConfirmSkill && onConfirmSkill(skill, false)}
            >
              <BookOpen size={14} /> <X size={12} /> No, I don&apos;t have this skill – Show learning resources
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}
