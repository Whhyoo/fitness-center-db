from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Hall(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    hall_id: Optional[int] = None
    hall_name: str = Field(..., min_length=1, max_length=100)
    capacity: int = Field(..., ge=1)
    floor_number: int = Field(..., ge=0)
    description: Optional[str] = Field(default=None, max_length=500)
    is_active: bool = True
