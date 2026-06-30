from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from src.domain.value_objects.subscription_status import SubscriptionStatus


class Subscription(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    subscription_id: Optional[int] = None
    client_id: int
    membership_type_id: int
    start_date: date
    end_date: date
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE
    sold_by_user_id: Optional[int] = None
