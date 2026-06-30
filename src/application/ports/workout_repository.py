from __future__ import annotations

from abc import abstractmethod
from datetime import datetime

from src.application.ports.repository import RepositoryPort
from src.domain.entities.workout import Workout


class WorkoutRepositoryPort(RepositoryPort[Workout, int]):
    @abstractmethod
    def find_by_trainer_id(self, trainer_id: int) -> list[Workout]:
        ...

    @abstractmethod
    def find_by_hall_id(self, hall_id: int) -> list[Workout]:
        ...

    @abstractmethod
    def find_by_date_range(
        self, start: datetime, end: datetime
    ) -> list[Workout]:
        ...
