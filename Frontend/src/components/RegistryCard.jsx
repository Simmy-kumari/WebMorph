export function RegistryCard({ componentMeta, config, info, onSelectPrompt }) {
  return (
    <div className="card" style={{ height: '100%' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
        <strong style={{ fontSize: '0.95rem' }}>{info.title}</strong>
        <span className="badge">
          P{componentMeta.priority} • {componentMeta.size}
        </span>
      </div>
      <p style={{ margin: '8px 0 0', fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
        {info.desc}
      </p>
      {componentMeta.id === 'clarification_card' && config?.clarification_question && (
        <div style={{ marginTop: 12 }}>
          <div style={{ fontWeight: 600, fontSize: '0.86rem', marginBottom: 8 }}>
            {config.clarification_question}
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {(config.clarification_options || []).map((opt) => (
              <button
                key={opt}
                type="button"
                className="chip-btn"
                onClick={() => onSelectPrompt && onSelectPrompt(opt)}
              >
                {opt}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
