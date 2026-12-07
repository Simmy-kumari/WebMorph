import { Upload } from 'lucide-react'

export function SummaryPanel({ data, plan, onUploadCsv, csvError }) {
  const showUpload = plan?.intent === 'analyze_report' && typeof onUploadCsv === 'function'
  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
        <h3 style={{ fontSize: '0.95rem' }}>{data?.title || 'Summary'}</h3>
        {showUpload && (
          <label className="btn btn-primary" style={{ cursor: 'pointer' }}>
            <Upload size={15} />
            Upload CSV
            <input
              type="file"
              accept=".csv"
              style={{ display: 'none' }}
              onChange={(e) => {
                const file = e.target.files?.[0]
                if (file) onUploadCsv(file)
              }}
            />
          </label>
        )}
      </div>

      <p style={{ margin: '10px 0 0', fontSize: '0.88rem', color: 'var(--text-secondary)', lineHeight: 1.55 }}>
        {data?.text || 'Summary ready.'}
      </p>

      {csvError && (
        <p style={{ margin: '8px 0 0', fontSize: '0.82rem', color: '#991B1B' }}>{csvError}</p>
      )}
    </div>
  )
}
