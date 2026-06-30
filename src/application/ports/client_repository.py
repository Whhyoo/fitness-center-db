from __future__ import annotations

from abc import abstractmethod
from datetime import date

from src.application.ports.repository import RepositoryPort
from src.domain.entities.client import Client


class ClientRepositoryPort(RepositoryPort[Client, int]):
    @abstractmethod
    def find_by_email(self, email: str) -> Client | None:
        ...

    @abstractmethod
    def find_by_registration_date_range(
        self, start_date: date, end_date: date
    ) -> list[Client]:
        ...
