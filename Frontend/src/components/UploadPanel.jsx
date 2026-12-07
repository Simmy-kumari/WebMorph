import { useRef, useState } from 'react'
import { Download, FileSpreadsheet, FileText, RotateCcw, Upload } from 'lucide-react'

export function UploadPanel({ salesAnalytics, onUploadSales, onResetSample, onExportSales }) {
  const inputRef = useRef(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const handleFileChange = async (event) => {
    const file = event.target.files?.[0]
    if (!file || !onUploadSales) return
    setError('')
    setBusy(true)
    try {
      await onUploadSales(file)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to upload dataset.')
    } finally {
      setBusy(false)
      if (inputRef.current) inputRef.current.value = ''
    }
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
        <Upload size={18} color="var(--intent-accent)" />
        <h3 style={{ fontSize: '0.96rem', margin: 0 }}>Dataset &amp; Report Export</h3>
      </div>

      <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', margin: '0 0 12px' }}>
        Upload a <code>.csv</code> or <code>.xlsx</code> sales file to recompute all KPIs and charts with Pandas.
      </p>

      <input
        ref={inputRef}
        type="file"
        accept=".csv,.xlsx,.xls"
        style={{ display: 'none' }}
        onChange={handleFileChange}
      />

      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        <button
          type="button"
          className="btn btn-primary"
          disabled={busy}
          onClick={() => inputRef.current?.click()}
        >
          <Upload size={15} />
          {busy ? 'Analyzing...' : 'Upload CSV / Excel'}
        </button>

        {!salesAnalytics?.is_sample && onResetSample && (
          <button type="button" className="btn btn-secondary" onClick={onResetSample}>
            <RotateCcw size={15} />
            Reset to Sample Dataset
          </button>
        )}

        <hr style={{ border: 'none', borderTop: '1px solid var(--border-color)', margin: '6px 0' }} />

        <div style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: 6 }}>
          <Download size={14} />
          Export Current Report
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => onExportSales && onExportSales('excel')}
          >
            <FileSpreadsheet size={15} />
            Excel (.xlsx)
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => onExportSales && onExportSales('pdf')}
          >
            <FileText size={15} />
            PDF (.pdf)
          </button>
        </div>

        {error && (
          <div style={{ fontSize: '0.78rem', color: '#FCA5A5', marginTop: 4 }}>{error}</div>
        )}
      </div>
    </div>
  )
}
