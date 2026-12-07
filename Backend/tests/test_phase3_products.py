"""Phase 3 automated tests for Product Search, Comparison & Transparent Recommendation."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase3.db'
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
    otp = client.post('/auth/send-otp', json={'email': 'phase3@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'phase3@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_product_search_compare_and_recommend(monkeypatch):
    headers = _auth_headers(monkeypatch)

    search = client.get('/api/products/search?category=laptop&max_price=60000', headers=headers)
    assert search.status_code == 200
    products = search.json()['products']
    assert len(products) >= 2
    assert all(p['price'] <= 60000 for p in products)

    comp = client.post(
        '/api/products/compare',
        json={'product_ids': ['aster-book-14', 'kestrel-dev-15']},
        headers=headers,
    )
    assert comp.status_code == 200
    assert len(comp.json()['products']) == 2

    rec = client.post(
        '/api/products/recommend',
        json={'category': 'laptop', 'budget': 60000, 'purpose': 'programming'},
        headers=headers,
    )
    assert rec.status_code == 200
    assert rec.json()['best_budget']['price'] <= 60000
