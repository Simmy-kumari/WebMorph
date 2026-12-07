import { useState } from 'react'
import { HelpCircle } from 'lucide-react'

export function QuizCard({ learningData, onQuizScore }) {
  const questions = learningData?.selected_track?.quiz || []
  const [answers, setAnswers] = useState({})

  if (questions.length === 0) return null

  const selectOption = (qId, optIdx) => {
    const next = { ...answers, [qId]: optIdx }
    setAnswers(next)
    if (onQuizScore) {
      const correctCount = questions.filter((q) => next[q.id] === q.correct_index).length
      onQuizScore(correctCount, questions.length)
    }
  }

  const answeredCount = Object.keys(answers).length
  const correctCount = questions.filter((q) => answers[q.id] === q.correct_index).length

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <HelpCircle size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Practice Quiz</h3>
        </div>
        <span className="badge">Score: {correctCount}/{questions.length}</span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
        {questions.map((q, idx) => {
          const picked = answers[q.id]
          const isAnswered = picked !== undefined
          const isCorrect = picked === q.correct_index

          return (
            <div key={q.id} style={{ padding: 12, borderRadius: 10, border: '1px solid var(--border-color)' }}>
              <div style={{ fontWeight: 600, fontSize: '0.86rem', marginBottom: 8 }}>
                {idx + 1}. {q.question}
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                {q.options.map((opt, optIdx) => {
                  const active = picked === optIdx
                  return (
                    <button
                      key={opt}
                      type="button"
                      className={`btn ${active ? 'btn-primary' : 'btn-secondary'}`}
                      style={{ justifyContent: 'flex-start', textAlign: 'left', fontSize: '0.8rem' }}
                      onClick={() => selectOption(q.id, optIdx)}
                    >
                      {opt}
                    </button>
                  )
                })}
              </div>
              {isAnswered && (
                <div
                  style={{
                    marginTop: 8,
                    fontSize: '0.78rem',
                    color: isCorrect ? '#047857' : '#B91C1C',
                    fontWeight: 500,
                  }}
                >
                  {isCorrect ? 'Correct! ' : 'Not quite. '}
                  {q.explanation}
                </div>
              )}
            </div>
          )
        })}
      </div>

      {answeredCount === questions.length && (
        <div style={{ marginTop: 10, fontSize: '0.82rem', fontWeight: 600, color: 'var(--intent-accent)' }}>
          Quiz complete: {correctCount} of {questions.length} correct.
        </div>
      )}
    </div>
  )
}
