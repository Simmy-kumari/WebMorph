"""Context signal extraction and normalization for WebMorph (AdaptUI)."""
import re
from typing import Any

URGENCY_PATTERN = re.compile(r'\b(urgent|now|today|asap|immediately)\b', re.IGNORECASE)


def extract_context_signals(
    prompt: str,
    raw_signals: dict[str, Any] | None = None,
    recent_intents: list[str] | None = None,
    preferred_variant: str | None = None,
) -> dict[str, Any]:
    """Build normalized context signals from client viewport, accessibility, prompt, and history."""
    raw_signals = raw_signals or {}
    viewport = str(raw_signals.get('viewport', 'desktop')).lower().strip()
    if viewport not in {'mobile', 'tablet', 'desktop'}:
        viewport = 'desktop'

    a11y_raw = raw_signals.get('accessibility') or {}
    if not isinstance(a11y_raw, dict):
        a11y_raw = {}

    accessibility = {
        'font_size': str(a11y_raw.get('font_size', 'medium')),
        'high_contrast': bool(a11y_raw.get('high_contrast', False)),
        'simplified': bool(a11y_raw.get('simplified', False)),
        'reduced_motion': bool(a11y_raw.get('reduced_motion', False)),
        'large_buttons': bool(a11y_raw.get('large_buttons', False)),
    }

    urgent_match = URGENCY_PATTERN.search(prompt or '')
    urgency = bool(urgent_match)
    urgency_word = urgent_match.group(1).lower() if urgent_match else None

    history_intents = list(recent_intents or [])[:3]
    variant = preferred_variant if preferred_variant in {'A', 'B'} else None
    pinned = [str(x).strip() for x in (raw_signals.get('pinned_components') or []) if str(x).strip()]

    chips: list[str] = [f'viewport:{viewport}']
    if urgency and urgency_word:
        chips.append(f'urgency:{urgency_word}')
    if accessibility['simplified']:
        chips.append('a11y:simplified')
    if accessibility['high_contrast']:
        chips.append('a11y:high_contrast')
    if accessibility['reduced_motion']:
        chips.append('a11y:reduced_motion')
    if accessibility['large_buttons']:
        chips.append('a11y:large_buttons')
    if variant:
        chips.append(f'feedback_variant:{variant}')
    if pinned:
        chips.append(f'pinned:{len(pinned)}')
    if history_intents:
        chips.append(f'history:{len(history_intents)}_recent')

    return {
        'viewport': viewport,
        'accessibility': accessibility,
        'urgency': urgency,
        'urgency_word': urgency_word,
        'recent_intents': history_intents,
        'preferred_variant': variant,
        'pinned_components': pinned,
        'chips': chips,
    }
