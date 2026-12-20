from typing import List
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app import models, schemas
from app.database import Base, engine, get_db
Base.metadata.create_all(bind=engine)
app = FastAPI(title="Singapore Payment Ledger ^& Exception API", version="1.0.0")
@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "sg-payment-ledger-api"}
@app.post("/payments", response_model=schemas.PaymentResponse, status_code=status.HTTP_201_CREATED, tags=["Payments"])
def create_payment(payload: schemas.PaymentCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Payment).filter(models.Payment.tx_id == payload.tx_id).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Transaction '{payload.tx_id}' already exists.")
    payment = models.Payment(**payload.model_dump())
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment
@app.get("/payments/exceptions", response_model=List[schemas.PaymentResponse], tags=["Exceptions"])
def list_exceptions(db: Session = Depends(get_db)):
    return db.query(models.Payment).filter(models.Payment.status.in_(["EXCEPTION", "PENDING_HITL"])).order_by(desc(models.Payment.created_at)).all()
@app.get("/payments/exceptions/highest", response_model=schemas.PaymentResponse, tags=["Exceptions"])
def get_highest_value_exception(db: Session = Depends(get_db)):
    highest = db.query(models.Payment).filter(models.Payment.status.in_(["EXCEPTION", "PENDING_HITL"])).order_by(desc(models.Payment.amount_sgd)).first()
    if not highest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No pending exceptions found.")
    return highest
