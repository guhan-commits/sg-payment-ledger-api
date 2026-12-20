from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field
PaymentRail = Literal["FAST", "GIRO"]
PaymentStatus = Literal["SETTLED", "EXCEPTION", "PENDING_HITL"]
ISOCode = Literal["AC01", "AM04", "DUPL", "RR04"]
class PaymentCreate(BaseModel):
    tx_id: str = Field(..., examples=["SG-FAST-2026-0001"])
    rail: PaymentRail = Field(..., examples=["FAST"])
    amount_sgd: float = Field(..., gt=0, examples=[12500.50])
    status: PaymentStatus = Field(default="SETTLED", examples=["EXCEPTION"])
    iso_code: Optional[ISOCode] = Field(default=None, examples=["AC01"])
    reason: Optional[str] = Field(default=None, examples=["Incorrect account number"])
class PaymentResponse(BaseModel):
    id: int
    tx_id: str
    rail: str
    amount_sgd: float
    status: str
    iso_code: Optional[str]
    reason: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}
