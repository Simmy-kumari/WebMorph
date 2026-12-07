import { useEffect, useRef, useState } from 'react'
import { FileUp, Sparkles } from 'lucide-react'

export function ResumeUpload({ resumeData, onUploadResume, onAnalyzeResumeText }) {
  const fileRef = useRef(null)
  const [jd, setJd] = useState(resumeData?.job_description || '')
  const [customText, setCustomText] = useState(resumeData?.resume_text || '')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (resumeData?.job_description) setJd(resumeData.job_description)
    if (resumeData?.resume_text) setCustomText(resumeData.resume_text)
  }, [resumeData])

  const handleFile = async (e) => {
    const file = e.target.files?.[0]
    if (!file || !onUploadResume) return
    setError('')
    setBusy(true)
    try {
      await onUploadResume(file, jd)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to parse resume file.')
    } finally {
      setBusy(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  const handleAnalyzeText = async () => {
    if (!onAnalyzeResumeText) return
    setError('')
    setBusy(true)
    try {
      await onAnalyzeResumeText(customText, jd)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Please enter at least 20 characters of resume text.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <FileUp size={18} color="var(--intent-accent)" />
          <h3 style={{ fontSize: '0.98rem', margin: 0 }}>Resume &amp; Job Description</h3>
        </div>
        <span className={`badge ${resumeData?.is_sample ? 'badge-sample' : ''}`}>
          {resumeData?.is_sample ? 'Sample Demo Resume' : resumeData?.filename}
        </span>
      </div>

      <input
        ref={fileRef}
        type="file"
        accept=".pdf,.docx,.txt"
        style={{ display: 'none' }}
        onChange={handleFile}
      />

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: 12 }}>
        <div>
          <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: 4 }}>
            Target Job Description
          </label>
          <textarea
            className="input"
            rows={5}
            value={jd}
            onChange={(e) => setJd(e.target.value)}
            placeholder="Paste the job description here..."
          />
        </div>

        <div>
          <label style={{ display: 'block', fontSize: '0.78rem', fontWeight: 600, marginBottom: 4 }}>
            Resume Text (or upload PDF / DOCX)
          </label>
          <textarea
            className="input"
            rows={5}
            value={customText}
            onChange={(e) => setCustomText(e.target.value)}
            placeholder="Paste resume text or upload a file below..."
          />
        </div>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 12 }}>
        <button type="button" className="btn btn-primary" disabled={busy} onClick={() => fileRef.current?.click()}>
          <FileUp size={15} />
          {busy ? 'Processing...' : 'Upload PDF / DOCX'}
        </button>
        <button type="button" className="btn btn-secondary" disabled={busy} onClick={handleAnalyzeText}>
          <Sparkles size={15} />
          Re-Analyze Text vs JD
        </button>
      </div>

      {error && (
        <div style={{ marginTop: 8, fontSize: '0.8rem', color: '#B91C1C' }}>{error}</div>
      )}
    </div>
  )
}
