import { HelpCircle } from 'lucide-react'

export function ClarificationCard({ config, onSelectPrompt }) {
  const question =
    config?.clarification_question ||
    'Could you clarify which workspace you would like to open?'
  const options = Array.isArray(config?.clarification_options)
    ? config.clarification_options
    : []

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
        <HelpCircle size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Clarification Assistant</h3>
      </div>
      <p style={{ fontSize: '0.86rem', color: 'var(--text-secondary)', margin: '0 0 12px' }}>
        {question}
      </p>
      {options.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          {options.map((opt) => (
            <button
              key={opt}
              type="button"
              className="btn btn-secondary"
              style={{ fontSize: '0.8rem' }}
              onClick={() => onSelectPrompt && onSelectPrompt(opt)}
            >
              {opt}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
