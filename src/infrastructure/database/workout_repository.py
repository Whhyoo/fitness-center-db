from __future__ import annotations

from datetime import datetime
from typing import Any

import pyodbc

from src.application.ports.workout_repository import WorkoutRepositoryPort
from src.domain.entities.workout import Workout
from src.domain.value_objects.workout_status import WorkoutStatus
from src.infrastructure.database.mssql_repository import MSSQLRepository


class WorkoutRepository(MSSQLRepository[Workout], WorkoutRepositoryPort):
    @property
    def table_name(self) -> str:
        return "Workouts"

    @property
    def id_column(self) -> str:
        return "WorkoutId"

    def _get_entity_id(self, entity: Workout) -> int:
        if entity.workout_id is None:
            raise ValueError("Workout ID is required for update")
        return entity.workout_id

    def _row_to_entity(self, row: pyodbc.Row) -> Workout:
        data = self._column_map(row)
        return Workout(
            workout_id=data["WorkoutId"],
            workout_type_id=data["WorkoutTypeId"],
            trainer_id=data["TrainerId"],
            hall_id=data["HallId"],
            scheduled_start=data["ScheduledStart"],
            scheduled_end=data["ScheduledEnd"],
            status=WorkoutStatus(data["Status"]),
            notes=data.get("Notes"),
        )

    def _entity_to_params(self, entity: Workout) -> dict[str, Any]:
        return {
            "WorkoutTypeId": entity.workout_type_id,
            "TrainerId": entity.trainer_id,
            "HallId": entity.hall_id,
            "ScheduledStart": entity.scheduled_start,
            "ScheduledEnd": entity.scheduled_end,
            "Status": entity.status.value,
            "Notes": entity.notes,
        }

    def find_by_trainer_id(self, trainer_id: int) -> list[Workout]:
        query = (
            f"SELECT * FROM {self.table_name} WHERE TrainerId = ? "
            f"ORDER BY ScheduledStart"
        )
        return self._fetch_all(query, (trainer_id,))

    def find_by_hall_id(self, hall_id: int) -> list[Workout]:
        query = (
            f"SELECT * FROM {self.table_name} WHERE HallId = ? "
            f"ORDER BY ScheduledStart"
        )
        return self._fetch_all(query, (hall_id,))

    def find_by_date_range(
        self, start: datetime, end: datetime
    ) -> list[Workout]:
        query = (
            f"SELECT * FROM {self.table_name} "
            f"WHERE ScheduledStart >= ? AND ScheduledEnd <= ? "
            f"ORDER BY ScheduledStart"
        )
        return self._fetch_all(query, (start, end))
