"""Google Gemini structured JSON client with model fallback list."""
import json
import logging
from typing import Any

from django.conf import settings
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from .schema import ALLOWED_COMPONENTS, DENSITIES, INTENTS

logger = logging.getLogger(__name__)


class GeminiComponentChoice(BaseModel):
    id: str
    priority: int = Field(ge=1, le=5)


class GeminiExplanation(BaseModel):
    why: str
    added: list[str] = Field(default_factory=list)
    removed: list[str] = Field(default_factory=list)
    how_it_helps: str


class GeminiPlanSchema(BaseModel):
    intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    title: str
    summary: str
    components: list[GeminiComponentChoice]
    density: str
    explanation: GeminiExplanation
    follow_up_question: str | None = None


def generate_plan_with_gemini(prompt: str, signals: dict[str, Any]) -> dict[str, Any] | None:
    """Call Gemini with structured JSON output, trying GEMINI_MODELS in order on 404/429."""
    api_key = getattr(settings, 'GEMINI_API_KEY', '').strip()
    if not api_key:
        return None

    models_to_try = list(getattr(settings, 'GEMINI_MODELS', []) or [])
    primary = getattr(settings, 'GEMINI_MODEL', 'gemini-2.5-flash')
    if primary and primary not in models_to_try:
        models_to_try.insert(0, primary)
    if not models_to_try:
        models_to_try = ['gemini-2.5-flash']

    system_instruction = (
        'You are the WebMorph (AdaptUI) UI planner. Choose ONLY from the IDs provided and return JSON only.\n'
        f'Allowed intents: {list(INTENTS)}\n'
        f'Allowed component IDs: {list(ALLOWED_COMPONENTS)}\n'
        f'Allowed densities: {list(DENSITIES)}\n'
        'If the prompt is ambiguous or vague, set confidence below 0.5 and provide follow_up_question.'
    )

    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=15_000))
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        response_mime_type='application/json',
        response_schema=GeminiPlanSchema,
        temperature=0.2,
    )

    user_content = (
        f'Prompt: {prompt}\n'
        f'Context signals: viewport={signals.get("viewport")}, '
        f'urgency={signals.get("urgency")}, '
        f'recent_intents={signals.get("recent_intents")}'
    )

    for model_name in models_to_try:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=user_content,
                    config=config,
                )
                raw = (resp.text or '').strip()
                if not raw:
                    raise ValueError('Empty Gemini response')
                parsed = json.loads(raw)
                parsed['source'] = 'gemini'
                return parsed
            except Exception as exc:
                err_str = str(exc)
                logger.warning('Gemini model=%s attempt=%d failed: %s', model_name, attempt + 1, exc)
                if '404' in err_str or '429' in err_str or 'NOT_FOUND' in err_str:
                    break  # Try next model in GEMINI_MODELS
    return None
