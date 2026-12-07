import { useState } from 'react'
import { Trash2 } from 'lucide-react'

export function HistoryDeleteButton({ historyId, onDelete }) {
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)

  const handleConfirm = async (e) => {
    e.stopPropagation()
    if (!onDelete) return
    setBusy(true)
    try {
      await onDelete(historyId)
    } finally {
      setBusy(false)
      setConfirming(false)
    }
  }

  if (confirming) {
    return (
      <div
        onClick={(e) => e.stopPropagation()}
        style={{ display: 'inline-flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}
      >
        <span style={{ fontSize: '0.74rem', color: '#B91C1C', fontWeight: 600 }}>
          Are you sure you want to delete this adaptation history?
        </span>
        <button
          type="button"
          className="btn btn-secondary"
          style={{ padding: '4px 8px', fontSize: '0.74rem' }}
          disabled={busy}
          onClick={(e) => {
            e.stopPropagation()
            setConfirming(false)
          }}
        >
          Cancel
        </button>
        <button
          type="button"
          className="btn btn-primary"
          style={{ padding: '4px 8px', fontSize: '0.74rem', background: '#DC2626', borderColor: '#DC2626' }}
          disabled={busy}
          onClick={handleConfirm}
        >
          {busy ? 'Deleting...' : 'Delete'}
        </button>
      </div>
    )
  }

  return (
    <button
      type="button"
      className="btn btn-secondary"
      aria-label="Delete history entry"
      style={{ padding: '5px 8px', fontSize: '0.76rem' }}
      onClick={(e) => {
        e.stopPropagation()
        setConfirming(true)
      }}
    >
      <Trash2 size={14} />
    </button>
  )
}
