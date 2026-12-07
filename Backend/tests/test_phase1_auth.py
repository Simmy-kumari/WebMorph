"""Phase 1 automated tests for WebMorph FastAPI authentication and health."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase1.db'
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


def test_health():
    resp = client.get('/api/health')
    assert resp.status_code == 200
    assert resp.json()['status'] == 'ok'
    assert resp.json()['framework'] == 'FastAPI'


def test_register_otp_login_profile_and_logout(monkeypatch):
    monkeypatch.setattr('app.auth_routes._send_otp_email', lambda *_args: False)
    # Unauthenticated profile access is blocked
    assert client.get('/api/profile').status_code == 401

    reg = client.post('/auth/register', json={
        'name': 'Satya Test',
        'email': 'satya.test@example.com',
        'password': 'SecurePassword123',
    })
    assert reg.status_code == 201
    otp_code = reg.json()['demo_otp_preview']
    assert len(otp_code) == 6

    # Login before OTP verification is blocked
    unverified_login = client.post('/auth/login', json={
        'email': 'satya.test@example.com',
        'password': 'SecurePassword123',
    })
    assert unverified_login.status_code == 403

    # Resend cooldown triggers 429
    cooldown = client.post('/auth/send-otp', json={'email': 'satya.test@example.com'})
    assert cooldown.status_code == 429

    # Verify OTP succeeds and returns JWT
    verify = client.post('/auth/verify-otp', json={
        'email': 'satya.test@example.com',
        'code': otp_code,
    })
    assert verify.status_code == 200
    token = verify.json()['access_token']

    # Protected profile succeeds
    prof = client.get('/api/profile', headers={'Authorization': f'Bearer {token}'})
    assert prof.status_code == 200
    assert prof.json()['user']['email'] == 'satya.test@example.com'

    # Login now succeeds
    login_ok = client.post('/auth/login', json={
        'email': 'satya.test@example.com',
        'password': 'SecurePassword123',
    })
    assert login_ok.status_code == 200

    # Logout revokes token
    logout = client.post('/auth/logout', headers={'Authorization': f'Bearer {token}'})
    assert logout.status_code == 200
    assert client.get('/api/profile', headers={'Authorization': f'Bearer {token}'}).status_code == 401
