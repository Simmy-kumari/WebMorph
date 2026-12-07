"""Deterministic keyword classifier for WebMorph (AdaptUI) demo mode."""
from typing import Any

from .recipes import RECIPES


def classify_prompt_demo(prompt: str) -> dict[str, Any]:
    """Classify user prompt into one of the 6 intents without external API calls."""
    lower = (prompt or '').lower().strip()

    rules = [
        (
            'investigate_issue',
            ('failed', 'transaction', 'error', 'incident', 'root cause', 'timeout', 'outage', 'debug', 'investigate'),
            0.94,
            'Restructured the dashboard into a 4-step guided incident investigation.',
        ),
        (
            'compare_products',
            ('compare', 'laptop', 'smartphone', 'phone', 'under ', 'budget', 'specs', 'buy'),
            0.93,
            'Loaded product comparison filters, cards, and recommendation scoring.',
        ),
        (
            'analyze_report',
            ('sales', 'report', 'csv', 'revenue', 'analytics', 'kpi', 'monthly', 'trend'),
            0.92,
            'Focused the workspace on revenue KPIs, charts, and CSV analysis.',
        ),
        (
            'learn_topic',
            ('learn', 'python', 'study', 'roadmap', 'tutorial', 'course', 'quiz', 'beginner'),
            0.91,
            'Organized a step-by-step learning roadmap, progress tracker, and quiz.',
        ),
        (
            'manage_tasks',
            ('task', 'todo', 'to-do', 'schedule', 'organize', 'daily', 'priority', 'agenda'),
            0.90,
            'Switched to an actionable task list, schedule view, and progress tracker.',
        ),
        (
            'quick_action',
            ('simple', 'minimal', 'easy', 'quick', 'new to this', 'large text', 'clean'),
            0.90,
            'Reduced clutter to a simplified workspace with essential actions only.',
        ),
    ]

    for intent, keywords, conf, why in rules:
        if any(kw in lower for kw in keywords):
            recipe = RECIPES[intent]
            return {
                'intent': intent,
                'confidence': conf,
                'title': recipe['title'],
                'summary': f'Demo mode (not Gemini): {why}',
                'components': [
                    {'id': cid, 'priority': idx + 1}
                    for idx, cid in enumerate(recipe['required_components'] + recipe['optional_components'])
                ],
                'density': recipe['default_density'],
                'explanation': {
                    'why': f'Demo mode (not Gemini): {why}',
                    'how_it_helps': 'Removes unrelated dashboard widgets and surfaces only tools for your goal.',
                },
                'follow_up_question': None,
                'source': 'demo',
            }

    # Unknown or vague prompt -> confidence < 0.5 -> return follow_up_question
    return {
        'intent': 'quick_action',
        'confidence': 0.35,
        'title': 'Clarify Your Goal',
        'summary': 'Demo mode (not Gemini): Need a quick clarification to tailor your workspace.',
        'components': [{'id': 'quick_actions', 'priority': 1}, {'id': 'summary_panel', 'priority': 2}],
        'density': 'spacious',
        'explanation': {
            'why': 'Demo mode (not Gemini): Your request was broad, so AdaptUI kept a clean starter view.',
            'how_it_helps': 'Pick one of the suggested options below to morph the workspace.',
        },
        'follow_up_question': {
            'question': 'What would you like to accomplish right now?',
            'options': [
                "Investigate today's failed transactions",
                'Compare laptops under 60000 for programming',
                'Prepare a monthly sales report',
            ],
        },
        'source': 'demo',
    }
