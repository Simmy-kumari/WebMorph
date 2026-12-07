"""FastAPI routes for Phase 7: User Feedback & Accessibility Preferences."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .database import get_db
from .models import FeedbackEntry, User, UserPreference
from .security import get_current_user

router = APIRouter(prefix='/api')


class FeedbackRequest(BaseModel):
    history_id: int | None = None
    intent: str = Field(min_length=1, max_length=64)
    workspace: str = Field(min_length=1, max_length=64)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default='', max_length=500)


class PreferencesUpdateRequest(BaseModel):
    theme: str = Field(default='light', max_length=32)
    font_size: str = Field(default='medium', pattern='^(small|medium|large)$')
    high_contrast: bool = False
    reduced_motion: bool = False


@router.post('/feedback')
def submit_feedback(
    payload: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = FeedbackEntry(
        user_id=current_user.id,
        history_id=payload.history_id,
        intent=payload.intent,
        workspace=payload.workspace,
        rating=payload.rating,
        comment=payload.comment.strip(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {
        'id': row.id,
        'intent': row.intent,
        'workspace': row.workspace,
        'rating': row.rating,
        'comment': row.comment,
        'created_at': row.created_at.isoformat(),
    }


@router.get('/feedback')
def list_feedback(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(FeedbackEntry)
        .filter(FeedbackEntry.user_id == current_user.id)
        .order_by(FeedbackEntry.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            'id': r.id,
            'intent': r.intent,
            'workspace': r.workspace,
            'rating': r.rating,
            'comment': r.comment,
            'created_at': r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.get('/preferences')
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if pref is None:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return {
        'theme': pref.theme,
        'font_size': pref.font_size,
        'high_contrast': pref.high_contrast,
        'reduced_motion': pref.reduced_motion,
    }


@router.put('/preferences')
def update_preferences(
    payload: PreferencesUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if pref is None:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)
    pref.theme = payload.theme
    pref.font_size = payload.font_size
    pref.high_contrast = payload.high_contrast
    pref.reduced_motion = payload.reduced_motion
    db.commit()
    db.refresh(pref)
    return {
        'theme': pref.theme,
        'font_size': pref.font_size,
        'high_contrast': pref.high_contrast,
        'reduced_motion': pref.reduced_motion,
    }
