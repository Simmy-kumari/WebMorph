import { GraduationCap } from 'lucide-react'
import { LearningVideoCard } from './LearningVideoCard'
import { ReadingResourceCard } from './ReadingResourceCard'

export function ResumeSkillLearningResources({ resources }) {
  if (!resources) return null

  return (
    <div className="card" style={{ marginTop: 12, borderLeft: '4px solid var(--intent-accent)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <GraduationCap size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>
          Learning Resources for {resources.skill}
        </h3>
      </div>
      <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', margin: '0 0 12px' }}>
        {resources.title} — build this skill before adding it to your resume.
      </p>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        <LearningVideoCard videos={resources.videos || []} />
        <ReadingResourceCard materials={resources.reading_materials || []} />
      </div>
    </div>
  )
}
