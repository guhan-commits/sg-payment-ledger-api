from typing import List
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app import models, schemas
from app.auth import verify_api_key
from app.database import Base, engine, get_db

# Creates tables on startup if missing (demo convenience; real banks use Alembic migrations).
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Singapore Payment Ledger & Exception API", version="1.0.0")


@app.get("/health", tags=["System"])
def health_check():
    """Simple liveness endpoint for local checks and container health probes."""
    return {"status": "ok", "service": "sg-payment-ledger-api"}


@app.post(
    "/payments",
    response_model=schemas.PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Payments"],
    dependencies=[Depends(verify_api_key)],
)
def create_payment(payload: schemas.PaymentCreate, db: Session = Depends(get_db)):
    """Persist a payment idempotently; return 409 if tx_id was already processed."""
    existing = db.query(models.Payment).filter(models.Payment.tx_id == payload.tx_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Transaction '{payload.tx_id}' already exists.",
        )



    # payload.model_dump() passes validated Python types (including Decimal) into ORM.
    data = payload.model_dump()
    if data["amount_sgd"] > 50000:
        data["status"] = "PENDING_HITL"
    payment = models.Payment(**data)

    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


@app.get(
    "/payments/exceptions",
    response_model=List[schemas.PaymentResponse],
    tags=["Exceptions"],
    dependencies=[Depends(verify_api_key)],
)
def list_exceptions(db: Session = Depends(get_db)):
    """Return all payments needing review/escalation, newest first."""
    return (
        db.query(models.Payment)
        .filter(models.Payment.status.in_(["EXCEPTION", "PENDING_HITL"]))
        .order_by(desc(models.Payment.created_at))
        .all()
    )


@app.get(
    "/payments/exceptions/highest",
    response_model=schemas.PaymentResponse,
    tags=["Exceptions"],
    dependencies=[Depends(verify_api_key)],
)
def get_highest_value_exception(db: Session = Depends(get_db)):
    """Return the single highest-value pending exception (404 if the queue is empty)."""
    highest = (
        db.query(models.Payment)
        .filter(models.Payment.status.in_(["EXCEPTION", "PENDING_HITL"]))
        .order_by(desc(models.Payment.amount_sgd))
        .first()
    )
    if not highest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No pending exceptions found.",
        )
    return highest