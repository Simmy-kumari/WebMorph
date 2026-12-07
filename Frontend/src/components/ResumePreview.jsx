import { FileCheck2, FileDown } from 'lucide-react'

export function ResumePreview({ resumeData, onExportResume }) {
  if (!resumeData) return null

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <FileCheck2 size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.96rem', margin: 0 }}>ATS Resume Preview &amp; Export</h3>
        </div>

        <div style={{ display: 'flex', gap: 8 }}>
          <button type="button" className="btn btn-secondary" onClick={() => onExportResume && onExportResume('pdf')}>
            <FileDown size={15} />
            Export PDF
          </button>
          <button type="button" className="btn btn-primary" onClick={() => onExportResume && onExportResume('docx')}>
            <FileDown size={15} />
            Export DOCX
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: 12 }}>
        <div>
          <div style={{ fontSize: '0.76rem', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: 4 }}>
            Before (Original)
          </div>
          <pre
            style={{
              margin: 0,
              padding: 12,
              borderRadius: 10,
              border: '1px solid var(--border-color)',
              background: '#F8FAFC',
              color: '#0F172A',
              fontSize: '0.75rem',
              whiteSpace: 'pre-wrap',
              maxHeight: 240,
              overflowY: 'auto',
            }}
          >
            {resumeData.before_preview}
          </pre>
        </div>

        <div>
          <div style={{ fontSize: '0.76rem', fontWeight: 700, color: 'var(--intent-accent)', marginBottom: 4 }}>
            After (ATS-Structured Preview)
          </div>
          <pre
            style={{
              margin: 0,
              padding: 12,
              borderRadius: 10,
              border: '1px solid var(--intent-accent)',
              background: '#ECFDF5',
              color: '#064E3B',
              fontSize: '0.75rem',
              whiteSpace: 'pre-wrap',
              maxHeight: 240,
              overflowY: 'auto',
            }}
          >
            {resumeData.after_preview}
          </pre>
        </div>
      </div>
    </div>
  )
}
