import { Sparkles } from 'lucide-react'

export function Loading({ stepLabel }) {
  return (
    <div className="home-center" role="status" aria-live="polite">
      <div className="ai-sparkle-mark">
        <Sparkles size={24} />
      </div>
      <h2 style={{ fontSize: '1.35rem' }}>{stepLabel || 'Understanding intent...'}</h2>
      <p style={{ color: 'var(--text-secondary)', marginTop: 8, fontSize: '0.9rem' }}>
        Understanding intent -&gt; Choosing layout -&gt; Restructuring
      </p>
    </div>
  )
}
