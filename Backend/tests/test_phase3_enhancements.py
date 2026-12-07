"""Phase 3 Enhancement Tests: History Delete, Profile Photo, Uploads, Learning Resources & Resume Confirmation."""
import io
from PIL import Image
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase3_enh.db'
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


def _auth_headers(monkeypatch, email='p3enh@example.com'):
    monkeypatch.setattr('app.auth_routes._send_otp_email', lambda *_args: False)
    otp = client.post('/auth/send-otp', json={'email': email}).json()
    verify = client.post('/auth/verify-otp', json={'email': email, 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_history_delete_and_ownership(monkeypatch):
    monkeypatch.setattr('app.intent_engine._classify_with_gemini', lambda *_args: None)
    h1 = _auth_headers(monkeypatch, 'owner@example.com')
    h2 = _auth_headers(monkeypatch, 'other@example.com')

    r = client.post('/api/intent/execute', json={'prompt': 'Find laptops', 'context': {}}, headers=h1)
    hist_id = r.json()['history_id']

    # Other user cannot delete owner's history
    forbidden = client.delete(f'/api/history/{hist_id}', headers=h2)
    assert forbidden.status_code == 404

    # Owner can delete
    ok = client.delete(f'/api/history/{hist_id}', headers=h1)
    assert ok.status_code == 200
    assert ok.json()['deleted'] is True

    # Clear all
    client.post('/api/intent/execute', json={'prompt': 'Sales report', 'context': {}}, headers=h1)
    cleared = client.delete('/api/history', headers=h1)
    assert cleared.status_code == 200


def test_profile_photo_upload_and_remove(monkeypatch):
    headers = _auth_headers(monkeypatch, 'photo@example.com')

    # Invalid type rejected
    bad = client.post('/api/profile/photo', files={'file': ('bad.txt', b'hello', 'text/plain')}, headers=headers)
    assert bad.status_code == 400

    # Valid PNG
    img = Image.new('RGB', (100, 100), color='blue')
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    up = client.post('/api/profile/photo', files={'file': ('avatar.png', buf.getvalue(), 'image/png')}, headers=headers)
    assert up.status_code == 200
    assert up.json()['has_profile_photo'] is True

    get_res = client.get('/api/profile/photo', headers=headers)
    assert get_res.status_code == 200

    rem = client.delete('/api/profile/photo', headers=headers)
    assert rem.status_code == 200
    assert rem.json()['has_profile_photo'] is False


def test_general_uploads_and_intent_integration(monkeypatch):
    monkeypatch.setattr('app.intent_engine._classify_with_gemini', lambda *_args: None)
    h1 = _auth_headers(monkeypatch, 'up1@example.com')
    h2 = _auth_headers(monkeypatch, 'up2@example.com')

    # Unsupported file rejected
    bad = client.post('/api/uploads', files={'file': ('script.exe', b'MZ', 'application/octet-stream')}, headers=h1)
    assert bad.status_code == 400

    # Valid CSV upload
    up = client.post(
        '/api/uploads',
        files={'file': ('sales.csv', b'product,revenue\nLaptop,50000\n', 'text/csv')},
        headers=h1,
    )
    assert up.status_code == 200
    file_id = up.json()['id']

    # Ownership check on GET
    assert client.get(f'/api/uploads/{file_id}', headers=h2).status_code == 404
    assert client.get(f'/api/uploads/{file_id}', headers=h1).status_code == 200

    # Intent execute with attachment
    exec_res = client.post(
        '/api/intent/execute',
        json={'prompt': 'Analyze this file', 'context': {'attachment_ids': [file_id]}},
        headers=h1,
    )
    assert exec_res.status_code == 200
    assert exec_res.json()['config']['intent'] == 'SALES_REPORT'
    assert len(exec_res.json()['data']['attachments']) == 1


def test_learning_resources_and_resume_skill_confirmation(monkeypatch):
    headers = _auth_headers(monkeypatch, 'learnres@example.com')

    # Technical & non-technical learning resources
    py = client.post('/api/guidance/learning/resources', json={'topic': 'python'}, headers=headers)
    assert py.status_code == 200
    assert len(py.json()['videos']) >= 1
    assert len(py.json()['reading_materials']) >= 1

    mkt = client.post('/api/guidance/learning/resources', json={'topic': 'digital marketing'}, headers=headers)
    assert mkt.status_code == 200
    assert len(mkt.json()['reading_materials']) >= 1

    # Resume skill confirmation YES -> adds skill
    yes = client.post('/api/resume/confirm-skill', json={'skill': 'Docker', 'confirm': True}, headers=headers)
    assert yes.status_code == 200
    assert 'Docker' in yes.json()['confirmed_skills']

    # Undo / remove confirmed skill
    undo = client.post('/api/resume/confirm-skill', json={'skill': 'Docker', 'confirm': False, 'remove': True}, headers=headers)
    assert undo.status_code == 200
    assert 'Docker' not in undo.json()['confirmed_skills']

    # Resume skill confirmation NO -> does not add, returns learning resources
    no = client.post('/api/resume/confirm-skill', json={'skill': 'Docker', 'confirm': False}, headers=headers)
    assert no.status_code == 200
    assert no.json()['learning_resources']['skill'] == 'Docker'
