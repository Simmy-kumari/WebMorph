import { useRef } from 'react'
import { Camera } from 'lucide-react'

export function PhotoUploadButton({ disabled = false, onPhotoSelected }) {
  const ref = useRef(null)

  const handleChange = (e) => {
    const files = Array.from(e.target.files || [])
    if (files.length > 0 && onPhotoSelected) {
      onPhotoSelected(files)
    }
    if (ref.current) ref.current.value = ''
  }

  return (
    <>
      <input
        ref={ref}
        type="file"
        multiple
        accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
        capture="environment"
        style={{ display: 'none' }}
        onChange={handleChange}
      />
      <button
        type="button"
        className="btn btn-secondary"
        disabled={disabled}
        onClick={() => ref.current?.click()}
        title="Upload or Capture Photo (JPG, PNG, WEBP)"
        style={{ padding: '8px 12px', fontSize: '0.8rem' }}
      >
        <Camera size={15} />
        Upload Photo
      </button>
    </>
  )
}
