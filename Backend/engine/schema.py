"""Single source of truth for the WebMorph (AdaptUI) UI Plan schema and allowlists."""

INTENTS = (
    'investigate_issue',
    'compare_products',
    'analyze_report',
    'learn_topic',
    'manage_tasks',
    'quick_action',
)

SLOTS = ('primary', 'secondary', 'sidebar', 'collapsed')
DENSITIES = ('compact', 'comfortable', 'spacious')
VARIANTS = ('A', 'B')
SOURCES = ('gemini', 'demo')

ALLOWED_COMPONENTS = (
    'default_dashboard_widgets',
    'kpi_cards',
    'data_table',
    'line_chart',
    'bar_chart',
    'pie_chart',
    'timeline',
    'root_cause_panel',
    'related_events_list',
    'resolution_checklist',
    'status_banner',
    'filter_bar',
    'comparison_table',
    'product_cards',
    'compare_tray',
    'recommendation_card',
    'pros_cons',
    'learning_roadmap',
    'progress_tracker',
    'quiz_card',
    'task_list',
    'schedule_view',
    'notes_panel',
    'summary_panel',
    'quick_actions',
    'explanation_panel',
    'feedback_card',
    'history_panel',
)

MAX_VISIBLE_COMPONENTS = 8
MAX_SUMMARY_WORDS = 25
MIN_CONFIDENCE_FOR_DIRECT_PLAN = 0.5
