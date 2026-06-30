from __future__ import annotations

from abc import abstractmethod

from src.application.ports.repository import RepositoryPort
from src.domain.entities.trainer import Trainer


class TrainerRepositoryPort(RepositoryPort[Trainer, int]):
    @abstractmethod
    def find_by_specialization(self, specialization: str) -> list[Trainer]:
        ...
