import { Sparkles } from 'lucide-react'

export function ExplanationPanel({ config }) {
  if (!config) return null
  const visibleCount = (config.components || []).filter((c) => c.visible !== false).length

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <Sparkles size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Adaptation Explanation</h3>
      </div>
      <p style={{ fontSize: '0.83rem', color: 'var(--text-secondary)', margin: '0 0 10px' }}>
        {config.explanation}
      </p>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, fontSize: '0.76rem' }}>
        <span className="badge">Theme: {config.theme}</span>
        <span className="badge">Density: {config.density}</span>
        <span className="badge">Active Modules: {visibleCount}</span>
      </div>
    </div>
  )
}
