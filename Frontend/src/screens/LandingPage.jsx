import { useEffect, useState } from 'react'
import { ArrowRight, Clock, History, LogOut, Sparkles, Trash2, User } from 'lucide-react'
import {
  clearAllHistoryApi,
  deleteHistoryItemApi,
  deleteProfilePhotoApi,
  executeIntent,
  fetchFeedbackApi,
  fetchHistory,
  fetchPreferencesApi,
  fetchProfilePhotoBlobUrl,
  updatePreferencesApi,
  uploadAttachmentApi,
  uploadProfilePhotoApi,
} from '../api'
import { AttachmentPreview } from '../components/AttachmentPreview'
import { FileUploadButton } from '../components/FileUploadButton'
import { HistoryDeleteButton } from '../components/HistoryDeleteButton'
import { PhotoUploadButton } from '../components/PhotoUploadButton'
import { ProfilePhotoUploader } from '../components/ProfilePhotoUploader'
import { AdaptiveEngine } from '../engine/AdaptiveEngine'

const SUGGESTED_PROMPTS = [
  'Find the best laptop under ₹70,000.',
  'Compare two smartphones.',
  'Analyse my sales report.',
  'Teach me Python in 30 days.',
  'Prepare me for a data analyst role.',
  'Improve my resume for a software developer job.',
]

