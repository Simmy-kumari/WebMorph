"""Authentication routes: Register, Login, Email OTP, Google OAuth, Logout, Profile."""
import logging
import random
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from urllib.parse import urlencode
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
import httpx
from .config import RESEND_API_KEY, RESEND_FROM_EMAIL
from fastapi import APIRouter, Depends, HTTPException, Query, status

from .config import (
    FRONTEND_URL,
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    GOOGLE_REDIRECT_URI,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USER,
)
from .database import get_db
from .models import EmailOtp, User, UserPreference
from .security import (
    REVOKED_TOKENS,
    bearer_scheme,
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter()


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class SendOtpRequest(BaseModel):
    email: EmailStr


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    code: str = Field(min_length=6, max_length=6)


def _send_otp_email(to_email: str, code: str) -> bool:
    """Send OTP using the Resend email API."""
    if not RESEND_API_KEY:
        logging.error("RESEND_API_KEY is not configured.")
        return False

    try:
        response = httpx.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "from": RESEND_FROM_EMAIL,
                "to": [to_email],
                "subject": "Your WebMorph Verification Code",
                "text": (
                    f"Your WebMorph verification code is: {code}\n"
                    "It expires in 5 minutes."
                ),
            },
            timeout=15.0,
        )

        if response.status_code not in (200, 201):
            logging.error(
                "Resend email failed: HTTP %s - %s",
                response.status_code,
                response.text[:500],
            )
            return False

        logging.info("OTP email accepted by Resend.")
        return True

    except Exception as exc:
        logging.exception("Resend email request failed: %s", exc)
        return False



def _issue_otp(email: str, db: Session) -> tuple[str, bool]:
    now = datetime.now(timezone.utc)
    recent = db.query(EmailOtp).filter(EmailOtp.email == email).order_by(EmailOtp.created_at.desc()).first()
    if recent:
        created = recent.created_at.replace(tzinfo=timezone.utc) if recent.created_at.tzinfo is None else recent.created_at
        if (now - created).total_seconds() < 30:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail='Please wait 30 seconds before resending OTP.',
            )

    code = f'{random.randint(100000, 999999)}'
    otp = EmailOtp(
        email=email,
        code=code,
        expires_at=now + timedelta(minutes=5),
    )
    db.add(otp)
    db.commit()
    sent_email = _send_otp_email(email, code)
    return code, sent_email


def _user_dict(user: User) -> dict:
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'auth_provider': user.auth_provider,
        'is_verified': user.is_verified,
    }


@router.post('/auth/register', status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Email already registered.')

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        auth_provider='email',
        is_verified=False,
    )
    db.add(user)
    db.flush()
    db.add(UserPreference(user_id=user.id))
    db.commit()
    db.refresh(user)

    code, sent_email = _issue_otp(email, db)
    return {
        'message': 'OTP sent to your email.' if sent_email else 'Registration successful. Use the local demo OTP below to verify.',
        'user': _user_dict(user),
        'email_sent': sent_email,
        'demo_otp_preview': None if sent_email else code,
        'expires_in_seconds': 300,
    }


@router.post('/auth/login')
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid email or password.')
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Email not verified. Please verify your OTP first.',
        )

    token = create_access_token(user.id, user.email)
    return {'access_token': token, 'token_type': 'bearer', 'user': _user_dict(user)}


@router.post('/auth/send-otp')
def send_otp(payload: SendOtpRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    code, sent_email = _issue_otp(email, db)
    return {
        'status': 'otp_sent',
        'email': email,
        'email_sent': sent_email,
        'expires_in_seconds': 300,
        'cooldown_seconds': 30,
        'demo_otp_preview': None if sent_email else code,
        'note': 'OTP sent via SMTP.' if sent_email else 'Demo OTP preview shown locally (no SMTP configured).',
    }


@router.post('/auth/verify-otp')
def verify_otp(payload: VerifyOtpRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    otp = (
        db.query(EmailOtp)
        .filter(EmailOtp.email == email, EmailOtp.verified.is_(False))
        .order_by(EmailOtp.created_at.desc())
        .first()
    )
    if not otp:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='No active OTP found for this email.')

    now = datetime.now(timezone.utc)
    expires = otp.expires_at.replace(tzinfo=timezone.utc) if otp.expires_at.tzinfo is None else otp.expires_at
    if now > expires:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='OTP expired. Please request a new code.')
    if otp.attempts >= 3:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Too many failed OTP attempts.')

    otp.attempts += 1
    if otp.code != payload.code.strip():
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Invalid OTP code.')

    otp.verified = True
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            name=email.split('@')[0],
            email=email,
            auth_provider='email_otp',
            is_verified=True,
        )
        db.add(user)
        db.flush()
        db.add(UserPreference(user_id=user.id))
    else:
        user.is_verified = True
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return {'access_token': token, 'token_type': 'bearer', 'user': _user_dict(user)}


@router.get('/auth/google')
def google_login():
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail='Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in Backend/.env.',
        )
    params = urlencode({
        'client_id': GOOGLE_CLIENT_ID,
        'redirect_uri': GOOGLE_REDIRECT_URI,
        'response_type': 'code',
        'scope': 'openid email profile',
        'access_type': 'offline',
        'prompt': 'select_account',
    })
    return RedirectResponse(url=f'https://accounts.google.com/o/oauth2/v2/auth?{params}')


@router.get('/auth/google/callback')
async def google_callback(code: str = Query(...), db: Session = Depends(get_db)):
    if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail='Google OAuth not configured.')

    async with httpx.AsyncClient(timeout=10.0) as client:
        token_resp = await client.post(
            'https://oauth2.googleapis.com/token',
            data={
                'code': code,
                'client_id': GOOGLE_CLIENT_ID,
                'client_secret': GOOGLE_CLIENT_SECRET,
                'redirect_uri': GOOGLE_REDIRECT_URI,
                'grant_type': 'authorization_code',
            },
        )
        if token_resp.status_code != 200:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Google token exchange failed.')
        access_token = token_resp.json().get('access_token')
        user_resp = await client.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {access_token}'},
        )
        if user_resp.status_code != 200:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Failed to fetch Google user profile.')
        info = user_resp.json()

    email = str(info.get('email', '')).lower().strip()
    name = str(info.get('name') or email.split('@')[0])
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(name=name, email=email, auth_provider='google', is_verified=True)
        db.add(user)
        db.flush()
        db.add(UserPreference(user_id=user.id))
        db.commit()
        db.refresh(user)

    jwt_token = create_access_token(user.id, user.email)
    return RedirectResponse(url=f'{FRONTEND_URL}/?token={jwt_token}')


@router.post('/auth/logout')
def logout(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    if credentials and credentials.credentials:
        REVOKED_TOKENS.add(credentials.credentials)
    return {'status': 'logged_out'}


@router.get('/api/profile')
def get_profile(current_user: User = Depends(get_current_user)):
    return {'user': _user_dict(current_user)}
