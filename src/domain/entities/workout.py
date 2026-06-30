from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from src.domain.value_objects.workout_status import WorkoutStatus


class Workout(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    workout_id: Optional[int] = None
    workout_type_id: int
    trainer_id: int
    hall_id: int
    scheduled_start: datetime
    scheduled_end: datetime
    status: WorkoutStatus = WorkoutStatus.SCHEDULED
    notes: Optional[str] = Field(default=None, max_length=500)
