import { useState } from 'react'
import { BarChart3, Play } from 'lucide-react'
import { adaptPrompt } from '../api'

const SCENARIO_PROMPTS = [
  { prompt: "Investigate today's failed transactions", expected: 'investigate_issue' },
  { prompt: 'Compare laptops under 60000 for programming', expected: 'compare_products' },
  { prompt: 'Prepare a monthly sales report', expected: 'analyze_report' },
  { prompt: 'Compare smartphones under 30000', expected: 'compare_products' },
  { prompt: 'Help me learn Python', expected: 'learn_topic' },
  { prompt: 'Organize my daily tasks', expected: 'manage_tasks' },
  { prompt: 'Show me a simple interface', expected: 'quick_action' },
  { prompt: 'Urgent: check failed payments now', expected: 'investigate_issue' },
  { prompt: 'Analyze quarterly revenue CSV', expected: 'analyze_report' },
  { prompt: 'Plan my daily schedule', expected: 'manage_tasks' },
]

export function EvaluationPanel({ evaluation, sessionClicks, onRefreshEvaluation }) {
  const [running, setRunning] = useState(false)
  const [scenarioResult, setScenarioResult] = useState(null)

  if (!evaluation) return null

  const staticWidgets = evaluation.static_widgets_count || 20
  const adaptiveWidgets = evaluation.avg_adaptive_widgets || 0
  const hiddenWidgets = evaluation.avg_irrelevant_hidden || 0

  const handleRunScenario = async () => {
    setRunning(true)
    const rows = []
    let matched = 0
    for (const item of SCENARIO_PROMPTS) {
      const t0 = performance.now()
      const res = await adaptPrompt(item.prompt, { viewport: 'desktop' }, true)
      const ms = Math.round(performance.now() - t0)
      const ok = res.plan.intent === item.expected
      if (ok) matched += 1
      rows.push({
        prompt: item.prompt,
        expected: item.expected,
        actual: res.plan.intent,
        widgets: res.plan.components.length,
        ms,
        ok,
      })
    }
    const avgMs = Math.round(rows.reduce((s, r) => s + r.ms, 0) / rows.length)
    setScenarioResult({
      accuracy: Math.round((matched / rows.length) * 100),
      avgMs,
      rows,
    })
    setRunning(false)
    if (onRefreshEvaluation) onRefreshEvaluation()
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14, flexWrap: 'wrap', gap: 8 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <BarChart3 size={18} color="var(--intent-accent)" />
          <h2 style={{ fontSize: '1.05rem' }}>Performance Evaluation: Static vs WebMorph</h2>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <span className="badge">Live Session Measurements</span>
          <button type="button" className="btn btn-primary" onClick={handleRunScenario} disabled={running}>
            <Play size={14} />
            {running ? 'Running 10 prompts...' : 'Run Scenario (10 Prompts)'}
          </button>
        </div>
      </div>

      <p style={{ margin: '0 0 16px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
        Computed directly from your guest session&apos;s recorded adaptations and feedback in SQLite.
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12, marginBottom: 16 }}>
        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Total Adaptations</div>
          <div style={{ fontSize: '1.3rem', fontWeight: 700, marginTop: 4 }}>{evaluation.total_adaptations}</div>
        </div>
        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Irrelevant Widgets Hidden</div>
          <div style={{ fontSize: '1.3rem', fontWeight: 700, marginTop: 4, color: '#059669' }}>
            {evaluation.total_adaptations > 0 ? `${hiddenWidgets} / ${staticWidgets}` : '—'}
          </div>
        </div>
        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Avg Adaptation Time</div>
          <div style={{ fontSize: '1.3rem', fontWeight: 700, marginTop: 4 }}>{evaluation.avg_response_ms} ms</div>
        </div>
        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Session Clicks</div>
          <div style={{ fontSize: '1.3rem', fontWeight: 700, marginTop: 4 }}>{sessionClicks}</div>
        </div>
        <div style={{ padding: 12, borderRadius: 12, background: '#FAF8F5', border: '1px solid var(--border-color)' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>User Satisfaction</div>
          <div style={{ fontSize: '1.3rem', fontWeight: 700, marginTop: 4 }}>
            {evaluation.satisfaction_rate !== null ? `${evaluation.satisfaction_rate}%` : 'No ratings yet'}
          </div>
        </div>
      </div>

      <div className="table-scroll">
        <table className="data-table">
          <thead>
            <tr>
              <th>Metric</th>
              <th>Static 20-Widget Dashboard</th>
              <th>WebMorph (Adaptive UI)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Visible Components</td>
              <td>{staticWidgets} (all shown at once)</td>
              <td><strong>{adaptiveWidgets || '—'}</strong> (prioritized by intent)</td>
            </tr>
            <tr>
              <td>Navigation Structure</td>
              <td>Static sidebar only</td>
              <td>Task-specific workflow stepper (2–4 steps)</td>
            </tr>
            <tr>
              <td>Feedback Ratings</td>
              <td>N/A</td>
              <td>{evaluation.helpful_count} Helpful / {evaluation.not_helpful_count} Not helpful</td>
            </tr>
          </tbody>
        </table>
      </div>

      {scenarioResult && (
        <div style={{ marginTop: 18 }}>
          <div style={{ display: 'flex', gap: 10, alignItems: 'center', marginBottom: 10 }}>
            <strong>10-Prompt Benchmark Results:</strong>
            <span className="badge">Accuracy: {scenarioResult.accuracy}%</span>
            <span className="badge">Avg Latency: {scenarioResult.avgMs} ms</span>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Prompt</th>
                  <th>Detected Intent</th>
                  <th>Widgets</th>
                  <th>Latency</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {scenarioResult.rows.map((r) => (
                  <tr key={r.prompt}>
                    <td>{r.prompt}</td>
                    <td><code>{r.actual}</code></td>
                    <td>{r.widgets} / 20</td>
                    <td>{r.ms} ms</td>
                    <td style={{ color: r.ok ? '#059669' : '#DC2626', fontWeight: 700 }}>
                      {r.ok ? 'PASS' : 'FAIL'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
