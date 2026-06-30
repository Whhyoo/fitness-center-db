from __future__ import annotations

from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Trainer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    trainer_id: Optional[int] = None
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=20)
    specialization: str = Field(..., min_length=1, max_length=200)
    hire_date: date
    is_active: bool = True
