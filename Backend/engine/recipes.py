"""Per-intent UI recipes defining workflow steps, required/optional components, and A/B variants."""

RECIPES = {
    'investigate_issue': {
        'title': 'Failed Transactions Investigation',
        'accent': '#DC2626',
        'default_density': 'compact',
        'default_controls': ['mark_resolved', 'export_incident', 'refresh_data'],
        'workflow': [
            {
                'id': 'failed_transactions',
                'label': 'Failed Transactions',
                'component_ids': ['status_banner', 'kpi_cards', 'data_table'],
            },
            {
                'id': 'root_cause',
                'label': 'Root Cause',
                'component_ids': ['root_cause_panel', 'bar_chart'],
            },
            {
                'id': 'related_events',
                'label': 'Related Events',
                'component_ids': ['related_events_list', 'timeline'],
            },
            {
                'id': 'resolution',
                'label': 'Resolution',
                'component_ids': ['resolution_checklist'],
            },
        ],
        'required_components': [
            'status_banner',
            'data_table',
            'root_cause_panel',
            'related_events_list',
            'resolution_checklist',
        ],
        'optional_components': ['kpi_cards', 'bar_chart', 'timeline'],
        'variants': {
            'A': {
                'primary': 'data_table',
                'density': 'compact',
                'optional': ['kpi_cards', 'bar_chart', 'timeline'],
            },
            'B': {
                'primary': 'root_cause_panel',
                'density': 'comfortable',
                'optional': ['kpi_cards'],
            },
        },
    },
    'compare_products': {
        'title': 'Product Comparison Workspace',
        'accent': '#4F46E5',
        'default_density': 'comfortable',
        'default_controls': ['clear_compare', 'reset_filters'],
        'workflow': [
            {
                'id': 'filter_browse',
                'label': 'Filter & Browse',
                'component_ids': ['filter_bar', 'product_cards'],
            },
            {
                'id': 'select_compare',
                'label': 'Select & Compare',
                'component_ids': ['compare_tray', 'comparison_table'],
            },
            {
                'id': 'recommendations',
                'label': 'Recommendations',
                'component_ids': ['recommendation_card', 'pros_cons'],
            },
        ],
        'required_components': [
            'filter_bar',
            'product_cards',
            'compare_tray',
            'comparison_table',
            'recommendation_card',
        ],
        'optional_components': ['pros_cons', 'summary_panel'],
        'variants': {
            'A': {
                'primary': 'product_cards',
                'density': 'comfortable',
                'optional': ['pros_cons'],
            },
            'B': {
                'primary': 'comparison_table',
                'density': 'compact',
                'optional': [],
            },
        },
    },
    'analyze_report': {
        'title': 'Sales Analytics & Report',
        'accent': '#7C3AED',
        'default_density': 'comfortable',
        'default_controls': ['upload_csv', 'export_report'],
        'workflow': [
            {
                'id': 'upload_kpis',
                'label': 'KPI Overview',
                'component_ids': ['kpi_cards', 'status_banner'],
            },
            {
                'id': 'trends_breakdown',
                'label': 'Trends & Breakdown',
                'component_ids': ['line_chart', 'bar_chart', 'pie_chart'],
            },
            {
                'id': 'summary',
                'label': 'Summary & Export',
                'component_ids': ['summary_panel', 'data_table'],
            },
        ],
        'required_components': [
            'kpi_cards',
            'line_chart',
            'bar_chart',
            'summary_panel',
        ],
        'optional_components': ['pie_chart', 'data_table', 'status_banner'],
        'variants': {
            'A': {
                'primary': 'line_chart',
                'density': 'comfortable',
                'optional': ['pie_chart', 'data_table'],
            },
            'B': {
                'primary': 'kpi_cards',
                'density': 'compact',
                'optional': ['summary_panel'],
            },
        },
    },
    'learn_topic': {
        'title': 'Guided Learning Workspace',
        'accent': '#059669',
        'default_density': 'comfortable',
        'default_controls': ['reset_progress', 'save_notes'],
        'workflow': [
            {
                'id': 'roadmap',
                'label': 'Learning Roadmap',
                'component_ids': ['learning_roadmap', 'progress_tracker'],
            },
            {
                'id': 'practice',
                'label': 'Practice Quiz',
                'component_ids': ['quiz_card'],
            },
            {
                'id': 'notes',
                'label': 'Study Notes',
                'component_ids': ['notes_panel', 'summary_panel'],
            },
        ],
        'required_components': [
            'learning_roadmap',
            'progress_tracker',
            'quiz_card',
        ],
        'optional_components': ['notes_panel', 'summary_panel'],
        'variants': {
            'A': {
                'primary': 'learning_roadmap',
                'density': 'comfortable',
                'optional': ['notes_panel', 'summary_panel'],
            },
            'B': {
                'primary': 'quiz_card',
                'density': 'spacious',
                'optional': ['notes_panel'],
            },
        },
    },
    'manage_tasks': {
        'title': 'Daily Task Organizer',
        'accent': '#D97706',
        'default_density': 'compact',
        'default_controls': ['add_task', 'clear_completed'],
        'workflow': [
            {
                'id': 'tasks',
                'label': 'Task List',
                'component_ids': ['task_list', 'progress_tracker'],
            },
            {
                'id': 'schedule',
                'label': 'Day Schedule',
                'component_ids': ['schedule_view'],
            },
            {
                'id': 'summary',
                'label': 'Daily Summary',
                'component_ids': ['summary_panel', 'quick_actions'],
            },
        ],
        'required_components': [
            'task_list',
            'progress_tracker',
            'schedule_view',
        ],
        'optional_components': ['summary_panel', 'quick_actions'],
        'variants': {
            'A': {
                'primary': 'task_list',
                'density': 'compact',
                'optional': ['summary_panel', 'quick_actions'],
            },
            'B': {
                'primary': 'schedule_view',
                'density': 'comfortable',
                'optional': ['quick_actions'],
            },
        },
    },
    'quick_action': {
        'title': 'Simplified Quick Workspace',
        'accent': '#0284C7',
        'default_density': 'spacious',
        'default_controls': ['large_controls', 'back_to_dashboard'],
        'workflow': [
            {
                'id': 'actions',
                'label': 'Essential Actions',
                'component_ids': ['status_banner', 'quick_actions'],
            },
            {
                'id': 'summary',
                'label': 'Summary',
                'component_ids': ['summary_panel'],
            },
        ],
        'required_components': [
            'quick_actions',
            'summary_panel',
        ],
        'optional_components': ['status_banner'],
        'variants': {
            'A': {
                'primary': 'quick_actions',
                'density': 'spacious',
                'optional': ['status_banner'],
            },
            'B': {
                'primary': 'summary_panel',
                'density': 'spacious',
                'optional': [],
            },
        },
    },
}
