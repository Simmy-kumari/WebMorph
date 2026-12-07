import { useState } from 'react'
import { CheckCircle2, MessageSquareHeart, ThumbsDown, ThumbsUp } from 'lucide-react'
import { submitFeedback } from '../api'

export function FeedbackCard({ historyId, onFeedbackSaved }) {
  const [rating, setRating] = useState(null)
  const [comment, setComment] = useState('')
  const [submitted, setSubmitted] = useState(false)
  const [saving, setSaving] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!rating || !historyId || saving) return
    setSaving(true)
    try {
      await submitFeedback({ history_id: historyId, rating, comment: comment.trim() })
      setSubmitted(true)
      if (onFeedbackSaved) onFeedbackSaved(rating)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
        <MessageSquareHeart size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.95rem' }}>Is this workspace useful for your task?</h3>
      </div>

      {submitted ? (
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#059669', fontSize: '0.88rem', fontWeight: 600 }}>
          <CheckCircle2 size={18} />
          {rating === 'not_helpful'
            ? 'Feedback saved. Your next request for this intent will switch to the alternate variant.'
            : 'Feedback saved. AdaptUI will keep this layout variant for your next request.'}
        </div>
      ) : (
        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <button
              type="button"
              className={`btn ${rating === 'helpful' ? 'btn-primary' : ''}`}
              onClick={() => setRating('helpful')}
            >
              <ThumbsUp size={15} />
              Helpful
            </button>
            <button
              type="button"
              className={`btn ${rating === 'not_helpful' ? 'btn-primary' : ''}`}
              onClick={() => setRating('not_helpful')}
            >
              <ThumbsDown size={15} />
              Not helpful
            </button>
          </div>

          {rating && (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              <input
                type="text"
                value={comment}
                onChange={(e) => setComment(e.target.value)}
                placeholder="Suggest a change (optional)..."
                aria-label="Suggest a change"
                style={{
                  flex: 1,
                  minWidth: 200,
                  minHeight: 44,
                  padding: '8px 12px',
                  borderRadius: 10,
                  border: '1px solid var(--border-color)',
                }}
              />
              <button type="submit" className="btn btn-primary" disabled={saving}>
                {saving ? 'Saving...' : 'Submit feedback'}
              </button>
            </div>
          )}
        </form>
      )}
    </div>
  )
}
