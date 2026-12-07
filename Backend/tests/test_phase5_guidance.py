"""Phase 5 automated tests for Learning & Career Guidance Workspaces."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase5.db'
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
    otp = client.post('/auth/send-otp', json={'email': 'phase5@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'phase5@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_learning_and_career_guidance_endpoints(monkeypatch):
    headers = _auth_headers(monkeypatch)

    # 1. Learning track fetch
    learn = client.get('/api/guidance/learning?topic=react', headers=headers)
    assert learn.status_code == 200
    l_body = learn.json()
    assert l_body['selected_track']['id'] == 'react'
    assert len(l_body['selected_track']['roadmap']) >= 3
    assert len(l_body['selected_track']['quiz']) >= 1

    # 2. Career profile & skill-gap analysis
    career = client.get('/api/guidance/career?role_id=data_analyst', headers=headers)
    assert career.status_code == 200
    c_body = career.json()
    assert c_body['selected_profile']['id'] == 'data_analyst'
    assert len(c_body['selected_profile']['milestones']) >= 3

    gap = client.post(
        '/api/guidance/career/skill-gap',
        json={'role_id': 'fullstack', 'current_skills': ['React', 'Python', 'SQL', 'Git']},
        headers=headers,
    )
    assert gap.status_code == 200
    g_body = gap.json()
    assert 'React' in g_body['skill_gap']['matched_skills']
    assert g_body['skill_gap']['readiness_pct'] == 50
