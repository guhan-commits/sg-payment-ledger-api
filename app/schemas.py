from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

PaymentRail = Literal["FAST", "GIRO"]
PaymentStatus = Literal["SETTLED", "EXCEPTION", "PENDING_HITL"]
ISOCode = Literal["AC01", "AM04", "DUPL", "RR04"]


class PaymentCreate(BaseModel):
    """Request contract validated by Pydantic BEFORE touching SQLAlchemy/SQLite."""

    tx_id: str = Field(..., examples=["SG-FAST-2026-0001"])
    rail: PaymentRail = Field(..., examples=["FAST"])
    # Decimal + gt=0 rejects negative/zero values and avoids float precision drift.
    amount_sgd: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2, examples=["12500.50"])
    status: PaymentStatus = Field(default="SETTLED", examples=["EXCEPTION"])
    iso_code: Optional[ISOCode] = Field(default=None, examples=["AC01"])
    reason: Optional[str] = Field(default=None, examples=["Incorrect account number"])


class PaymentResponse(BaseModel):
    """Response contract returned to callers (decoupled from ORM internals)."""

    id: int
    tx_id: str
    rail: str
    amount_sgd: Decimal
    status: str
    iso_code: Optional[str]
    reason: Optional[str]
    created_at: datetime

    # Allows Pydantic v2 to read attributes directly from a SQLAlchemy model instance.
    model_config = ConfigDict(from_attributes=True)