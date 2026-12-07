"""Phase 6 automated tests for Resume Optimization Workspace."""
import io
from docx import Document
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase6.db'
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
    otp = client.post('/auth/send-otp', json={'email': 'phase6@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'phase6@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_resume_upload_matching_and_export(monkeypatch):
    headers = _auth_headers(monkeypatch)

    # 1. Default sample analysis
    cur = client.get('/api/resume/current', headers=headers)
    assert cur.status_code == 200
    assert cur.json()['is_sample'] is True
    assert cur.json()['ats_score'] > 0

    # 2. Upload real DOCX resume
    doc = Document()
    doc.add_paragraph('Priya Verma')
    doc.add_paragraph('SUMMARY: Backend Engineer with Python, FastAPI, Docker, and Pytest.')
    doc.add_paragraph('EXPERIENCE: Reduced API latency by 35% across SQL services.')
    doc.add_paragraph('SKILLS: Python, FastAPI, Docker, SQL, Pytest, Git')
    doc.add_paragraph('EDUCATION: B.Tech Computer Science')
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    up = client.post(
        '/api/resume/upload',
        files={'file': ('priya_resume.docx', buf.getvalue(), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')},
        data={'job_description': 'Looking for Python, FastAPI, Docker, PostgreSQL, Pytest engineer.'},
        headers=headers,
    )
    assert up.status_code == 200
    up_body = up.json()
    assert up_body['is_sample'] is False
    assert 'Python' in up_body['matched_keywords']
    assert 'PostgreSQL' in up_body['missing_keywords']

    # 3. Export PDF and DOCX
    pdf = client.get('/api/resume/export?format=pdf', headers=headers)
    assert pdf.status_code == 200
    assert pdf.content.startswith(b'%PDF')

    docx_exp = client.get('/api/resume/export?format=docx', headers=headers)
    assert docx_exp.status_code == 200
    assert 'wordprocessingml' in docx_exp.headers['content-type']
