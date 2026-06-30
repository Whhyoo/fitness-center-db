from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from src.domain.value_objects.payment_status import PaymentStatus


class Payment(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    payment_id: Optional[int] = None
    subscription_id: int
    amount: float = Field(..., gt=0)
    payment_date: datetime
    payment_method: str = Field(..., min_length=1, max_length=30)
    status: PaymentStatus = PaymentStatus.COMPLETED
    processed_by_user_id: Optional[int] = None
    notes: Optional[str] = Field(default=None, max_length=500)
