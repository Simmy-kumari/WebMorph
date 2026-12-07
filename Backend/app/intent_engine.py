"""AI Intent Detection & Adaptive UI Engine configuration builder (FastAPI)."""
import json
import logging
import re
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from .config import GEMINI_API_KEY, GEMINI_MODEL

logger = logging.getLogger(__name__)

ALLOWED_INTENTS = (
    'PRODUCT_SEARCH',
    'PRODUCT_COMPARISON',
    'SALES_REPORT',
    'LEARNING',
    'CAREER_GUIDANCE',
    'RESUME_OPTIMIZATION',
    'GENERAL_ASSISTANCE',
)

ALLOWED_WORKSPACES = (
    'product_workspace',
    'sales_workspace',
    'learning_workspace',
    'career_workspace',
    'resume_workspace',
    'general_workspace',
)

ALLOWED_COMPONENTS = (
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
)

WORKSPACE_RECIPES: dict[str, dict[str, Any]] = {
    'PRODUCT_SEARCH': {
        'workspace': 'product_workspace',
        'theme': 'product_light',
        'accent': '#4F46E5',
        'density': 'comfortable',
        'components': ['search_filters', 'product_cards', 'recommendation_card', 'comparison_table'],
        'navigation': ['Search & Filter', 'Browse Products', 'Compare & Pick'],
        'data_sources': ['product_catalogue'],
        'next_actions': ['Filter by budget', 'Select 2-4 products to compare'],
    },
    'PRODUCT_COMPARISON': {
        'workspace': 'product_workspace',
        'theme': 'product_light',
        'accent': '#2563EB',
        'density': 'comfortable',
        'components': ['comparison_table', 'recommendation_card', 'product_cards', 'search_filters'],
        'navigation': ['Select Products', 'Compare Specs', 'Best Match'],
        'data_sources': ['product_catalogue'],
        'next_actions': ['Compare 2-4 items', 'Inspect pros and cons'],
    },
    'SALES_REPORT': {
        'workspace': 'sales_workspace',
        'theme': 'sales_navy',
        'accent': '#06B6D4',
        'density': 'compact',
        'components': ['kpi_cards', 'line_chart', 'bar_chart', 'pie_chart', 'data_table', 'upload_panel'],
        'navigation': ['Upload Dataset', 'KPIs & Trends', 'Export Report'],
        'data_sources': ['sales_dataset'],
        'next_actions': ['Upload CSV or Excel', 'Filter by month or product'],
    },
    'LEARNING': {
        'workspace': 'learning_workspace',
        'theme': 'learning_warm',
        'accent': '#0D9488',
        'density': 'comfortable',
        'components': ['learning_roadmap', 'lesson_cards', 'quiz_card', 'progress_tracker'],
        'navigation': ['Set Goal', 'Study Roadmap', 'Quiz & Progress'],
        'data_sources': ['learning_curriculum'],
        'next_actions': ['Mark lesson complete', 'Take practice quiz'],
    },
    'CAREER_GUIDANCE': {
        'workspace': 'career_workspace',
        'theme': 'career_pro',
        'accent': '#6366F1',
        'density': 'comfortable',
        'components': ['career_roadmap', 'skill_gap_panel', 'progress_tracker'],
        'navigation': ['Target Role', 'Skill Gap', 'Action Roadmap'],
        'data_sources': ['career_profiles'],
        'next_actions': ['Select career role', 'Review required skills'],
    },
    'RESUME_OPTIMIZATION': {
        'workspace': 'resume_workspace',
        'theme': 'resume_minimal',
        'accent': '#059669',
        'density': 'comfortable',
        'components': ['resume_upload', 'skill_match_panel', 'resume_preview'],
        'navigation': ['Upload Resume', 'Skill Match', 'ATS Preview & Export'],
        'data_sources': ['resume_parser'],
        'next_actions': ['Upload PDF/DOCX', 'Paste job description'],
    },
    'GENERAL_ASSISTANCE': {
        'workspace': 'general_workspace',
        'theme': 'general_clean',
        'accent': '#4F46E5',
        'density': 'spacious',
        'components': ['clarification_card', 'quick_actions'],
        'navigation': ['Clarify Goal', 'Launch Workspace'],
        'data_sources': [],
        'next_actions': ['Choose a workspace or refine your request'],
    },
}


class GeminiIntentOutput(BaseModel):
    intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    user_goal: str
    budget: int | None = None
    skill_level: str | None = None
    approved_components: list[str]
    explanation: str
    clarification_question: str | None = None


def _extract_budget(prompt: str) -> int | None:
    match = re.search(r'(?:under|below|max|₹|rs\.?)\s*([\d,]+)', prompt, re.IGNORECASE)
    if match:
        return int(match.group(1).replace(',', ''))
    return None


