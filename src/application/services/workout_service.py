from __future__ import annotations

from datetime import datetime

from src.application.ports.hall_repository import HallRepositoryPort
from src.application.ports.trainer_repository import TrainerRepositoryPort
from src.application.ports.workout_repository import WorkoutRepositoryPort
from src.domain.entities.workout import Workout


class WorkoutService:
    def __init__(
        self,
        workout_repository: WorkoutRepositoryPort,
        trainer_repository: TrainerRepositoryPort,
        hall_repository: HallRepositoryPort,
    ) -> None:
        self._workout_repository = workout_repository
        self._trainer_repository = trainer_repository
        self._hall_repository = hall_repository

    def get_workout(self, workout_id: int) -> Workout | None:
        return self._workout_repository.get_by_id(workout_id)

    def get_all_workouts(self) -> list[Workout]:
        return self._workout_repository.get_all()

    def create_workout(self, workout: Workout) -> Workout:
        self._validate_references(workout)
        if workout.scheduled_end <= workout.scheduled_start:
            raise ValueError("Scheduled end must be after scheduled start")
        return self._workout_repository.create(workout)

    def update_workout(self, workout: Workout) -> Workout:
        if workout.workout_id is None:
            raise ValueError("Workout ID is required for update")
        existing = self._workout_repository.get_by_id(workout.workout_id)
        if existing is None:
            raise ValueError(f"Workout with ID {workout.workout_id} not found")
        self._validate_references(workout)
        if workout.scheduled_end <= workout.scheduled_start:
            raise ValueError("Scheduled end must be after scheduled start")
        return self._workout_repository.update(workout)

    def delete_workout(self, workout_id: int) -> bool:
        return self._workout_repository.delete(workout_id)

    def get_workouts_by_trainer(self, trainer_id: int) -> list[Workout]:
        trainer = self._trainer_repository.get_by_id(trainer_id)
        if trainer is None:
            raise ValueError(f"Trainer with ID {trainer_id} not found")
        return self._workout_repository.find_by_trainer_id(trainer_id)

    def get_workouts_by_hall(self, hall_id: int) -> list[Workout]:
        hall = self._hall_repository.get_by_id(hall_id)
        if hall is None:
            raise ValueError(f"Hall with ID {hall_id} not found")
        return self._workout_repository.find_by_hall_id(hall_id)

    def get_workouts_in_period(
        self, start: datetime, end: datetime
    ) -> list[Workout]:
        return self._workout_repository.find_by_date_range(start, end)

    def _validate_references(self, workout: Workout) -> None:
        trainer = self._trainer_repository.get_by_id(workout.trainer_id)
        if trainer is None:
            raise ValueError(f"Trainer with ID {workout.trainer_id} not found")
        hall = self._hall_repository.get_by_id(workout.hall_id)
        if hall is None:
            raise ValueError(f"Hall with ID {workout.hall_id} not found")
