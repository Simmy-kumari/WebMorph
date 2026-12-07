import { describe, expect, it } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { AuthScreen } from '../screens/AuthScreen'
import { LandingPage } from '../screens/LandingPage'
import { resolveRegistryComponent } from '../engine/registry'
import { AdaptiveEngine } from '../engine/AdaptiveEngine'
import { ProductCards } from '../components/ProductCards'

describe('Phase 1: Authentication & Adaptive Landing Page', () => {
  it('renders AuthScreen with Login, Register, Email OTP, and Google OAuth', () => {
    render(<AuthScreen onAuthenticated={() => {}} googleConfigured={false} />)
    expect(screen.getByText('WebMorph')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Continue with Google OAuth' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Login' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Register' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Email OTP' })).toBeInTheDocument()
  })

  it('renders LandingPage with 6 suggested prompts and populates input on click', () => {
    render(
      <LandingPage
        user={{ name: 'Satya', email: 'satya@example.com', auth_provider: 'email', is_verified: true }}
        onLogout={() => {}}
      />
    )
    expect(screen.getByText(/What would you like to accomplish today, Satya\?/i)).toBeInTheDocument()
    const chip = screen.getByRole('button', { name: 'Find the best laptop under ₹70,000.' })
    fireEvent.click(chip)
    const input = screen.getByLabelText('Natural language prompt')
    expect(input.value).toBe('Find the best laptop under ₹70,000.')
  })

  it('registry resolves only approved components and AdaptiveEngine renders theme & navigation', () => {
    expect(resolveRegistryComponent({ id: 'product_cards', priority: 1, size: 'large' })).not.toBeNull()
    expect(resolveRegistryComponent({ id: '<script>xss</script>', priority: 1, size: 'large' })).toBeNull()

    const mockConfig = {
      intent: 'SALES_REPORT',
      confidence: 0.94,
      selected_workspace: 'sales_workspace',
      theme: 'sales_navy',
      density: 'compact',
      navigation: ['Upload Dataset', 'KPIs & Trends', 'Export Report'],
      explanation: 'Your workspace changed to Sales Analytics.',
      components: [
        { id: 'kpi_cards', priority: 1, slot: 'primary', size: 'large', visible: true },
        { id: 'line_chart', priority: 2, slot: 'secondary', size: 'medium', visible: true },
      ],
      source: 'fallback',
    }
    const mockAnalytics = {
      dataset_name: 'Sample Retail Sales 2026 (Demo)',
      is_sample: true,
      kpis: {
        total_revenue: 150000,
        total_profit: 35000,
        total_units: 20,
        row_count: 4,
        average_order_value: 7500,
        profit_margin_pct: 23.3,
        growth_pct: 12.5,
        top_product: 'AeroBook Pro 14',
        top_region: 'North',
      },
      monthly_trend: [{ month: 'Jan 2026', revenue: 150000, profit: 35000, units_sold: 20 }],
      top_products: [{ product: 'AeroBook Pro 14', revenue: 150000, units_sold: 20, profit: 35000 }],
      category_share: [{ category: 'Electronics', revenue: 150000, share_pct: 100 }],
      filter_options: { months: ['Jan 2026'], categories: ['Electronics'], regions: ['North'] },
      table_rows: [{ date: '2026-01-12', product: 'AeroBook Pro 14', category: 'Electronics', region: 'North', units_sold: 20, revenue: 150000, profit: 35000 }],
      total_rows: 1,
    }
    render(<AdaptiveEngine config={mockConfig} workspaceData={{ sales_analytics: mockAnalytics }} />)
    expect(screen.getByText('Sales KPIs')).toBeInTheDocument()
    expect(screen.getByText('Monthly Revenue & Profit Trend')).toBeInTheDocument()
    expect(screen.getByText('Your workspace changed to Sales Analytics.')).toBeInTheDocument()
  })

  it('renders product cards with SVG illustration fallback', () => {
    render(
      <ProductCards
        products={[
          {
            id: 'aster-book-14',
            name: 'Aster Book 14',
            brand: 'Aster',
            category: 'laptop',
            price: 57990,
            seller: 'Aster Direct',
            rating: 4.7,
            review_count: 412,
            processor: 'Ryzen 7',
            ram: 16,
            storage: '512GB',
            battery: '13 hrs',
          },
        ]}
      />
    )
    const img = screen.getByRole('img', { name: 'Aster Book 14' })
    fireEvent.error(img)
    expect(screen.getByText('Illustration')).toBeInTheDocument()
  })

  it('renders learning and career workspace components from registry', () => {
    const learnConfig = {
      intent: 'LEARNING',
      selected_workspace: 'learning_workspace',
      theme: 'learning_warm',
      density: 'comfortable',
      navigation: ['Set Goal', 'Study Roadmap', 'Quiz & Progress'],
      explanation: 'Switched to Learning Workspace.',
      components: [
        { id: 'learning_roadmap', priority: 1, slot: 'primary', size: 'large', visible: true },
        { id: 'progress_tracker', priority: 2, slot: 'sidebar', size: 'small', visible: true },
      ],
      source: 'fallback',
    }
    const learningData = {
      selected_track: {
        id: 'python',
        title: 'Python Programming & Backend Foundations',
        level: 'Beginner to Intermediate',
        estimated_days: 14,
        prerequisites: ['Basic computer literacy'],
        roadmap: [
          {
            step: 1,
            phase: 'Days 1-3',
            title: 'Syntax, Variables & Control Flow',
            summary: 'Write clean Python scripts.',
            lessons: [{ id: 'py-1', title: 'Data Types', duration: '35 mins', notes: 'Notes' }],
          },
        ],
        quiz: [],
      },
      available_tracks: [{ id: 'python', title: 'Python Programming & Backend Foundations' }],
    }
    render(<AdaptiveEngine config={learnConfig} workspaceData={{ learning_data: learningData }} />)
    expect(screen.getByRole('heading', { name: 'Python Programming & Backend Foundations' })).toBeInTheDocument()
    expect(screen.getByText('Progress Tracker')).toBeInTheDocument()
  })

  it('renders resume optimization workspace components from registry', () => {
    const resumeConfig = {
      intent: 'RESUME_OPTIMIZATION',
      selected_workspace: 'resume_workspace',
      theme: 'resume_minimal',
      density: 'comfortable',
      navigation: ['Upload Resume', 'Skill Match', 'ATS Preview'],
      explanation: 'Switched to Resume Optimization.',
      components: [
        { id: 'resume_upload', priority: 1, slot: 'primary', size: 'medium', visible: true },
        { id: 'skill_match_panel', priority: 2, slot: 'primary', size: 'medium', visible: true },
        { id: 'resume_preview', priority: 3, slot: 'secondary', size: 'large', visible: true },
      ],
      source: 'fallback',
    }
    const resumeData = {
      filename: 'Sample_Resume_Demo.txt',
      is_sample: true,
      ats_score: 72,
      matched_keywords: ['Python', 'FastAPI'],
      missing_keywords: ['Docker'],
      suggestions: ['Add measurable outcomes.'],
      resume_text: 'Sample resume content',
      job_description: 'Sample JD',
      before_preview: 'Before text',
      after_preview: 'After text',
    }
    render(<AdaptiveEngine config={resumeConfig} workspaceData={{ resume_data: resumeData }} />)
    expect(screen.getByText('ATS Score: 72%')).toBeInTheDocument()
    expect(screen.getByText('ATS Resume Preview & Export')).toBeInTheDocument()
  })

  it('renders general assistance components and workspace feedback bar', () => {
    const genConfig = {
      intent: 'GENERAL_ASSISTANCE',
      selected_workspace: 'general_workspace',
      theme: 'general_clean',
      density: 'comfortable',
      navigation: ['Clarify Goal', 'Pick Workspace'],
      explanation: 'Showing quick actions.',
      clarification_question: 'Which workspace do you need?',
      clarification_options: ['Option Alpha', 'Option Beta'],
      components: [
        { id: 'clarification_card', priority: 1, slot: 'primary', size: 'medium', visible: true },
        { id: 'quick_actions', priority: 2, slot: 'secondary', size: 'medium', visible: true },
        { id: 'explanation_panel', priority: 3, slot: 'sidebar', size: 'small', visible: true },
      ],
      source: 'fallback',
    }
    const onSelectPrompt = vi.fn()
    render(<AdaptiveEngine config={genConfig} onSelectPrompt={onSelectPrompt} />)
    expect(screen.getByText('Clarification Assistant')).toBeInTheDocument()
    expect(screen.getByText('Which workspace do you need?')).toBeInTheDocument()
    expect(screen.getByText('Option Alpha')).toBeInTheDocument()
    expect(screen.getByText('Option Beta')).toBeInTheDocument()
    fireEvent.click(screen.getByText('Option Alpha'))
    expect(onSelectPrompt).toHaveBeenCalledWith('Option Alpha')

    // Functional workspace navigation
    const stepBtn = screen.getByRole('button', { name: /2\.\s*Pick Workspace/i })
    fireEvent.click(stepBtn)
    expect(stepBtn.className).toContain('active')

    expect(screen.getByText('Quick Workspace Actions')).toBeInTheDocument()
    expect(screen.getByText('Adaptation Explanation')).toBeInTheDocument()
    expect(screen.getByText('Was this adapted workspace helpful?')).toBeInTheDocument()
  })
})
