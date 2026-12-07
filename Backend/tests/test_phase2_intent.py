"""Phase 2 automated tests for FastAPI Intent Detection & Adaptive UI Engine."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.intent_engine import build_adaptive_ui_config
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase2.db'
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


def test_intent_engine_all_seven_intents():
    cases = [
        ('Find the best laptop under ₹70,000', 'PRODUCT_SEARCH', 'product_workspace'),
        ('Compare two smartphones', 'PRODUCT_COMPARISON', 'product_workspace'),
        ('Analyse my sales report', 'SALES_REPORT', 'sales_workspace'),
        ('Teach me Python in 30 days', 'LEARNING', 'learning_workspace'),
        ('Prepare me for a data analyst role', 'CAREER_GUIDANCE', 'career_workspace'),
        ('Improve my resume for a software developer job', 'RESUME_OPTIMIZATION', 'resume_workspace'),
        ('Hello there', 'GENERAL_ASSISTANCE', 'general_workspace'),
    ]
    for prompt, expected_intent, expected_ws in cases:
        cfg = build_adaptive_ui_config(prompt, {'device': 'desktop'})
        assert cfg['intent'] == expected_intent
        assert cfg['selected_workspace'] == expected_ws


def test_protected_intent_execute_and_history():
    # Requires auth
    assert client.post('/api/intent/analyze', json={'prompt': 'Compare two smartphones'}).status_code == 401

    otp = client.post('/auth/send-otp', json={'email': 'phase2@example.com'}).json()
    code = otp.get('demo_otp_preview')
    if code:
        verify = client.post('/auth/verify-otp', json={'email': 'phase2@example.com', 'code': code})
        token = verify.json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}

        res = client.post(
            '/api/intent/execute',
            json={'prompt': 'Find the best laptop under ₹70,000', 'context': {'device': 'mobile'}},
            headers=headers,
        )
        assert res.status_code == 200
        assert res.json()['config']['intent'] == 'PRODUCT_SEARCH'
        assert res.json()['config']['density'] == 'compact'
        assert res.json()['config']['extracted_requirements']['budget'] == 70000

        hist = client.get('/api/history', headers=headers)
        assert hist.status_code == 200
        assert len(hist.json()) == 1
