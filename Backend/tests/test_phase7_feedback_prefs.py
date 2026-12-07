"""Phase 7 automated tests for Feedback & Accessibility Preferences."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase7.db'
test_engine = create_engine(TEST_DB_URL, connect_args={'check_same_thread': False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
Base.metadata.drop_all(bind=test_engine)
Base.metadata.create_all(bind=test_engine)
client = TestClient(app)


def _auth_headers(monkeypatch):
    monkeypatch.setattr('app.auth_routes._send_otp_email', lambda *_args: False)
    otp = client.post('/auth/send-otp', json={'email': 'phase7@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'phase7@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_feedback_and_preferences_persistence(monkeypatch):
    headers = _auth_headers(monkeypatch)

    # 1. Default preferences
    pref = client.get('/api/preferences', headers=headers)
    assert pref.status_code == 200
    assert pref.json()['font_size'] == 'medium'

    # 2. Update accessibility preferences
    upd = client.put(
        '/api/preferences',
        json={
            'theme': 'light',
            'font_size': 'large',
            'high_contrast': True,
            'reduced_motion': True,
        },
        headers=headers,
    )
    assert upd.status_code == 200
    assert upd.json()['font_size'] == 'large'
    assert upd.json()['high_contrast'] is True
    assert upd.json()['reduced_motion'] is True

    # 3. Submit & list feedback
    fb = client.post(
        '/api/feedback',
        json={
            'intent': 'SALES_REPORT',
            'workspace': 'sales_workspace',
            'rating': 5,
            'comment': 'Great charts!',
        },
        headers=headers,
    )
    assert fb.status_code == 200
    assert fb.json()['rating'] == 5

    fb_list = client.get('/api/feedback', headers=headers)
    assert fb_list.status_code == 200
    assert len(fb_list.json()) >= 1
    assert fb_list.json()[0]['comment'] == 'Great charts!'
