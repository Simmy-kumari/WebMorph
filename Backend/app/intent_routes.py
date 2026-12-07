"""FastAPI routes for Intent Analysis, Execution, and Adaptation History."""
import json
from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .database import get_db
from .intent_engine import build_adaptive_ui_config
from .learning_career_routes import resolve_career_profile, resolve_learning_track
from .models import AdaptationHistory, UploadedAttachment, User
from .product_routes import PRODUCT_CATALOGUE, compute_recommendations, fetch_live_products
from .resume_routes import _get_user_resume_state
from .sales_routes import _get_user_dataset, compute_sales_analytics
from .security import get_current_user

router = APIRouter(prefix='/api')


class IntentRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=500)
    context: dict[str, Any] = Field(default_factory=dict)


@router.post('/intent/analyze')
def analyze_intent(
    payload: IntentRequest,
    current_user: User = Depends(get_current_user),
):
    config = build_adaptive_ui_config(payload.prompt.strip(), payload.context)
    return {'config': config, 'user_id': current_user.id}


@router.post('/intent/execute')
def execute_intent(
    payload: IntentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req_context = dict(payload.context or {})
    attachment_ids = req_context.get('attachment_ids') or []
    attached_items: list[dict[str, Any]] = []
    if isinstance(attachment_ids, list) and attachment_ids:
        rows = (
            db.query(UploadedAttachment)
            .filter(
                UploadedAttachment.id.in_([str(a) for a in attachment_ids]),
                UploadedAttachment.user_id == current_user.id,
            )
            .all()
        )
        for att in rows:
            attached_items.append({
                'id': att.id,
                'filename': att.filename,
                'kind': att.kind,
                'content_type': att.content_type,
                'preview_text': att.extracted_text[:240],
            })
        if attached_items:
            req_context['attachments_summary'] = [
                {'filename': a['filename'], 'kind': a['kind'], 'preview': a['preview_text']}
                for a in attached_items
            ]

    combined_prompt = payload.prompt.strip()
    if attached_items:
        hints = ' '.join(f"{a['filename']} {a['preview_text']}" for a in attached_items)
        combined_prompt = f"{combined_prompt} {hints[:400]}".strip()

    recent_rows = (
        db.query(AdaptationHistory)
        .filter(AdaptationHistory.user_id == current_user.id)
        .order_by(AdaptationHistory.created_at.desc())
        .limit(5)
        .all()
    )
    if recent_rows:
        last_intent = recent_rows[0].intent
        req_context['history_summary'] = {
            'recent_count': len(recent_rows),
            'last_intent': last_intent,
            'same_intent_count': sum(1 for r in recent_rows if r.intent == last_intent),
        }

    config = build_adaptive_ui_config(combined_prompt, req_context)

    row = AdaptationHistory(
        user_id=current_user.id,
        prompt=payload.prompt.strip(),
        intent=config['intent'],
        workspace=config['selected_workspace'],
        theme=config['theme'],
        config_json=json.dumps(config),
        explanation=config['explanation'],
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    workspace_data: dict[str, Any] = {}
    if config['intent'] in {'PRODUCT_SEARCH', 'PRODUCT_COMPARISON'}:
        lower = payload.prompt.lower()
        prev_ctx = (payload.context or {}).get('workspace_context') or {}
        has_prev_product_ctx = prev_ctx.get('previous_intent') in {'PRODUCT_SEARCH', 'PRODUCT_COMPARISON'}

        if any(w in lower for w in ('phone', 'smartphone', 'mobile')):
            cat = 'phone'
        elif any(w in lower for w in ('laptop', 'notebook', 'ultrabook')):
            cat = 'laptop'
        elif has_prev_product_ctx and prev_ctx.get('category') in {'laptop', 'phone'}:
            cat = prev_ctx['category']
        else:
            cat = 'laptop'

        budget = config['extracted_requirements'].get('budget') or (35000 if cat == 'phone' else 70000)
        purpose = 'photography' if 'photo' in lower else ('gaming' if 'gaming' in lower else 'programming')

        cat_products = [p for p in PRODUCT_CATALOGUE if p['category'] == cat]
        unsupported_specs = (
            'thermal camera', 'satellite', '7-day', '10-day', '128gb ram',
            '20tb', '1pb', 'holographic', 'foldable', 'projector', 'solar',
            '500mp', 'without a battery', 'quantum',
        )
        if any(spec in lower for spec in unsupported_specs):
            filtered_products = []
        else:
            filtered_products = [p for p in cat_products if p['price'] <= budget]
            # If user asks for real-world brands (e.g. Poco, Oppo, Samsung, Apple), query live API
            live_brands = ('poco', 'oppo', 'samsung', 'apple', 'iphone', 'xiaomi', 'realme', 'vivo', 'oneplus', 'lenovo', 'asus', 'hp', 'dell')
            matched_brands = [b for b in live_brands if b in lower]
            if matched_brands:
                live_results: list[dict[str, Any]] = []
                for b in matched_brands[:2]:
                    live_results.extend(fetch_live_products(b, max_price=budget))
                if live_results:
                    filtered_products = live_results

        valid_ids = {p['id'] for p in filtered_products}
        raw_selected = prev_ctx.get('selected_product_ids') or []
        preserved_ids = [pid for pid in raw_selected if isinstance(pid, str) and pid in valid_ids][:4]

        workspace_data = {
            'category': cat,
            'initial_budget': budget,
            'initial_purpose': purpose,
            'products': filtered_products,
            'selected_product_ids': preserved_ids,
            'recommendations': compute_recommendations(cat, budget, purpose) if filtered_products else None,
        }
    elif config['intent'] == 'SALES_REPORT':
        entry = _get_user_dataset(current_user.id)
        workspace_data = {
            'sales_analytics': compute_sales_analytics(
                entry['df'],
                entry['dataset_name'],
                entry['is_sample'],
            ),
        }
    elif config['intent'] == 'LEARNING':
        workspace_data = {
            'learning_data': resolve_learning_track(prompt=payload.prompt),
        }
    elif config['intent'] == 'CAREER_GUIDANCE':
        workspace_data = {
            'career_data': resolve_career_profile(prompt=payload.prompt),
        }
    elif config['intent'] == 'RESUME_OPTIMIZATION':
        workspace_data = {
            'resume_data': _get_user_resume_state(current_user.id, prompt=payload.prompt),
        }

    return {
        'history_id': row.id,
        'config': config,
        'data': {**workspace_data, 'attachments': attached_items},
    }


@router.get('/history')
def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AdaptationHistory)
        .filter(AdaptationHistory.user_id == current_user.id)
        .order_by(AdaptationHistory.created_at.desc())
        .limit(30)
        .all()
    )
    return [
        {
            'id': r.id,
            'prompt': r.prompt,
            'intent': r.intent,
            'workspace': r.workspace,
            'theme': r.theme,
            'explanation': r.explanation,
            'created_at': r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.delete('/history/{history_id}')
def delete_history_item(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(AdaptationHistory)
        .filter(AdaptationHistory.id == history_id, AdaptationHistory.user_id == current_user.id)
        .first()
    )
    if row is None:
        raise HTTPException(status_code=404, detail='History entry not found.')
    db.delete(row)
    db.commit()
    return {'deleted': True, 'id': history_id}


@router.delete('/history')
def clear_all_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = (
        db.query(AdaptationHistory)
        .filter(AdaptationHistory.user_id == current_user.id)
        .delete(synchronize_session=False)
    )
    db.commit()
    return {'deleted_count': count}
