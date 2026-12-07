import { Zap } from 'lucide-react'

const WORKSPACE_SHORTCUTS = [
  { label: 'Product Search & Compare', prompt: 'Find the best laptop under ₹70,000.' },
  { label: 'Sales Analytics Dashboard', prompt: 'Analyse my sales report.' },
  { label: 'Learning Roadmap', prompt: 'Teach me Python in 30 days.' },
  { label: 'Career Guidance', prompt: 'Prepare me for a data analyst role.' },
  { label: 'Resume Optimization', prompt: 'Improve my resume for a software developer job.' },
]

export function QuickActions({ onSelectPrompt }) {
  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
        <Zap size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Quick Workspace Actions</h3>
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        {WORKSPACE_SHORTCUTS.map((item) => (
          <button
            key={item.label}
            type="button"
            className="btn btn-secondary"
            style={{ justifyContent: 'flex-start', textAlign: 'left', fontSize: '0.82rem' }}
            onClick={() => onSelectPrompt && onSelectPrompt(item.prompt)}
          >
            {item.label}
          </button>
        ))}
      </div>
    </div>
  )
}
