import { useRef, useState } from 'react'
import { Camera, Trash2, Upload, User } from 'lucide-react'

export function ProfilePhotoUploader({
  photoUrl,
  userName,
  onSavePhoto,
  onRemovePhoto,
}) {
  const inputRef = useRef(null)
  const [pendingFile, setPendingFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [statusMsg, setStatusMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')

  const handleFilePick = (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setErrorMsg('')
    setStatusMsg('')
    const allowed = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
    if (!allowed.includes(file.type.toLowerCase())) {
      setErrorMsg('Please select a JPG, JPEG, PNG, or WEBP image.')
      return
    }
    setPendingFile(file)
    setPreviewUrl(URL.createObjectURL(file))
  }

  const handleSave = async () => {
    if (!pendingFile || !onSavePhoto) return
    setBusy(true)
    setErrorMsg('')
    setStatusMsg('')
    try {
      await onSavePhoto(pendingFile)
      setPendingFile(null)
      setPreviewUrl('')
      setStatusMsg('Profile photo saved.')
    } catch (err) {
      setErrorMsg(err?.response?.data?.detail || 'Failed to upload profile photo.')
    } finally {
      setBusy(false)
      if (inputRef.current) inputRef.current.value = ''
    }
  }

  const handleRemove = async () => {
    if (!onRemovePhoto) return
    setBusy(true)
    setErrorMsg('')
    setStatusMsg('')
    try {
      await onRemovePhoto()
      setPendingFile(null)
      setPreviewUrl('')
      setStatusMsg('Profile photo removed.')
    } catch (err) {
      setErrorMsg(err?.response?.data?.detail || 'Failed to remove profile photo.')
    } finally {
      setBusy(false)
    }
  }

  const displaySrc = previewUrl || photoUrl

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 16, flexWrap: 'wrap', marginBottom: 14 }}>
      <div
        style={{
          width: 68,
          height: 68,
          borderRadius: '50%',
          overflow: 'hidden',
          border: '2px solid var(--border-color)',
          background: '#E2E8F0',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexShrink: 0,
        }}
      >
        {displaySrc ? (
          <img src={displaySrc} alt={userName || 'Profile'} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        ) : (
          <User size={28} color="#475569" />
        )}
      </div>

      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
        style={{ display: 'none' }}
        onChange={handleFilePick}
      />

      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <button type="button" className="btn btn-secondary" disabled={busy} onClick={() => inputRef.current?.click()}>
            <Camera size={14} />
            {photoUrl ? 'Change Photo' : 'Upload Profile Photo'}
          </button>

          {pendingFile && (
            <button type="button" className="btn btn-primary" disabled={busy} onClick={handleSave}>
              <Upload size={14} />
              {busy ? 'Saving...' : 'Save Photo'}
            </button>
          )}

          {photoUrl && !pendingFile && (
            <button type="button" className="btn btn-secondary" disabled={busy} onClick={handleRemove}>
              <Trash2 size={14} />
              Remove Photo
            </button>
          )}
        </div>

        {statusMsg && <span style={{ fontSize: '0.78rem', color: '#047857' }}>{statusMsg}</span>}
        {errorMsg && <span style={{ fontSize: '0.78rem', color: '#B91C1C' }}>{errorMsg}</span>}
      </div>
    </div>
  )
}
