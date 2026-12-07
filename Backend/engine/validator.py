"""Plan validator and repair engine for WebMorph (AdaptUI)."""
from typing import Any

from .recipes import RECIPES
from .schema import (
    ALLOWED_COMPONENTS,
    DENSITIES,
    INTENTS,
    MAX_SUMMARY_WORDS,
    MAX_VISIBLE_COMPONENTS,
    MIN_CONFIDENCE_FOR_DIRECT_PLAN,
)


def _truncate_words(text: str, max_words: int) -> str:
    words = str(text or '').strip().split()
    if len(words) <= max_words:
        return ' '.join(words)
    return ' '.join(words[:max_words]) + '...'


def validate_and_repair_plan(
    raw_plan: dict[str, Any],
    signals: dict[str, Any] | None = None,
    adapted_from_feedback: bool = False,
) -> dict[str, Any]:
    """Validate a raw plan from Gemini or the classifier against its intent recipe and signals."""
    signals = signals or {}
    adaptations: list[str] = []

    intent = str(raw_plan.get('intent', 'quick_action')).strip()
    if intent not in INTENTS:
        adaptations.append(f'Replaced unknown intent "{intent}" with "quick_action".')
        intent = 'quick_action'

    accessibility = signals.get('accessibility') or {}
    if accessibility.get('simplified') and intent != 'quick_action':
        adaptations.append('Simplified accessibility active: switched layout to quick_action.')
        intent = 'quick_action'

    recipe = RECIPES[intent]
    variant = signals.get('preferred_variant') or raw_plan.get('variant') or 'A'
    if variant not in {'A', 'B'}:
        variant = 'A'
    variant_cfg = recipe['variants'][variant]

    try:
        confidence = float(raw_plan.get('confidence', 0.85))
    except (TypeError, ValueError):
        confidence = 0.7
    confidence = round(max(0.0, min(1.0, confidence)), 2)

    follow_up_question = raw_plan.get('follow_up_question')
    if confidence < MIN_CONFIDENCE_FOR_DIRECT_PLAN and not follow_up_question:
        follow_up_question = {
            'question': 'What would you like to focus on right now?',
            'options': [
                "Investigate today's failed transactions",
                'Compare laptops under 60000 for programming',
                'Prepare a monthly sales report',
            ],
        }
        adaptations.append('Low confidence (< 0.5): added follow_up_question.')

    # Collect & sanitize requested components
    allowed_set = set(ALLOWED_COMPONENTS)
    requested_map: dict[str, int] = {}
    for item in raw_plan.get('components') or []:
        if isinstance(item, dict):
            cid = str(item.get('id', '')).strip()
            prio = item.get('priority', 3)
        else:
            cid = str(item).strip()
            prio = 3
        if cid in allowed_set:
            try:
                p_int = max(1, min(5, int(prio)))
            except (TypeError, ValueError):
                p_int = 3
            requested_map[cid] = p_int
        elif cid:
            adaptations.append(f'Dropped unknown component "{cid}".')

    # Start with required components from recipe
    ordered_ids: list[str] = []
    for req_id in recipe['required_components']:
        if req_id not in ordered_ids:
            ordered_ids.append(req_id)

    # Preserve user-pinned components if allowlisted
    for pin_id in signals.get('pinned_components') or []:
        if pin_id in allowed_set and pin_id not in ordered_ids:
            ordered_ids.append(pin_id)
            adaptations.append(f'Preserved pinned component "{pin_id}".')

    # Add optional components unless urgency trims them
    urgency = bool(signals.get('urgency'))
    if urgency:
        adaptations.append('Urgency detected: prioritized primary action and trimmed optional widgets.')
    else:
        for opt_id in variant_cfg['optional']:
            if opt_id in allowed_set and opt_id not in ordered_ids:
                ordered_ids.append(opt_id)
        for cid in requested_map:
            if cid in recipe['optional_components'] and cid not in ordered_ids:
                ordered_ids.append(cid)

    # Cap at MAX_VISIBLE_COMPONENTS (8)
    max_cap = 5 if urgency else MAX_VISIBLE_COMPONENTS
    if len(ordered_ids) > max_cap:
        trimmed = ordered_ids[max_cap:]
        ordered_ids = ordered_ids[:max_cap]
        adaptations.append(f'Capped visible components to {max_cap} (trimmed {", ".join(trimmed)}).')

    # Assign priorities & slots
    primary_id = variant_cfg['primary']
    if primary_id not in ordered_ids:
        primary_id = ordered_ids[0]

    components_out: list[dict[str, Any]] = []
    for idx, cid in enumerate(ordered_ids):
        if cid == primary_id:
            priority = 1
            slot = 'primary'
        elif idx <= 2:
            priority = requested_map.get(cid, 2)
            if priority < 2:
                priority = 2
            slot = 'secondary'
        elif idx <= 4:
            priority = requested_map.get(cid, 3)
            slot = 'secondary'
        else:
            priority = requested_map.get(cid, 4)
            slot = 'sidebar'
        components_out.append({'id': cid, 'priority': priority, 'slot': slot})

    # Ensure at least one primary slot
    if not any(c['slot'] == 'primary' for c in components_out) and components_out:
        components_out[0]['slot'] = 'primary'
        components_out[0]['priority'] = 1

    # Sort components by priority ascending
    components_out.sort(key=lambda c: c['priority'])
    included_set = {c['id'] for c in components_out}

    # Filter workflow steps so they only reference components in the plan
    workflow_out: list[dict[str, Any]] = []
    for step in recipe['workflow']:
        step_comps = [cid for cid in step['component_ids'] if cid in included_set]
        if step_comps:
            workflow_out.append({
                'id': step['id'],
                'label': step['label'],
                'component_ids': step_comps,
            })

    # Density rules
    density = str(raw_plan.get('density') or variant_cfg['density'] or recipe['default_density'])
    if density not in DENSITIES:
        density = recipe['default_density']
    if signals.get('viewport') == 'mobile':
        density = 'compact'
        adaptations.append('Mobile viewport: set density to compact and moved stepper to bottom.')
    if accessibility.get('simplified'):
        density = 'spacious'

    raw_expl = raw_plan.get('explanation') or {}
    why = str(raw_expl.get('why') or f'Selected {recipe["title"]} to match your current goal.')
    if adapted_from_feedback or variant == 'B':
        if 'Adapted because of your earlier feedback' not in why:
            why = f'{why} Adapted because of your earlier feedback.'

    removed_default = [
        '20-widget static dashboard',
        *[c for c in recipe['optional_components'] if c not in included_set],
    ]

    return {
        'intent': intent,
        'confidence': confidence,
        'title': str(raw_plan.get('title') or recipe['title'])[:120],
        'summary': _truncate_words(
            raw_plan.get('summary') or f'Reconfigured interface for {recipe["title"].lower()}.',
            MAX_SUMMARY_WORDS,
        ),
        'workflow': workflow_out,
        'components': components_out,
        'density': density,
        'controls': list(recipe['default_controls']),
        'accent': recipe['accent'],
        'variant': variant,
        'explanation': {
            'why': why,
            'added': [c['id'] for c in components_out],
            'removed': raw_expl.get('removed') or removed_default,
            'how_it_helps': str(
                raw_expl.get('how_it_helps')
                or 'Prioritizes task-critical components and removes irrelevant dashboard clutter.'
            ),
        },
        'follow_up_question': follow_up_question,
        'source': raw_plan.get('source', 'demo'),
        'adaptations': adaptations,
    }
