import { useRef } from 'react'
import { Paperclip } from 'lucide-react'

export function FileUploadButton({ disabled = false, onFileSelected }) {
  const ref = useRef(null)

  const handleChange = (e) => {
    const files = Array.from(e.target.files || [])
    if (files.length > 0 && onFileSelected) {
      onFileSelected(files)
    }
    if (ref.current) ref.current.value = ''
  }

  return (
    <>
      <input
        ref={ref}
        type="file"
        multiple
        accept=".pdf,.docx,.txt,.md,.csv,.xlsx"
        style={{ display: 'none' }}
        onChange={handleChange}
      />
      <button
        type="button"
        className="btn btn-secondary"
        disabled={disabled}
        onClick={() => ref.current?.click()}
        title="Upload File (PDF, DOCX, TXT, CSV, XLSX)"
        style={{ padding: '8px 12px', fontSize: '0.8rem' }}
      >
        <Paperclip size={15} />
        Upload File
      </button>
    </>
  )
}
