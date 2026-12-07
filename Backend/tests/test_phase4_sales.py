"""Phase 4 automated tests for Sales Report & Analytics Workspace."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = 'sqlite:///./test_phase4.db'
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
    otp = client.post('/auth/send-otp', json={'email': 'phase4@example.com'}).json()
    verify = client.post('/auth/verify-otp', json={'email': 'phase4@example.com', 'code': otp['demo_otp_preview']})
    return {'Authorization': f'Bearer {verify.json()["access_token"]}'}


def test_sales_analytics_upload_and_exports(monkeypatch):
    headers = _auth_headers(monkeypatch)

    # 1. Default sample dataset analytics
    res = client.get('/api/sales/analytics', headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body['is_sample'] is True
    assert body['kpis']['total_revenue'] > 0
    assert len(body['monthly_trend']) >= 4
    assert len(body['top_products']) >= 3
    assert len(body['category_share']) >= 3

    # 2. Upload custom CSV
    csv_bytes = (
        b'date,region,category,product,units_sold,revenue,profit\n'
        b'2026-07-01,North,Electronics,Widget X,10,50000,15000\n'
        b'2026-07-10,South,Software,Cloud Y,5,25000,20000\n'
    )
    up = client.post(
        '/api/sales/upload',
        files={'file': ('july_sales.csv', csv_bytes, 'text/csv')},
        headers=headers,
    )
    assert up.status_code == 200
    up_body = up.json()
    assert up_body['is_sample'] is False
    assert up_body['dataset_name'] == 'july_sales.csv'
    assert up_body['kpis']['total_revenue'] == 75000.0
    assert up_body['kpis']['total_units'] == 15

    # 3. Excel & PDF exports
    xlsx = client.get('/api/sales/export?format=excel', headers=headers)
    assert xlsx.status_code == 200
    assert 'spreadsheetml' in xlsx.headers['content-type']
    assert len(xlsx.content) > 100

    pdf = client.get('/api/sales/export?format=pdf', headers=headers)
    assert pdf.status_code == 200
    assert pdf.headers['content-type'].startswith('application/pdf')
    assert pdf.content.startswith(b'%PDF')

    # 4. Reset back to sample
    rst = client.post('/api/sales/reset-sample', headers=headers)
    assert rst.status_code == 200
    assert rst.json()['is_sample'] is True
