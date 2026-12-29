from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import os
os.environ["LEDGER_API_KEY"] = "test-key"
from app.database import Base, get_db
from app.main import app

# Isolated in-memory SQLite DB so tests never touch your real payments.db file.
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    """Swap production get_db() for the test session during pytest runs."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
HEADERS = {"X-API-Key": "test-key"}


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_create_payment_and_fetch_highest_exception():
    low_exc = {
        "tx_id": "SG-FAST-2026-0001",
        "rail": "FAST",
        "amount_sgd": "12000.00",
        "status": "EXCEPTION",
        "iso_code": "AC01",
        "reason": "Invalid account",
    }
    high_exc = {
        "tx_id": "SG-FAST-2026-0002",
        "rail": "GIRO",
        "amount_sgd": "85000.50",
        "status": "PENDING_HITL",
        "iso_code": "AM04",
        "reason": "Exceeds SGD 50k threshold",
    }

    assert client.post("/payments", json=low_exc, headers=HEADERS).status_code == 201
    assert client.post("/payments", json=high_exc, headers=HEADERS).status_code == 201

    exceptions_resp = client.get("/payments/exceptions", headers=HEADERS)
    assert exceptions_resp.status_code == 200
    exceptions = exceptions_resp.json()
    assert len(exceptions) == 2

    highest_resp = client.get("/payments/exceptions/highest", headers=HEADERS)
    assert highest_resp.status_code == 200
    highest = highest_resp.json()
    assert highest["tx_id"] == "SG-FAST-2026-0002"
    assert Decimal(highest["amount_sgd"]) == Decimal("85000.50")


def test_missing_api_key_returns_401():
    resp = client.get("/payments/exceptions")
    assert resp.status_code == 401


def test_threshold_boundary():
    for tx_id, amount, expected in [
        ("LIMIT-1", "50000.00", "SETTLED"),
        ("LIMIT-2", "50000.01", "PENDING_HITL"),
    ]:
        body = {"tx_id": tx_id, "rail": "FAST", "amount_sgd": amount}
        res = client.post("/payments", json=body, headers=HEADERS)
        assert res.json()["status"] == expected


def test_duplicate_returns_409():
    body = {"tx_id": "DUP-1", "rail": "FAST", "amount_sgd": "10.00"}
    assert client.post("/payments", json=body, headers=HEADERS).status_code == 201
    assert client.post("/payments", json=body, headers=HEADERS).status_code == 409

def test_three_decimals_rejected():
    body = {"tx_id": "DEC-1", "rail": "FAST", "amount_sgd": "10.129"}
    assert client.post("/payments", json=body, headers=HEADERS).status_code == 422