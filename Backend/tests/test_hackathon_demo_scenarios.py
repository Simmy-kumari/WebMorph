"""Tests for impossible product searches, unusual learning topics, uncommon careers, and missing resume skills."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_hackathon_demo.db'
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
    otp = client.post('/auth/send-otp', json={'email': 'demo@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'demo@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_hackathon_demo_four_scenarios(monkeypatch):
    monkeypatch.setattr('app.intent_engine._classify_with_gemini', lambda *_args: None)
    headers = _auth_headers(monkeypatch)

    # 1. Impossible product -> 0 products, no fake recommendations
    p_res = client.post(
        '/api/intent/execute',
        json={'prompt': 'Find a laptop with 1PB storage under ₹1,000.', 'context': {}},
        headers=headers,
    )
    assert p_res.status_code == 200
    assert p_res.json()['data']['products'] == []
    assert p_res.json()['data']['recommendations'] is None

    # 2. Unusual learning -> custom roadmap, honest empty videos/readings
    l_res = client.post(
        '/api/intent/execute',
        json={'prompt': 'Teach me how to build an underwater drone using AI and computer vision.', 'context': {}},
        headers=headers,
    )
    assert l_res.status_code == 200
    track = l_res.json()['data']['learning_data']['selected_track']
    assert 'underwater drone' in track['title'].lower()
    assert track['videos'] == []
    assert track['reading_materials'] == []

    # 3. Uncommon career -> custom career role roadmap
    c_res = client.post(
        '/api/intent/execute',
        json={'prompt': 'Create a career roadmap to become a space habitat designer.', 'context': {}},
        headers=headers,
    )
    assert c_res.status_code == 200
    profile = c_res.json()['data']['career_data']['selected_profile']
    assert 'space habitat designer' in profile['role'].lower()

    # 4. Missing resume skills -> identified as missing, not auto-added
    r_res = client.post(
        '/api/intent/execute',
        json={'prompt': 'Check my resume for a quantum AI engineer position.', 'context': {}},
        headers=headers,
    )
    assert r_res.status_code == 200
    resume_data = r_res.json()['data']['resume_data']
    assert 'Quantum' in resume_data['missing_keywords']
    assert 'Quantum' not in resume_data.get('confirmed_skills', [])