def _detect_urgency(prompt: str) -> str:
    lower = (prompt or '').lower()
    urgent_terms = ('urgent', 'asap', 'immediately', 'critical', 'emergency', 'today', 'deadline', 'right now')
    return 'high' if any(t in lower for t in urgent_terms) else 'normal'


def _classify_fallback(prompt: str) -> dict[str, Any]:
    lower = (prompt or '').lower().strip()
    budget = _extract_budget(prompt)

    if any(w in lower for w in ('compare', 'vs', 'versus')):
        return {
            'intent': 'PRODUCT_COMPARISON',
            'confidence': 0.93,
            'user_goal': prompt,
            'budget': budget,
            'skill_level': None,
            'approved_components': WORKSPACE_RECIPES['PRODUCT_COMPARISON']['components'],
            'explanation': 'Your workspace changed to Product Comparison because you asked to compare products.',
            'clarification_question': None,
            'source': 'fallback',
        }
    if any(w in lower for w in ('laptop', 'smartphone', 'phone', 'buy', 'best ', 'find ')):
        return {
            'intent': 'PRODUCT_SEARCH',
            'confidence': 0.92,
            'user_goal': prompt,
            'budget': budget,
            'skill_level': None,
            'approved_components': WORKSPACE_RECIPES['PRODUCT_SEARCH']['components'],
            'explanation': 'Your workspace changed to Product Search because you are looking for products.',
            'clarification_question': None,
            'source': 'fallback',
        }
    if any(w in lower for w in ('sales', 'report', 'csv', 'excel', 'analytics', 'revenue', 'profit')):
        return {
            'intent': 'SALES_REPORT',
            'confidence': 0.94,
            'user_goal': prompt,
            'budget': None,
            'skill_level': None,
            'approved_components': WORKSPACE_RECIPES['SALES_REPORT']['components'],
            'explanation': 'Your workspace changed to Sales Analytics because you asked to analyse a report.',
            'clarification_question': None,
            'source': 'fallback',
        }
    if any(w in lower for w in ('career', 'become a', 'become an', 'data analyst', 'developer role', 'interview', 'job role')):
        return {
            'intent': 'CAREER_GUIDANCE',
            'confidence': 0.91,
            'user_goal': prompt,
            'budget': None,
            'skill_level': None,
            'approved_components': WORKSPACE_RECIPES['CAREER_GUIDANCE']['components'],
            'explanation': 'Your workspace changed to Career Guidance to map skills and projects for your target role.',
            'clarification_question': None,
            'source': 'fallback',
        }
    if any(w in lower for w in ('learn', 'teach', 'python', 'study', 'course', 'days', 'roadmap')):
        return {
            'intent': 'LEARNING',
            'confidence': 0.92,
            'user_goal': prompt,
            'budget': None,
            'skill_level': 'beginner' if 'beginner' in lower else None,
            'approved_components': WORKSPACE_RECIPES['LEARNING']['components'],
            'explanation': 'Your workspace changed to Learning Studio because you want to master a skill.',
            'clarification_question': None,
            'source': 'fallback',
        }
    if any(w in lower for w in ('resume', 'cv', 'ats', 'job description')):
        return {
            'intent': 'RESUME_OPTIMIZATION',
            'confidence': 0.93,
            'user_goal': prompt,
            'budget': None,
            'skill_level': None,
            'approved_components': WORKSPACE_RECIPES['RESUME_OPTIMIZATION']['components'],
            'explanation': 'Your workspace changed to Resume Optimization to match your resume against job keywords.',
            'clarification_question': None,
            'source': 'fallback',
        }

    return {
        'intent': 'GENERAL_ASSISTANCE',
        'confidence': 0.42,
        'user_goal': prompt,
        'budget': None,
        'skill_level': None,
        'approved_components': ['clarification_card', 'quick_actions'],
        'explanation': 'Your request was broad, so WebMorph is asking a quick clarification question.',
        'clarification_question': 'Which workspace would help you most right now?',
        'source': 'fallback',
    }


