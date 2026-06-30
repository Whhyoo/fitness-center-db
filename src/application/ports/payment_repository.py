from __future__ import annotations

from abc import abstractmethod
from datetime import date, datetime

from src.application.ports.repository import RepositoryPort
from src.domain.entities.payment import Payment


class PaymentRepositoryPort(RepositoryPort[Payment, int]):
    @abstractmethod
    def find_by_subscription_id(self, subscription_id: int) -> list[Payment]:
        ...

    @abstractmethod
    def find_by_client_id(self, client_id: int) -> list[Payment]:
        ...

    @abstractmethod
    def find_by_date_range(
        self, start_date: datetime, end_date: datetime
    ) -> list[Payment]:
        ...

    @abstractmethod
    def get_total_revenue(
        self, start_date: datetime, end_date: datetime
    ) -> float:
        ...
