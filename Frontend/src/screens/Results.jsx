import { ArrowLeft, Code2, LayoutGrid, RotateCcw } from 'lucide-react'
import { DefaultDashboardWidgets } from '../components/DefaultDashboardWidgets'
import { ExplanationPanel } from '../components/ExplanationPanel'
import { FeedbackCard } from '../components/FeedbackCard'
import { PlanRenderer } from '../engine/PlanRenderer'

export function Results({
  prompt,
  result,
  viewport,
  pinnedComponents,
  onTogglePin,
  showNormalDashboard,
  onToggleNormalDashboard,
  canGoBack,
  onGoBack,
  onOpenUnderHood,
  onDemoReset,
  onSelectFollowUp,
  onUploadCsv,
  csvError,
}) {
  if (!result) return null
  const { plan, data, signals = [], duration_ms = 0 } = result
  const sourceLabel = plan.source === 'gemini' ? 'Gemini' : 'Demo mode (not Gemini)'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      {/* Top Action Bar */}
      <div className="topbar-row" style={{ marginBottom: 4 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
          {canGoBack && (
            <button type="button" className="btn" onClick={onGoBack}>
              <ArrowLeft size={16} />
              Back to previous layout
            </button>
          )}
          <button type="button" className="btn" onClick={onToggleNormalDashboard}>
            <LayoutGrid size={16} />
            {showNormalDashboard ? 'Back to adaptive UI' : 'Compare with normal dashboard'}
          </button>
          <button type="button" className="btn" onClick={onOpenUnderHood}>
            <Code2 size={16} />
            Under the hood
          </button>
          <button type="button" className="btn" onClick={onDemoReset}>
            <RotateCcw size={16} />
            Demo reset
          </button>
        </div>

        <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
          <span className="badge">{sourceLabel}</span>
          <span className="badge">{duration_ms} ms</span>
        </div>
      </div>

      {/* Intent Strip */}
      <div className="card intent-strip">
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16, fontSize: '0.84rem' }}>
          <div><strong>Input:</strong> {prompt}</div>
          <div><strong>Intent:</strong> <code>{plan.intent}</code></div>
          <div><strong>Layout:</strong> {plan.density} (Variant {plan.variant})</div>
          <div><strong>Tools:</strong> {(plan.components || []).length} active</div>
        </div>
        {signals.length > 0 && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, alignItems: 'center' }}>
            <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--text-secondary)' }}>
              Adaptation signals:
            </span>
            {signals.map((sig) => (
              <span key={sig} className="badge" style={{ fontSize: '0.72rem' }}>{sig}</span>
            ))}
          </div>
        )}
      </div>

      {/* Follow-up Question when confidence < 0.5 */}
      {plan.follow_up_question && (
        <div className="card" style={{ borderLeft: '5px solid var(--intent-accent)' }}>
          <div style={{ fontWeight: 700, marginBottom: 8 }}>
            {plan.follow_up_question.question || 'Could you clarify your goal?'}
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {(plan.follow_up_question.options || []).map((opt) => (
              <button
                key={opt}
                type="button"
                className="chip-btn"
                onClick={() => onSelectFollowUp(opt)}
              >
                {opt}
              </button>
            ))}
          </div>
        </div>
      )}

      {showNormalDashboard ? (
        <DefaultDashboardWidgets />
      ) : (
        <>
          <PlanRenderer
            plan={plan}
            data={data}
            viewport={viewport}
            pinnedComponents={pinnedComponents}
            onTogglePin={onTogglePin}
            onUploadCsv={onUploadCsv}
            csvError={csvError}
            onTriggerPrompt={onSelectFollowUp}
          />
          <ExplanationPanel explanation={plan.explanation} />
          <FeedbackCard key={result.history_id || plan.intent} historyId={result.history_id} />
        </>
      )}
    </div>
  )
}