def _classify_with_gemini(prompt: str, context: dict[str, Any]) -> dict[str, Any] | None:
    if not GEMINI_API_KEY:
        return None
    try:
        client = genai.Client(api_key=GEMINI_API_KEY, http_options=types.HttpOptions(timeout=12_000))
        system_instruction = (
            'You are WebMorph AI Intent Detector. Classify the user request into exactly one intent from:\n'
            f'{list(ALLOWED_INTENTS)}\n'
            'Choose approved_components ONLY from:\n'
            f'{list(ALLOWED_COMPONENTS)}\n'
            'If intent is unclear or ambiguous, set confidence below 0.6 and provide clarification_question.'
        )
        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=f'User request: {prompt}\nContext: {json.dumps(context)}',
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type='application/json',
                response_schema=GeminiIntentOutput,
                temperature=0.2,
            ),
        )
        parsed = json.loads((resp.text or '').strip())
        parsed['source'] = 'gemini'
        return parsed
    except Exception as exc:
        logger.warning('Gemini intent detection failed, using fallback: %s', exc)
        return None


def build_adaptive_ui_config(prompt: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
    """Classify intent, validate against allowlists, and build full Adaptive UI Engine config."""
    context = context or {}
    device = str(context.get('device', 'desktop')).lower()
    if device not in {'desktop', 'tablet', 'mobile'}:
        device = 'desktop'

    raw = _classify_with_gemini(prompt, context) or _classify_fallback(prompt)

    intent = raw.get('intent', 'GENERAL_ASSISTANCE')
    if intent not in ALLOWED_INTENTS:
        intent = 'GENERAL_ASSISTANCE'

    recipe = WORKSPACE_RECIPES[intent]
    confidence = max(0.0, min(1.0, float(raw.get('confidence', 0.8))))
    needs_clarification = confidence < 0.6 or intent == 'GENERAL_ASSISTANCE'

    allowed_set = set(ALLOWED_COMPONENTS)
    recipe_allowed = set(recipe['components'])
    if needs_clarification:
        recipe_allowed.add('clarification_card')

    # Keep only components that are globally allowlisted AND valid for this intent's recipe
    raw_comps = raw.get('approved_components') or []
    chosen: list[str] = []
    for c in raw_comps:
        if c in allowed_set and c in recipe_allowed and c not in chosen:
            chosen.append(c)

    # Retain all required components from the intent's recipe in deterministic order
    for req_comp in recipe['components']:
        if req_comp not in chosen:
            chosen.append(req_comp)

    if needs_clarification and 'clarification_card' not in chosen:
        chosen.insert(0, 'clarification_card')

    # Prioritize & position components
    components_meta = []
    for idx, cid in enumerate(chosen):
        priority = idx + 1
        slot = 'primary' if idx == 0 else ('secondary' if idx <= 3 else 'sidebar')
        size = 'large' if idx == 0 else ('medium' if idx <= 3 else 'small')
        components_meta.append({
            'id': cid,
            'priority': priority,
            'slot': slot,
            'size': size,
            'visible': True,
        })

    components_meta.sort(key=lambda item: item['priority'])
    urgency = _detect_urgency(prompt)
    density = 'compact' if (device == 'mobile' or urgency == 'high') else recipe['density']

    prev_ctx = context.get('workspace_context') or {}
    history_summary = context.get('history_summary') or {}
    history_adapted = int(history_summary.get('same_intent_count', 0)) >= 2

    preserved_budget = raw.get('budget') or _extract_budget(prompt)
    if preserved_budget is None and intent in {'PRODUCT_SEARCH', 'PRODUCT_COMPARISON'}:
        if prev_ctx.get('previous_intent') in {'PRODUCT_SEARCH', 'PRODUCT_COMPARISON'}:
            preserved_budget = prev_ctx.get('budget')

    explanation = str(raw.get('explanation') or f'Adapted to {recipe["workspace"]}.')
    if urgency == 'high':
        explanation = f'[Urgent Priority] {explanation}'
    if history_adapted:
        explanation = f'{explanation} (Streamlined from your recent workflow history.)'

    return {
        'intent': intent,
        'confidence': round(confidence, 2),
        'user_goal': str(raw.get('user_goal') or prompt)[:250],
        'extracted_requirements': {
            'budget': preserved_budget,
            'skill_level': raw.get('skill_level'),
            'device': device,
            'urgency': urgency,
        },
        'history_adapted': history_adapted,
        'selected_workspace': recipe['workspace'],
        'theme': recipe['theme'],
        'accent': recipe['accent'],
        'density': density,
        'navigation': recipe['navigation'],
        'approved_components': chosen,
        'components': components_meta,
        'data_sources': recipe['data_sources'],
        'next_actions': recipe['next_actions'],
        'explanation': explanation,
        'needs_clarification': needs_clarification,
        'clarification_question': raw.get('clarification_question')
        or ('Could you clarify what you want to accomplish?' if needs_clarification else None),
        'clarification_options': [
            'Find the best laptop under ₹70,000.',
            'Analyse my sales report.',
            'Teach me Python in 30 days.',
        ] if needs_clarification else [],
        'source': raw.get('source', 'fallback'),
    }
