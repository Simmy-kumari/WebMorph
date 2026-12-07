import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { Info, Layers, ThumbsDown, ThumbsUp } from 'lucide-react'
import {
  analyzeResumeTextApi,
  analyzeSkillGapApi,
  confirmResumeSkillApi,
  exportOptimizedResume,
  exportSalesReport,
  fetchCareerProfile,
  fetchLearningTrack,
  fetchSalesAnalytics,
  resetSalesSample,
  searchProducts,
  submitFeedbackApi,
  uploadResumeFile,
  uploadSalesFile,
} from '../api'
import { AttachmentPreview } from '../components/AttachmentPreview'
import { resolveRegistryComponent } from './registry'

const THEME_STYLES = {
  product_light: { background: '#F8FAFC', color: '#0F172A' },
  sales_navy: { background: '#0B1120', color: '#F8FAFC', '--card-bg': '#111827', '--text-primary': '#F8FAFC', '--text-secondary': '#94A3B8', '--border-color': '#1E293B' },
  learning_warm: { background: '#FFFBEB', color: '#1C1917' },
  resume_minimal: { background: '#F9FAFB', color: '#111827' },
  career_pro: { background: '#EEF2FF', color: '#1E1B4B' },
  general_clean: { background: '#F4F1EA', color: '#18181B' },
}

