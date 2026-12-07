import { createElement } from 'react'
import { BarChartCard } from '../components/BarChartCard'
import { CareerRoadmap } from '../components/CareerRoadmap'
import { ClarificationCard } from '../components/ClarificationCard'
import { ComparisonTable } from '../components/ComparisonTable'
import { DataTable } from '../components/DataTable'
import { ExplanationPanel } from '../components/ExplanationPanel'
import { KpiCards } from '../components/KpiCards'
import { LearningRoadmap } from '../components/LearningRoadmap'
import { LessonCards } from '../components/LessonCards'
import { LineChartCard } from '../components/LineChartCard'
import { PieChartCard } from '../components/PieChartCard'
import { ProductCards } from '../components/ProductCards'
import { ProgressTracker } from '../components/ProgressTracker'
import { QuickActions } from '../components/QuickActions'
import { QuizCard } from '../components/QuizCard'
import { RecommendationCard } from '../components/RecommendationCard'
import { RegistryCard } from '../components/RegistryCard'
import { ResumePreview } from '../components/ResumePreview'
import { ResumeUpload } from '../components/ResumeUpload'
import { SearchFilters } from '../components/SearchFilters'
import { SkillGapPanel } from '../components/SkillGapPanel'
import { SkillMatchPanel } from '../components/SkillMatchPanel'
import { UploadPanel } from '../components/UploadPanel'

export const ALLOWED_COMPONENTS = [
  'search_filters',
  'product_cards',
  'comparison_table',
  'recommendation_card',
  'kpi_cards',
  'bar_chart',
  'line_chart',
  'pie_chart',
  'data_table',
  'upload_panel',
  'learning_roadmap',
  'lesson_cards',
  'quiz_card',
  'progress_tracker',
  'career_roadmap',
  'skill_gap_panel',
  'resume_upload',
  'skill_match_panel',
  'resume_preview',
  'clarification_card',
  'quick_actions',
  'explanation_panel',
]

const COMPONENT_LABELS = {
  search_filters: { title: 'Product Search Filters', desc: 'Price, brand, rating & use-case filters (Phase 3)' },
  product_cards: { title: 'Product Catalogue Cards', desc: 'Product images, specs, ratings & prices (Phase 3)' },
  comparison_table: { title: 'Side-by-Side Comparison', desc: 'Compare 2–4 products across key specs (Phase 3)' },
  recommendation_card: { title: 'Best Match Recommendations', desc: 'Best overall, budget & performance picks (Phase 3)' },
  kpi_cards: { title: 'Sales KPI Cards', desc: 'Revenue, orders, AOV & growth metrics (Phase 4)' },
  bar_chart: { title: 'Top Products Bar Chart', desc: 'Best-selling products visualization (Phase 4)' },
  line_chart: { title: 'Monthly Trend Line Chart', desc: 'Time-series revenue & trend chart (Phase 4)' },
  pie_chart: { title: 'Category Share Pie Chart', desc: 'Category & regional breakdown (Phase 4)' },
  data_table: { title: 'Dataset Table', desc: 'Filterable & sortable data table (Phase 4)' },
  upload_panel: { title: 'CSV / Excel Upload Panel', desc: 'Upload sales datasets for Pandas analysis (Phase 4)' },
  learning_roadmap: { title: 'Personalised Study Roadmap', desc: 'Daily/weekly lessons & prerequisites (Phase 5)' },
  lesson_cards: { title: 'Interactive Lesson Cards', desc: 'Notes, examples & official docs links (Phase 5)' },
  quiz_card: { title: 'Practice Quiz', desc: 'Adaptive knowledge check & feedback (Phase 5)' },
  progress_tracker: { title: 'Progress Tracker', desc: 'Track completed milestones & mastery (Phase 5)' },
  career_roadmap: { title: 'Career Guidance Roadmap', desc: 'Target role skills, projects & prep (Phase 5)' },
  skill_gap_panel: { title: 'Skill-Gap Analysis', desc: 'Compare current skills vs target role (Phase 5)' },
  resume_upload: { title: 'PDF / DOCX Resume Upload', desc: 'Upload resume & job description (Phase 6)' },
  skill_match_panel: { title: 'Keyword & Skill Matching', desc: 'Matched vs missing job keywords (Phase 6)' },
  resume_preview: { title: 'ATS Resume Preview & Export', desc: 'Before/after rewrite & PDF/DOCX export (Phase 6)' },
  clarification_card: { title: 'Clarification Assistant', desc: 'Asks a clarifying question when confidence is low' },
  quick_actions: { title: 'Quick Workspace Actions', desc: 'One-click shortcuts to jump into a workspace' },
  explanation_panel: { title: 'Adaptation Explanation', desc: 'Explains why the UI reconfigured' },
}

const REAL_COMPONENTS = {
  search_filters: SearchFilters,
  product_cards: ProductCards,
  comparison_table: ComparisonTable,
  recommendation_card: RecommendationCard,
  kpi_cards: KpiCards,
  bar_chart: BarChartCard,
  line_chart: LineChartCard,
  pie_chart: PieChartCard,
  data_table: DataTable,
  upload_panel: UploadPanel,
  learning_roadmap: LearningRoadmap,
  lesson_cards: LessonCards,
  quiz_card: QuizCard,
  progress_tracker: ProgressTracker,
  career_roadmap: CareerRoadmap,
  skill_gap_panel: SkillGapPanel,
  resume_upload: ResumeUpload,
  skill_match_panel: SkillMatchPanel,
  resume_preview: ResumePreview,
  clarification_card: ClarificationCard,
  quick_actions: QuickActions,
  explanation_panel: ExplanationPanel,
}

export function resolveRegistryComponent(componentMeta) {
  if (!componentMeta || !ALLOWED_COMPONENTS.includes(componentMeta.id)) {
    return null
  }
  const RealComp = REAL_COMPONENTS[componentMeta.id]
  if (RealComp) {
    return RealComp
  }
  const info = COMPONENT_LABELS[componentMeta.id] || { title: componentMeta.id, desc: '' }
  return function ApprovedComponent(props) {
    return createElement(RegistryCard, { componentMeta, info, ...props })
  }
}
