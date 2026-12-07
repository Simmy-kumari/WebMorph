"""Phase 2 Review Tests: Intent Detection, Validation, Clarification, Context & History."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.intent_engine import WORKSPACE_RECIPES, build_adaptive_ui_config
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase2_review.db'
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
    otp = client.post('/auth/send-otp', json={'email': 'p2review@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'p2review@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_all_seven_intents_themes_and_components(monkeypatch):
    # Mock Gemini off so deterministic fallback runs
    monkeypatch.setattr('app.intent_engine._classify_with_gemini', lambda *_args: None)

    cases = [
        ('Find the best laptop under 60000', 'PRODUCT_SEARCH'),
        ('Compare two smartphones', 'PRODUCT_COMPARISON'),
        ('Analyse my sales report', 'SALES_REPORT'),
        ('Teach me Python in 30 days', 'LEARNING'),
        ('Prepare me for a data analyst role', 'CAREER_GUIDANCE'),
        ('Improve my resume for a software job', 'RESUME_OPTIMIZATION'),
        ('Hello there', 'GENERAL_ASSISTANCE'),
    ]
    for prompt, expected_intent in cases:
        cfg = build_adaptive_ui_config(prompt, {'device': 'desktop'})
        recipe = WORKSPACE_RECIPES[expected_intent]
        assert cfg['intent'] == expected_intent
        assert cfg['theme'] == recipe['theme']
        assert cfg['approved_components'] == recipe['components']


def test_unknown_and_unrelated_component_rejection(monkeypatch):
    monkeypatch.setattr(
        'app.intent_engine._classify_with_gemini',
        lambda *_args: {
            'intent': 'PRODUCT_SEARCH',
            'confidence': 0.9,
            'user_goal': 'Find laptop',
            'approved_components': ['evil_script', 'bar_chart', 'search_filters'],
            'explanation': 'Mocked Gemini output',
            'source': 'gemini',
        },
    )
    cfg = build_adaptive_ui_config('Find a laptop', {'device': 'desktop'})
    assert 'evil_script' not in cfg['approved_components']
    assert 'bar_chart' not in cfg['approved_components']
    for required in WORKSPACE_RECIPES['PRODUCT_SEARCH']['components']:
        assert required in cfg['approved_components']


def test_low_confidence_clarification_and_mobile_density(monkeypatch):
    monkeypatch.setattr(
        'app.intent_engine._classify_with_gemini',
        lambda *_args: {
            'intent': 'LEARNING',
            'confidence': 0.4,
            'user_goal': 'Help me',
            'approved_components': ['learning_roadmap'],
            'explanation': 'Low confidence',
            'clarification_question': 'Which topic do you want to learn?',
            'source': 'gemini',
        },
    )
    cfg = build_adaptive_ui_config('Help me', {'device': 'mobile'})
    assert cfg['needs_clarification'] is True
    assert cfg['clarification_question'] == 'Which topic do you want to learn?'
    assert len(cfg['clarification_options']) >= 2
    assert 'clarification_card' in cfg['approved_components']
    assert cfg['density'] == 'compact'


def test_product_search_to_comparison_context_and_history(monkeypatch):
    monkeypatch.setattr('app.intent_engine._classify_with_gemini', lambda *_args: None)
    headers = _auth_headers(monkeypatch)

    # 1. Initial product search
    r1 = client.post(
        '/api/intent/execute',
        json={'prompt': 'Find laptops under ₹50,000', 'context': {'device': 'desktop'}},
        headers=headers,
    )
    assert r1.status_code == 200
    d1 = r1.json()['data']
    chosen_ids = [p['id'] for p in d1['products'][:2]]

    # 2. Follow-up comparison with preserved context (and an invalid ID that must be filtered out)
    r2 = client.post(
        '/api/intent/execute',
        json={
            'prompt': 'Compare those laptops based on battery life',
            'context': {
                'device': 'desktop',
                'workspace_context': {
                    'previous_intent': 'PRODUCT_SEARCH',
                    'category': 'laptop',
                    'budget': 50000,
                    'selected_product_ids': [*chosen_ids, 'fake-injected-id'],
                },
            },
        },
        headers=headers,
    )
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2['config']['intent'] == 'PRODUCT_COMPARISON'
    assert body2['config']['extracted_requirements']['budget'] == 50000
    assert body2['data']['selected_product_ids'] == chosen_ids
    assert 'fake-injected-id' not in body2['data']['selected_product_ids']

    # 3. History persistence
    hist = client.get('/api/history', headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) >= 2
