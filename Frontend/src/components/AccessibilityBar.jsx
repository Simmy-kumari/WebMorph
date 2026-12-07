export function AccessibilityBar({ prefs, onUpdatePrefs }) {
  return (
    <div className="card" style={{ marginBottom: 14 }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8, justifyContent: 'space-between' }}>
        <strong style={{ fontSize: '0.84rem' }}>Accessibility Controls</strong>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, alignItems: 'center' }}>
          {[
            { id: 'small', label: 'A-' },
            { id: 'medium', label: 'A' },
            { id: 'large', label: 'A+' },
          ].map((f) => (
            <button
              key={f.id}
              type="button"
              aria-label={`Font size ${f.label}`}
              aria-pressed={prefs.font_size === f.id}
              className={`btn ${prefs.font_size === f.id ? 'btn-primary' : ''}`}
              onClick={() => onUpdatePrefs({ ...prefs, font_size: f.id })}
            >
              {f.label}
            </button>
          ))}

          <button
            type="button"
            aria-pressed={prefs.high_contrast}
            className={`btn ${prefs.high_contrast ? 'btn-primary' : ''}`}
            onClick={() => onUpdatePrefs({ ...prefs, high_contrast: !prefs.high_contrast })}
          >
            High contrast
          </button>

          <button
            type="button"
            aria-pressed={prefs.simplified}
            className={`btn ${prefs.simplified ? 'btn-primary' : ''}`}
            onClick={() => onUpdatePrefs({ ...prefs, simplified: !prefs.simplified })}
          >
            Simplified
          </button>

          <button
            type="button"
            aria-pressed={prefs.large_buttons}
            className={`btn ${prefs.large_buttons ? 'btn-primary' : ''}`}
            onClick={() => onUpdatePrefs({ ...prefs, large_buttons: !prefs.large_buttons })}
          >
            Larger buttons
          </button>

          <button
            type="button"
            aria-pressed={prefs.reduced_motion}
            className={`btn ${prefs.reduced_motion ? 'btn-primary' : ''}`}
            onClick={() => onUpdatePrefs({ ...prefs, reduced_motion: !prefs.reduced_motion })}
          >
            Reduced motion
          </button>
        </div>
      </div>
    </div>
  )
}
