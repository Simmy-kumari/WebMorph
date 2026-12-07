import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { Pin } from 'lucide-react'
import { resolveComponent } from './registry'

export function PlanRenderer({
  plan,
  data,
  viewport,
  pinnedComponents = [],
  onTogglePin,
  onUploadCsv,
  csvError,
  onTriggerPrompt,
}) {
  const workflow = plan?.workflow || []
  const [activeStepId, setActiveStepId] = useState(workflow[0]?.id || null)

  const filterInit = data?.filter_bar
  const [compareFilters, setCompareFilters] = useState(() => ({
    maxPrice: filterInit?.initial_budget || 70000,
    brand: 'all',
    minRam: 8,
    useCase: filterInit?.initial_use_case || 'all',
    sortBy: 'price_asc',
  }))
  const [selectedCompareIds, setSelectedCompareIds] = useState([])

  useEffect(() => {
    setActiveStepId(plan?.workflow?.[0]?.id || null)
    if (data?.filter_bar) {
      setCompareFilters({
        maxPrice: data.filter_bar.initial_budget || 70000,
        brand: 'all',
        minRam: 8,
        useCase: data.filter_bar.initial_use_case || 'all',
        sortBy: 'price_asc',
      })
      setSelectedCompareIds([])
    }
  }, [plan?.intent, data?.filter_bar])

  if (!plan) return null

  const toggleCompare = (id) => {
    setSelectedCompareIds((prev) => {
      if (prev.includes(id)) return prev.filter((x) => x !== id)
      if (prev.length >= 3) return prev
      return [...prev, id]
    })
  }

  const components = [...(plan.components || [])].sort((a, b) => a.priority - b.priority)
  const mainItems = components.filter((c) => c.slot === 'primary' || c.slot === 'secondary')
  const sidebarItems = components.filter((c) => c.slot === 'sidebar')

  const activeStep = workflow.find((s) => s.id === activeStepId) || workflow[0]
  const highlightedIds = new Set(activeStep?.component_ids || [])
  const allProducts = data?.product_cards?.products || []

  const renderCard = (comp) => {
    const Component = resolveComponent(comp.id)
    if (!Component) return null
    const isHighlighted = highlightedIds.has(comp.id)
    const isPinned = pinnedComponents.includes(comp.id)
    return (
      <motion.div
        key={comp.id}
        layout
        layoutId={`card-${comp.id}`}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.96 }}
        transition={{ duration: 0.25 }}
        style={{
          position: 'relative',
          outline: isHighlighted ? '2px solid var(--intent-accent)' : 'none',
          borderRadius: 18,
        }}
      >
        {onTogglePin && (
          <div
            style={{
              position: 'absolute',
              top: 10,
              right: 10,
              zIndex: 5,
              display: 'flex',
              gap: 6,
              alignItems: 'center',
            }}
          >
            <span
              style={{
                fontSize: '0.68rem',
                fontWeight: 700,
                padding: '3px 7px',
                borderRadius: 7,
                background: '#F4F1EA',
                border: '1px solid var(--border-color)',
                color: '#52525B',
              }}
            >
              P{comp.priority} • {comp.slot === 'primary' ? 'Large' : comp.slot === 'sidebar' ? 'Small' : 'Medium'}
            </span>
            <button
              type="button"
              onClick={() => onTogglePin(comp.id)}
              aria-label={isPinned ? `Unpin ${comp.id}` : `Pin ${comp.id}`}
              title={isPinned ? 'Unpin component' : 'Pin component across adaptations'}
              style={{
                border: '1px solid var(--border-color)',
                background: isPinned ? 'var(--intent-accent)' : '#FFFFFF',
                color: isPinned ? '#FFFFFF' : '#71717A',
                borderRadius: 8,
                padding: '4px 6px',
                cursor: 'pointer',
                display: 'inline-flex',
                alignItems: 'center',
                gap: 4,
                fontSize: '0.7rem',
              }}
            >
              <Pin size={12} />
              {isPinned ? 'Pinned' : ''}
            </button>
          </div>
        )}
        <Component
          data={data?.[comp.id]}
          plan={plan}
          filters={compareFilters}
          onChangeFilters={setCompareFilters}
          selectedIds={selectedCompareIds}
          products={allProducts}
          onToggleCompare={toggleCompare}
          onClearCompare={() => setSelectedCompareIds([])}
          onUploadCsv={onUploadCsv}
          csvError={csvError}
          onTriggerPrompt={onTriggerPrompt}
        />
      </motion.div>
    )
  }

  const stepper = workflow.length > 0 && (
    <nav
      aria-label="Workflow Steps"
      className={`stepper-bar ${viewport === 'mobile' ? 'mobile-bottom' : ''}`}
    >
      {workflow.map((step, idx) => {
        const isActive = step.id === activeStep?.id
        return (
          <button
            key={step.id}
            type="button"
            onClick={() => setActiveStepId(step.id)}
            className={`step-pill ${isActive ? 'active' : ''}`}
          >
            <span>{idx + 1}.</span>
            <span>{step.label}</span>
          </button>
        )
      })}
    </nav>
  )

  return (
    <div>
      {viewport !== 'mobile' && stepper}

      <div className="results-layout">
        <div className="slot-stack">
          <AnimatePresence>{mainItems.map(renderCard)}</AnimatePresence>
        </div>

        {sidebarItems.length > 0 && (
          <div className="slot-stack">
            <AnimatePresence>{sidebarItems.map(renderCard)}</AnimatePresence>
          </div>
        )}
      </div>

      {viewport === 'mobile' && <div style={{ marginTop: 16 }}>{stepper}</div>}
    </div>
  )
}