export function LandingPage({ user, onLogout }) {
  const [prompt, setPrompt] = useState('')
  const [activeTab, setActiveTab] = useState('home') // 'home' | 'history' | 'profile'
  const [activeConfig, setActiveConfig] = useState(null)
  const [activeHistoryId, setActiveHistoryId] = useState(null)
  const [workspaceData, setWorkspaceData] = useState(null)
  const [workspaceContext, setWorkspaceContext] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searchHistory, setSearchHistory] = useState([])
  const [historyStatus, setHistoryStatus] = useState('')
  const [confirmClearAll, setConfirmClearAll] = useState(false)
  const [attachments, setAttachments] = useState([])
  const [uploadingAtt, setUploadingAtt] = useState(false)
  const [profilePhotoUrl, setProfilePhotoUrl] = useState('')
  const [feedbackList, setFeedbackList] = useState([])
  const [prefs, setPrefs] = useState({
    theme: 'light',
    font_size: 'medium',
    high_contrast: false,
    reduced_motion: false,
  })

  useEffect(() => {
    fetchHistory().then(setSearchHistory).catch(() => {})
    fetchFeedbackApi().then(setFeedbackList).catch(() => {})
    fetchPreferencesApi().then(setPrefs).catch(() => {})
    fetchProfilePhotoBlobUrl().then(setProfilePhotoUrl).catch(() => {})
  }, [])

  const handleAttachFiles = async (files) => {
    setError('')
    setUploadingAtt(true)
    try {
      const uploaded = []
      for (const f of files) {
        const res = await uploadAttachmentApi(f)
        uploaded.push(res)
      }
      setAttachments((prev) => [...prev, ...uploaded])
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to upload attachment.')
    } finally {
      setUploadingAtt(false)
    }
  }

  const handleDeleteHistory = async (id) => {
    setError('')
    await deleteHistoryItemApi(id)
    setSearchHistory((prev) => prev.filter((item) => item.id !== id))
    setHistoryStatus('History entry deleted.')
  }

  const handleClearAllHistory = async () => {
    setError('')
    await clearAllHistoryApi()
    setSearchHistory([])
    setConfirmClearAll(false)
    setHistoryStatus('All adaptation history cleared.')
  }

  const handleSaveProfilePhoto = async (file) => {
    await uploadProfilePhotoApi(file)
    const url = await fetchProfilePhotoBlobUrl()
    setProfilePhotoUrl(url)
  }

  const handleRemoveProfilePhoto = async () => {
    await deleteProfilePhotoApi()
    setProfilePhotoUrl('')
  }

  const savePrefs = async (patch) => {
    const next = { ...prefs, ...patch }
    setPrefs(next)
    try {
      const saved = await updatePreferencesApi(next)
      setPrefs(saved)
    } catch {
      // Keep local preference if offline
    }
  }

  const runIntent = async (text) => {
    const clean = (text || '').trim()
    if (!clean || loading) return
    setError('')
    setLoading(true)
    const device = window.innerWidth <= 600 ? 'mobile' : window.innerWidth <= 1024 ? 'tablet' : 'desktop'
    try {
      const res = await executeIntent(clean, {
        device,
        workspace_context: workspaceContext || undefined,
        attachment_ids: attachments.map((a) => a.id),
      })
      setActiveConfig(res.config)
      setActiveHistoryId(res.history_id || null)
      setWorkspaceData(res.data || null)
      setWorkspaceContext({
        previous_intent: res.config?.intent,
        previous_workspace: res.config?.selected_workspace,
        category: res.data?.category,
        budget: res.config?.extracted_requirements?.budget || res.data?.initial_budget,
        selected_product_ids: res.data?.selected_product_ids || (res.data?.products ? res.data.products.slice(0, 2).map((p) => p.id) : []),
      })
      setActiveTab('home')
      fetchHistory().then(setSearchHistory).catch(() => {})
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to analyze intent.')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    runIntent(prompt)
  }

  const fontScale = prefs.font_size === 'large' ? '110%' : prefs.font_size === 'small' ? '92%' : '100%'

  return (
    <div
      className="app-outer-frame"
      style={{
        fontSize: fontScale,
        filter: prefs.high_contrast ? 'contrast(1.18)' : 'none',
      }}
    >
      <div className="app-cream-window">
        <aside className="app-sidebar" aria-label="Primary Navigation">
          <div>
            <div className="sidebar-brand">
              <span className="brand-mark">
                <Sparkles size={18} />
              </span>
              <span>WebMorph</span>
            </div>

            <div className="sidebar-nav">
              <button
                type="button"
                className={`sidebar-btn ${activeTab === 'home' ? 'active' : ''}`}
                onClick={() => {
                  setActiveTab('home')
                  setActiveConfig(null)
                  setWorkspaceContext(null)
                }}
              >
                <Sparkles size={16} />
                Adaptive Home
              </button>
              <button
                type="button"
                className={`sidebar-btn ${activeTab === 'history' ? 'active' : ''}`}
                onClick={() => setActiveTab('history')}
              >
                <History size={16} />
                Adaptation History ({searchHistory.length})
              </button>
              <button
                type="button"
                className={`sidebar-btn ${activeTab === 'profile' ? 'active' : ''}`}
                onClick={() => setActiveTab('profile')}
              >
                <User size={16} />
                Profile &amp; Settings
              </button>
            </div>
          </div>

          <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: 12 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              {profilePhotoUrl ? (
                <img
                  src={profilePhotoUrl}
                  alt={user.name}
                  style={{ width: 28, height: 28, borderRadius: '50%', objectFit: 'cover' }}
                />
              ) : (
                <User size={18} />
              )}
              <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                Signed in as <strong>{user.name}</strong>
              </div>
            </div>
            <button type="button" className="sidebar-btn" onClick={onLogout}>
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </aside>

        <main className="app-main">
          {activeTab === 'home' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              {/* Persistent Natural-Language Bar for Real-Time Adaptation */}
              <form onSubmit={handleSubmit} className="prompt-card" style={{ marginTop: 0, flexDirection: 'column', alignItems: 'stretch', gap: 8 }}>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
                  <input
                    type="text"
                    className="prompt-input"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="Describe your goal (e.g. Find the best laptop under ₹70,000)..."
                    aria-label="Natural language prompt"
                    style={{ flex: 1, minWidth: 200 }}
                  />
                  <FileUploadButton disabled={loading || uploadingAtt} onFileSelected={handleAttachFiles} />
                  <PhotoUploadButton disabled={loading || uploadingAtt} onPhotoSelected={handleAttachFiles} />
                  <button type="submit" className="btn btn-primary" disabled={loading || uploadingAtt}>
                    {loading ? 'Adapting...' : uploadingAtt ? 'Uploading...' : 'Adapt Interface'}
                    <ArrowRight size={16} />
                  </button>
                </div>
                <AttachmentPreview
                  attachments={attachments}
                  onRemove={(id) => setAttachments((prev) => prev.filter((a) => a.id !== id))}
                />
              </form>

              {error && (
                <div className="card" style={{ borderLeft: '4px solid #DC2626', padding: 12, fontSize: '0.86rem' }}>
                  {error}
                </div>
              )}

              {!activeConfig ? (
                <div className="home-center">
                  <div className="ai-sparkle-mark" aria-hidden="true">
                    Ai
                  </div>
                  <h1 style={{ fontSize: 'clamp(1.75rem, 3vw, 2.4rem)', lineHeight: 1.15 }}>
                    What would you like to accomplish today, {user.name}?
                  </h1>
                  <p style={{ marginTop: 10, color: 'var(--text-secondary)', maxWidth: 580, lineHeight: 1.55 }}>
                    One platform. Multiple intelligent workspaces. One interface that adapts to your goal.
                  </p>
                  <div className="chip-row">
                    {SUGGESTED_PROMPTS.map((item) => (
                      <button
                        key={item}
                        type="button"
                        className="chip-btn"
                        onClick={() => {
                          setPrompt(item)
                          runIntent(item)
                        }}
                      >
                        {item}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <AdaptiveEngine
                  config={activeConfig}
                  workspaceData={workspaceData}
                  historyId={activeHistoryId}
                  reducedMotion={prefs.reduced_motion}
                  onContextChange={(patch) => setWorkspaceContext((prev) => ({ ...(prev || {}), ...patch }))}
                  onFeedbackSubmitted={() => fetchFeedbackApi().then(setFeedbackList).catch(() => {})}
                  onSelectPrompt={(nextPrompt) => {
                    setPrompt(nextPrompt)
                    runIntent(nextPrompt)
                  }}
                />
              )}
            </div>
          )}

          {activeTab === 'history' && (
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
                <h2 style={{ fontSize: '1.1rem', margin: 0 }}>Adaptation History</h2>
                {searchHistory.length > 0 && !confirmClearAll && (
                  <button type="button" className="btn btn-secondary" style={{ fontSize: '0.78rem' }} onClick={() => setConfirmClearAll(true)}>
                    <Trash2 size={14} /> Clear All History
                  </button>
                )}
                {confirmClearAll && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span style={{ fontSize: '0.78rem', color: '#B91C1C', fontWeight: 600 }}>Clear all history?</span>
                    <button type="button" className="btn btn-secondary" style={{ fontSize: '0.76rem' }} onClick={() => setConfirmClearAll(false)}>Cancel</button>
                    <button type="button" className="btn btn-primary" style={{ fontSize: '0.76rem', background: '#DC2626', borderColor: '#DC2626' }} onClick={handleClearAllHistory}>Confirm</button>
                  </div>
                )}
              </div>
              {historyStatus && (
                <div style={{ marginBottom: 10, fontSize: '0.82rem', color: '#047857' }}>{historyStatus}</div>
              )}
              {searchHistory.length === 0 ? (
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.88rem' }}>
                  No adaptations yet. Enter a prompt on Adaptive Home.
                </p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {searchHistory.map((h) => (
                    <div
                      key={h.id}
                      onClick={() => {
                        setPrompt(h.prompt)
                        runIntent(h.prompt)
                      }}
                      role="button"
                      tabIndex={0}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          setPrompt(h.prompt)
                          runIntent(h.prompt)
                        }
                      }}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        padding: 10,
                        borderRadius: 10,
                        border: '1px solid var(--border-color)',
                        background: '#FAF8F5',
                        cursor: 'pointer',
                        textAlign: 'left',
                        width: '100%',
                        gap: 10,
                      }}
                    >
                      <div style={{ flex: 1 }}>
                        <div style={{ fontWeight: 600 }}>{h.prompt}</div>
                        <div style={{ fontSize: '0.76rem', color: 'var(--text-secondary)' }}>
                          {h.intent} • {h.workspace} • {h.theme}
                        </div>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                          <Clock size={13} />
                          Re-open
                        </span>
                        <HistoryDeleteButton historyId={h.id} onDelete={handleDeleteHistory} />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'profile' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div className="card">
                <h2 style={{ fontSize: '1.1rem', marginBottom: 12 }}>User Profile</h2>
                <ProfilePhotoUploader
                  photoUrl={profilePhotoUrl}
                  userName={user.name}
                  onSavePhoto={handleSaveProfilePhoto}
                  onRemovePhoto={handleRemoveProfilePhoto}
                />
                <p style={{ fontSize: '0.9rem', margin: '4px 0' }}><strong>Name:</strong> {user.name}</p>
                <p style={{ fontSize: '0.9rem', margin: '4px 0' }}><strong>Email:</strong> {user.email}</p>
                <p style={{ fontSize: '0.9rem', margin: '4px 0' }}><strong>Provider:</strong> {user.auth_provider}</p>
                <p style={{ fontSize: '0.9rem', margin: '4px 0' }}><strong>Verified:</strong> {user.is_verified ? 'Yes' : 'No'}</p>
              </div>

              <div className="card">
                <h2 style={{ fontSize: '1.05rem', marginBottom: 12 }}>Accessibility &amp; Display Settings</h2>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16, alignItems: 'center' }}>
                  <label style={{ fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: 8 }}>
                    Font Size:
                    <select
                      aria-label="Font Size"
                      className="input"
                      style={{ width: 'auto', padding: '6px 10px' }}
                      value={prefs.font_size}
                      onChange={(e) => savePrefs({ font_size: e.target.value })}
                    >
                      <option value="small">Small</option>
                      <option value="medium">Medium</option>
                      <option value="large">Large</option>
                    </select>
                  </label>

                  <label style={{ fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                    <input
                      type="checkbox"
                      checked={prefs.high_contrast}
                      onChange={(e) => savePrefs({ high_contrast: e.target.checked })}
                    />
                    High Contrast
                  </label>

                  <label style={{ fontSize: '0.88rem', display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                    <input
                      type="checkbox"
                      checked={prefs.reduced_motion}
                      onChange={(e) => savePrefs({ reduced_motion: e.target.checked })}
                    />
                    Reduced Motion
                  </label>
                </div>
              </div>

              <div className="card">
                <h2 style={{ fontSize: '1.05rem', marginBottom: 10 }}>Recent Workspace Feedback ({feedbackList.length})</h2>
                {feedbackList.length === 0 ? (
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.86rem' }}>
                    No feedback submitted yet. Rate any adapted workspace at the bottom of the screen.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                    {feedbackList.map((fb) => (
                      <div key={fb.id} style={{ padding: 10, borderRadius: 10, border: '1px solid var(--border-color)', fontSize: '0.84rem' }}>
                        <strong>{fb.workspace}</strong> ({fb.intent}) — {fb.rating >= 4 ? 'Helpful' : 'Needs work'}
                        {fb.comment && <div style={{ color: 'var(--text-secondary)', marginTop: 2 }}>{fb.comment}</div>}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
