"""SQLAlchemy ORM models for WebMorph."""
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)  # Null for Google OAuth-only users
    auth_provider = Column(String(32), default='email', nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    profile_photo = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=_utcnow, nullable=False)

    preferences = relationship('UserPreference', back_populates='user', uselist=False, cascade='all, delete-orphan')


class EmailOtp(Base):
    __tablename__ = 'email_otps'

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), index=True, nullable=False)
    code = Column(String(6), nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
    verified = Column(Boolean, default=False, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class UserPreference(Base):
    __tablename__ = 'user_preferences'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    theme = Column(String(32), default='light', nullable=False)
    font_size = Column(String(16), default='medium', nullable=False)
    high_contrast = Column(Boolean, default=False, nullable=False)
    reduced_motion = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow, nullable=False)

    user = relationship('User', back_populates='preferences')


class AdaptationHistory(Base):
    __tablename__ = 'adaptation_history'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    prompt = Column(Text, nullable=False)
    intent = Column(String(64), nullable=False)
    workspace = Column(String(64), nullable=False)
    theme = Column(String(32), nullable=False)
    config_json = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class FeedbackEntry(Base):
    __tablename__ = 'feedback_entries'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    history_id = Column(Integer, nullable=True)
    intent = Column(String(64), nullable=False)
    workspace = Column(String(64), nullable=False)
    rating = Column(Integer, nullable=False)  # 1 (not helpful) or 5 (helpful)
    comment = Column(Text, default='', nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)


class UploadedAttachment(Base):
    __tablename__ = 'uploaded_attachments'

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=False)
    filename = Column(String(255), nullable=False)
    content_type = Column(String(128), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    storage_name = Column(String(255), nullable=False)
    kind = Column(String(16), nullable=False)  # 'file' or 'photo'
    extracted_text = Column(Text, default='', nullable=False)
    created_at = Column(DateTime, default=_utcnow, nullable=False)
