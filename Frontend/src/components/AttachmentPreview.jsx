import { FileText, Image as ImageIcon, X } from 'lucide-react'

export function AttachmentPreview({ attachments = [], onRemove }) {
  if (!attachments || attachments.length === 0) return null

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 8 }}>
      {attachments.map((att) => (
        <div
          key={att.id || att.filename}
          className="badge"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 6,
            padding: '5px 10px',
            borderRadius: 10,
          }}
        >
          {att.kind === 'photo' ? <ImageIcon size={13} /> : <FileText size={13} />}
          <span>{att.filename}</span>
          {onRemove && (
            <button
              type="button"
              aria-label={`Remove ${att.filename}`}
              onClick={() => onRemove(att.id)}
              style={{
                border: 'none',
                background: 'transparent',
                cursor: 'pointer',
                padding: 0,
                display: 'inline-flex',
                color: 'inherit',
              }}
            >
              <X size={13} />
            </button>
          )}
        </div>
      ))}
    </div>
  )
}
