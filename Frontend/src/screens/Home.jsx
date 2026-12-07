import { ArrowRight, LayoutGrid } from 'lucide-react'
import { DefaultDashboardWidgets } from '../components/DefaultDashboardWidgets'

const EXAMPLE_CHIPS = [
  "Investigate today's failed transactions",
  'Compare laptops under 60000 for programming',
  'Prepare a monthly sales report',
  'Help me learn Python',
]

export function Home({
  prompt,
  onPromptChange,
  onSubmitPrompt,
  showNormalDashboard,
  onToggleNormalDashboard,
}) {
  const handleFormSubmit = (e) => {
    e.preventDefault()
    if (!prompt.trim()) return
    onSubmitPrompt(prompt.trim())
  }

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
      <div className="topbar-row">
        <span className="badge">Adaptive Intent Engine</span>
        <button type="button" className="btn" onClick={onToggleNormalDashboard}>
          <LayoutGrid size={16} />
          {showNormalDashboard ? 'Hide normal dashboard' : 'Compare with normal dashboard'}
        </button>
      </div>

      {showNormalDashboard ? (
        <DefaultDashboardWidgets />
      ) : (
        <div className="home-center">
          <div className="ai-sparkle-mark" aria-hidden="true">
            Ai
          </div>
          <h1 style={{ fontSize: 'clamp(1.75rem, 3vw, 2.5rem)', lineHeight: 1.15 }}>
            Welcome back! What can I help you with today?
          </h1>
          <p style={{ marginTop: 12, color: 'var(--text-secondary)', maxWidth: 560, lineHeight: 1.55 }}>
            Tell AdaptUI your goal in plain language. Instead of forcing you through a 20-widget
            static dashboard, the interface restructures around your task.
          </p>

          <form onSubmit={handleFormSubmit} className="prompt-card">
            <input
              type="text"
              className="prompt-input"
              value={prompt}
              onChange={(e) => onPromptChange(e.target.value)}
              placeholder="Try: Investigate today's failed transactions"
              aria-label="Describe what you want to accomplish"
            />
            <button type="submit" className="btn btn-primary">
              Adapt Interface
              <ArrowRight size={16} />
            </button>
          </form>

          <div className="chip-row">
            {EXAMPLE_CHIPS.map((chip) => (
              <button
                key={chip}
                type="button"
                className="chip-btn"
                onClick={() => {
                  onPromptChange(chip)
                  onSubmitPrompt(chip)
                }}
              >
                {chip}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
