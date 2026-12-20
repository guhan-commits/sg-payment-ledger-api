from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, Numeric, String
from app.database import Base


class Payment(Base):
    """ORM table representing a payment record and its ISO 20022 exception state."""

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    # Unique rail transaction ID used for idempotency / duplicate-post protection.
    tx_id = Column(String, unique=True, index=True, nullable=False)
    rail = Column(String, nullable=False)  # FAST or GIRO
    # Exact decimal money (14 total digits, 2 decimal places) instead of binary Float.
    amount_sgd = Column(Numeric(14, 2), nullable=False)
    status = Column(String, nullable=False, default="SETTLED")
    iso_code = Column(String, nullable=True)  # e.g., AC01, AM04, DUPL, RR04
    reason = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))