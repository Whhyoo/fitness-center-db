from __future__ import annotations

from abc import abstractmethod

from src.application.ports.repository import RepositoryPort
from src.domain.entities.subscription import Subscription
from src.domain.value_objects.subscription_status import SubscriptionStatus


class SubscriptionRepositoryPort(RepositoryPort[Subscription, int]):
    @abstractmethod
    def find_by_client_id(self, client_id: int) -> list[Subscription]:
        ...

    @abstractmethod
    def find_by_status(self, status: SubscriptionStatus) -> list[Subscription]:
        ...
