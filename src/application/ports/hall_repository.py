from __future__ import annotations

from abc import abstractmethod

from src.application.ports.repository import RepositoryPort
from src.domain.entities.hall import Hall


class HallRepositoryPort(RepositoryPort[Hall, int]):
    @abstractmethod
    def find_by_name(self, name: str) -> Hall | None:
        ...
