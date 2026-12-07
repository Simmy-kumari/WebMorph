"""Main FastAPI application for WebMorph."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .auth_routes import router as auth_router
from .config import ALLOWED_ORIGINS, GEMINI_API_KEY, GOOGLE_CLIENT_ID
from .database import Base, engine
from .feedback_routes import router as feedback_router
from .intent_routes import router as intent_router
from .learning_career_routes import router as guidance_router
from .product_routes import router as product_router
from .profile_photo_routes import router as profile_photo_router
from .resume_routes import router as resume_router
from .sales_routes import router as sales_router
from .upload_routes import router as upload_router

Base.metadata.create_all(bind=engine)
if engine.dialect.name == 'sqlite':
    with engine.connect() as _conn:
        _cols = [r[1] for r in _conn.exec_driver_sql('PRAGMA table_info(users)').fetchall()]
        if 'profile_photo' not in _cols:
            _conn.exec_driver_sql('ALTER TABLE users ADD COLUMN profile_photo VARCHAR(255)')
            _conn.commit()

app = FastAPI(title='WebMorph Adaptive UI API', version='1.0.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(auth_router)
app.include_router(intent_router)
app.include_router(product_router)
app.include_router(sales_router)
app.include_router(guidance_router)
app.include_router(resume_router)
app.include_router(feedback_router)
app.include_router(profile_photo_router)
app.include_router(upload_router)


@app.get('/api/health')
def health():
    return {
        'status': 'ok',
        'framework': 'FastAPI',
        'gemini_configured': bool(GEMINI_API_KEY),
        'google_oauth_configured': bool(GOOGLE_CLIENT_ID),
    }