export function AdaptiveEngine({ config, workspaceData, historyId, reducedMotion = false, onSelectPrompt, onFeedbackSubmitted, onContextChange }) {
  const [activeStepIdx, setActiveStepIdx] = useState(0)
  const [feedbackComment, setFeedbackComment] = useState('')
  const [feedbackSent, setFeedbackSent] = useState(null)
  const [products, setProducts] = useState(workspaceData?.products || [])
  const [selectedIds, setSelectedIds] = useState([])
  const [filters, setFilters] = useState({
    category: workspaceData?.category || 'laptop',
    maxPrice: workspaceData?.initial_budget || 70000,
    brand: 'all',
    minRating: 0,
    sortBy: 'price_asc',
  })

  const [salesAnalytics, setSalesAnalytics] = useState(workspaceData?.sales_analytics || null)
  const [salesFilters, setSalesFilters] = useState({
    month: 'all',
    category: 'all',
    region: 'all',
    search: '',
  })
  const [learningData, setLearningData] = useState(workspaceData?.learning_data || null)
  const [completedLessons, setCompletedLessons] = useState([])
  const [quizStats, setQuizStats] = useState({ correct: 0, total: 0 })
  const [careerData, setCareerData] = useState(workspaceData?.career_data || null)
  const [completedMilestones, setCompletedMilestones] = useState([])
  const [resumeData, setResumeData] = useState(workspaceData?.resume_data || null)

  useEffect(() => {
    setActiveStepIdx(0)
    if (workspaceData?.products) {
      setProducts(workspaceData.products)
      const preserved = workspaceData.selected_product_ids
      setSelectedIds(
        Array.isArray(preserved) && preserved.length > 0
          ? preserved
          : workspaceData.products.slice(0, 2).map((p) => p.id)
      )
      setFilters({
        category: workspaceData.category || 'laptop',
        maxPrice: workspaceData.initial_budget || 70000,
        brand: 'all',
        minRating: 0,
        sortBy: 'price_asc',
      })
    }
    if (workspaceData?.sales_analytics) {
      setSalesAnalytics(workspaceData.sales_analytics)
      setSalesFilters({ month: 'all', category: 'all', region: 'all', search: '' })
    }
    if (workspaceData?.learning_data) {
      setLearningData(workspaceData.learning_data)
      setQuizStats({ correct: 0, total: workspaceData.learning_data.selected_track?.quiz?.length || 0 })
    }
    if (workspaceData?.career_data) {
      setCareerData(workspaceData.career_data)
    }
    if (workspaceData?.resume_data) {
      setResumeData(workspaceData.resume_data)
    }
    setFeedbackSent(null)
    setFeedbackComment('')
  }, [workspaceData, config])

  const handleFeedback = async (rating) => {
    try {
      await submitFeedbackApi({
        history_id: historyId || null,
        intent: config.intent,
        workspace: config.selected_workspace,
        rating,
        comment: feedbackComment,
      })
      setFeedbackSent(rating)
      if (onFeedbackSubmitted) onFeedbackSubmitted()
    } catch {
      // Ignore offline feedback errors
    }
  }

  const handleSelectTopic = async (topic) => {
    try {
      const data = await fetchLearningTrack(topic)
      setLearningData(data)
      setQuizStats({ correct: 0, total: data.selected_track?.quiz?.length || 0 })
    } catch {
      // Keep current track if offline
    }
  }

  const toggleLesson = (id) => {
    setCompletedLessons((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]))
  }

  const handleSelectRole = async (roleId) => {
    try {
      const data = await fetchCareerProfile(roleId)
      setCareerData(data)
    } catch {
      // Keep current role if offline
    }
  }

  const toggleMilestone = (id) => {
    setCompletedMilestones((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]))
  }

  const handleUpdateSkills = async (roleId, currentSkills) => {
    try {
      const data = await analyzeSkillGapApi(roleId, currentSkills)
      setCareerData(data)
    } catch {
      // Keep current skill gap if offline
    }
  }

  const handleUploadResume = async (file, jd) => {
    const data = await uploadResumeFile(file, jd)
    setResumeData(data)
  }

  const handleAnalyzeResumeText = async (resumeText, jd) => {
    const data = await analyzeResumeTextApi(resumeText, jd)
    setResumeData(data)
  }

  const handleExportResume = async (format) => {
    await exportOptimizedResume(format)
  }

  const handleConfirmResumeSkill = async (skill, confirm) => {
    const data = await confirmResumeSkillApi(skill, confirm, false)
    setResumeData(data)
  }

  const handleRemoveConfirmedSkill = async (skill) => {
    const data = await confirmResumeSkillApi(skill, false, true)
    setResumeData(data)
  }

  const handleFilterSales = async (nextSalesFilters) => {
    setSalesFilters(nextSalesFilters)
    try {
      const data = await fetchSalesAnalytics(nextSalesFilters)
      setSalesAnalytics(data)
    } catch {
      // Keep current analytics if offline
    }
  }

  const handleUploadSales = async (file) => {
    const data = await uploadSalesFile(file)
    setSalesAnalytics(data)
    setSalesFilters({ month: 'all', category: 'all', region: 'all', search: '' })
  }

  const handleResetSample = async () => {
    const data = await resetSalesSample()
    setSalesAnalytics(data)
    setSalesFilters({ month: 'all', category: 'all', region: 'all', search: '' })
  }

  const handleExportSales = async (format) => {
    await exportSalesReport(format, salesFilters)
  }

  const handleFilterChange = async (nextFilters) => {
    setFilters(nextFilters)
    try {
      const res = await searchProducts({
        q: nextFilters.q || '',
        category: nextFilters.category,
        max_price: nextFilters.maxPrice,
        brand: nextFilters.brand,
        min_rating: nextFilters.minRating,
        sort_by: nextFilters.sortBy,
      })
      setProducts(res.products || [])
    } catch {
      // Keep local list if offline
    }
  }

  const toggleCompare = (id) => {
    setSelectedIds((prev) => {
      let next = prev
      if (prev.includes(id)) next = prev.filter((x) => x !== id)
      else if (prev.length < 4) next = [...prev, id]
      if (onContextChange) onContextChange({ selected_product_ids: next })
      return next
    })
  }

  if (!config) return null

  const brands = [...new Set((workspaceData?.products || products).map((p) => p.brand))]
  const filteredProducts = products.filter(
    (p) =>
      (filters.category === 'all' || p.category === filters.category) &&
      p.price <= filters.maxPrice &&
      (filters.brand === 'all' || p.brand === filters.brand) &&
      p.rating >= filters.minRating
  )

  const themeVars = THEME_STYLES[config.theme] || THEME_STYLES.general_clean
  const visible = (config.components || [])
    .filter((c) => c.visible !== false)
    .sort((a, b) => (a.priority || 99) - (b.priority || 99))
  const mainSlots = visible.filter((c) => c.slot === 'primary' || c.slot === 'secondary')
  const sideSlots = visible.filter((c) => c.slot === 'sidebar')

  const handleStepClick = (idx) => {
    setActiveStepIdx(idx)
    const targetComp = visible[idx] || visible[visible.length - 1]
    if (targetComp && typeof document !== 'undefined') {
      const el = document.getElementById(`reg-section-${targetComp.id}`)
      if (el && typeof el.scrollIntoView === 'function') {
        el.scrollIntoView({ behavior: reducedMotion ? 'auto' : 'smooth', block: 'start' })
      }
    }
  }

  return (
    <div
      className={`density-${config.density || 'comfortable'}`}
      style={{
        ...themeVars,
        '--intent-accent': config.accent || '#4F46E5',
        borderRadius: 20,
        padding: 20,
        transition: 'background 0.25s ease, color 0.25s ease',
      }}
    >
      {/* Intent & Workspace Strip */}
      <div className="card" style={{ marginBottom: 14, display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', gap: 10 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, fontSize: '0.84rem' }}>
          <span><strong>Intent:</strong> <code>{config.intent}</code></span>
          <span><strong>Workspace:</strong> {config.selected_workspace}</span>
          <span><strong>Confidence:</strong> {Math.round((config.confidence || 0) * 100)}%</span>
          <span><strong>Source:</strong> {config.source}</span>
          {config.extracted_requirements?.budget && (
            <span><strong>Budget:</strong> ₹{Number(config.extracted_requirements.budget).toLocaleString('en-IN')}</span>
          )}
        </div>
        <span className="badge">
          <Layers size={13} />
          Density: {config.density}
        </span>
      </div>

      {/* Dynamic Navigation Steps */}
      <nav aria-label="Workspace Navigation" className="stepper-bar">
        {(config.navigation || []).map((stepLabel, idx) => (
          <button
            key={stepLabel}
            type="button"
            className={`step-pill ${activeStepIdx === idx ? 'active' : ''}`}
            onClick={() => handleStepClick(idx)}
          >
            <span>{idx + 1}.</span>
            <span>{stepLabel}</span>
          </button>
        ))}
      </nav>

      {/* Explanation Banner */}
      <div className="card" style={{ marginBottom: 16, borderLeft: '4px solid var(--intent-accent)', display: 'flex', flexDirection: 'column', gap: 6 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <Info size={18} color="var(--intent-accent)" />
          <span style={{ fontSize: '0.88rem' }}>{config.explanation}</span>
        </div>
        {workspaceData?.attachments?.length > 0 && (
          <AttachmentPreview attachments={workspaceData.attachments} />
        )}
      </div>

      {/* Registry-Driven Component Layout */}
      <div className="results-layout">
        <div className="slot-stack">
          <AnimatePresence>
            {mainSlots.map((meta) => {
              const Comp = resolveRegistryComponent(meta)
              if (!Comp) return null
              return (
                <motion.div
                  key={meta.id}
                  id={`reg-section-${meta.id}`}
                  layout
                  layoutId={`reg-${meta.id}`}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, scale: 0.96 }}
                  transition={{ duration: reducedMotion ? 0 : 0.2 }}
                >
                  <Comp
                    config={config}
                    onSelectPrompt={onSelectPrompt}
                    filters={filters}
                    onChange={handleFilterChange}
                    brands={brands}
                    products={filteredProducts}
                    selectedIds={selectedIds}
                    onToggleCompare={toggleCompare}
                    recommendations={workspaceData?.recommendations}
                    salesAnalytics={salesAnalytics}
                    salesFilters={salesFilters}
                    onFilterSales={handleFilterSales}
                    onUploadSales={handleUploadSales}
                    onResetSample={handleResetSample}
                    onExportSales={handleExportSales}
                    learningData={learningData}
                    completedLessons={completedLessons}
                    quizStats={quizStats}
                    onSelectTopic={handleSelectTopic}
                    onToggleLesson={toggleLesson}
                    onQuizScore={(correct, total) => setQuizStats({ correct, total })}
                    careerData={careerData}
                    completedMilestones={completedMilestones}
                    onSelectRole={handleSelectRole}
                    onToggleMilestone={toggleMilestone}
                    onUpdateSkills={handleUpdateSkills}
                    resumeData={resumeData}
                    onUploadResume={handleUploadResume}
                    onAnalyzeResumeText={handleAnalyzeResumeText}
                    onExportResume={handleExportResume}
                    onConfirmResumeSkill={handleConfirmResumeSkill}
                    onRemoveConfirmedSkill={handleRemoveConfirmedSkill}
                  />
                </motion.div>
              )
            })}
          </AnimatePresence>
        </div>

        {sideSlots.length > 0 && (
          <div className="slot-stack">
            <AnimatePresence>
              {sideSlots.map((meta) => {
                const Comp = resolveRegistryComponent(meta)
                if (!Comp) return null
                return (
                  <motion.div
                    key={meta.id}
                    id={`reg-section-${meta.id}`}
                    layout
                    layoutId={`reg-${meta.id}`}
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.96 }}
                    transition={{ duration: reducedMotion ? 0 : 0.2 }}
                  >
                    <Comp
                    config={config}
                    onSelectPrompt={onSelectPrompt}
                    filters={filters}
                    onChange={handleFilterChange}
                    brands={brands}
                    products={filteredProducts}
                    selectedIds={selectedIds}
                    onToggleCompare={toggleCompare}
                    recommendations={workspaceData?.recommendations}
                    salesAnalytics={salesAnalytics}
                    salesFilters={salesFilters}
                    onFilterSales={handleFilterSales}
                    onUploadSales={handleUploadSales}
                    onResetSample={handleResetSample}
                    onExportSales={handleExportSales}
                    learningData={learningData}
                    completedLessons={completedLessons}
                    quizStats={quizStats}
                    onSelectTopic={handleSelectTopic}
                    onToggleLesson={toggleLesson}
                    onQuizScore={(correct, total) => setQuizStats({ correct, total })}
                    careerData={careerData}
                    completedMilestones={completedMilestones}
                    onSelectRole={handleSelectRole}
                    onToggleMilestone={toggleMilestone}
                    onUpdateSkills={handleUpdateSkills}
                    resumeData={resumeData}
                    onUploadResume={handleUploadResume}
                    onAnalyzeResumeText={handleAnalyzeResumeText}
                    onExportResume={handleExportResume}
                    onConfirmResumeSkill={handleConfirmResumeSkill}
                    onRemoveConfirmedSkill={handleRemoveConfirmedSkill}
                  />
                  </motion.div>
                )
              })}
            </AnimatePresence>
          </div>
        )}
      </div>

      {/* Phase 7: Workspace Feedback Bar */}
      <div
        className="card"
        style={{
          marginTop: 16,
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 10,
        }}
      >
        <div style={{ fontSize: '0.82rem', fontWeight: 600 }}>
          {feedbackSent
            ? 'Thank you! Your workspace feedback was saved.'
            : 'Was this adapted workspace helpful?'}
        </div>
        {!feedbackSent && (
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 8 }}>
            <input
              aria-label="Optional feedback comment"
              className="input"
              style={{ width: 210, padding: '5px 10px', fontSize: '0.8rem' }}
              placeholder="Optional note..."
              value={feedbackComment}
              onChange={(e) => setFeedbackComment(e.target.value)}
            />
            <button type="button" className="btn btn-secondary" aria-label="Thumbs up" onClick={() => handleFeedback(5)}>
              <ThumbsUp size={14} /> Helpful
            </button>
            <button type="button" className="btn btn-secondary" aria-label="Thumbs down" onClick={() => handleFeedback(1)}>
              <ThumbsDown size={14} /> Needs work
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
