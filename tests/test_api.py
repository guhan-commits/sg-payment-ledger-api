from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"
def test_create_payment_and_fetch_highest_exception():
    low_exc = {"tx_id": "SG-FAST-2026-0001", "rail": "FAST", "amount_sgd": 12000.0, "status": "EXCEPTION", "iso_code": "AC01", "reason": "Invalid account"}
    high_exc = {"tx_id": "SG-FAST-2026-0002", "rail": "GIRO", "amount_sgd": 85000.0, "status": "PENDING_HITL", "iso_code": "AM04", "reason": "Exceeds SGD 50k threshold"}
    assert client.post("/payments", json=low_exc).status_code == 201
    assert client.post("/payments", json=high_exc).status_code == 201
    assert len(client.get("/payments/exceptions").json()) == 2
    assert client.get("/payments/exceptions/highest").json()["tx_id"] == "SG-FAST-2026-0002"
