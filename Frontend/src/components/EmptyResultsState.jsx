import { SearchX } from 'lucide-react'

export function EmptyResultsState({
  title = 'No results found for your request.',
  suggestion = 'Try adjusting your filters or using different keywords.',
  isError = false,
}) {
  return (
    <div
      className="card"
      role="status"
      style={{
        textAlign: 'center',
        padding: '24px 16px',
        border: `1px dashed ${isError ? '#DC2626' : 'var(--border-color)'}`,
      }}
    >
      <SearchX size={28} color={isError ? '#DC2626' : 'var(--text-secondary)'} style={{ marginBottom: 8 }} />
      <div style={{ fontWeight: 700, fontSize: '0.94rem', marginBottom: 4 }}>
        {isError ? 'Service temporarily unavailable.' : title}
      </div>
      <p style={{ margin: 0, fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
        {isError ? 'Please try again in a moment.' : suggestion}
      </p>
    </div>
  )
}
