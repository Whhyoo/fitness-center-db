from __future__ import annotations

from src.application.ports.client_repository import ClientRepositoryPort
from src.application.ports.subscription_repository import SubscriptionRepositoryPort
from src.domain.entities.subscription import Subscription
from src.domain.value_objects.subscription_status import SubscriptionStatus


class SubscriptionService:
    def __init__(
        self,
        subscription_repository: SubscriptionRepositoryPort,
        client_repository: ClientRepositoryPort,
    ) -> None:
        self._subscription_repository = subscription_repository
        self._client_repository = client_repository

    def get_subscription(self, subscription_id: int) -> Subscription | None:
        return self._subscription_repository.get_by_id(subscription_id)

    def get_all_subscriptions(self) -> list[Subscription]:
        return self._subscription_repository.get_all()

    def get_client_subscriptions(self, client_id: int) -> list[Subscription]:
        client = self._client_repository.get_by_id(client_id)
        if client is None:
            raise ValueError(f"Client with ID {client_id} not found")
        return self._subscription_repository.find_by_client_id(client_id)

    def create_subscription(self, subscription: Subscription) -> Subscription:
        client = self._client_repository.get_by_id(subscription.client_id)
        if client is None:
            raise ValueError(f"Client with ID {subscription.client_id} not found")
        if subscription.end_date <= subscription.start_date:
            raise ValueError("End date must be after start date")
        return self._subscription_repository.create(subscription)

    def update_subscription(self, subscription: Subscription) -> Subscription:
        if subscription.subscription_id is None:
            raise ValueError("Subscription ID is required for update")
        existing = self._subscription_repository.get_by_id(subscription.subscription_id)
        if existing is None:
            raise ValueError(
                f"Subscription with ID {subscription.subscription_id} not found"
            )
        return self._subscription_repository.update(subscription)

    def cancel_subscription(self, subscription_id: int) -> Subscription:
        subscription = self._subscription_repository.get_by_id(subscription_id)
        if subscription is None:
            raise ValueError(f"Subscription with ID {subscription_id} not found")
        cancelled = subscription.model_copy(
            update={"status": SubscriptionStatus.CANCELLED}
        )
        return self._subscription_repository.update(cancelled)

    def delete_subscription(self, subscription_id: int) -> bool:
        return self._subscription_repository.delete(subscription_id)

    def get_subscriptions_by_status(
        self, status: SubscriptionStatus
    ) -> list[Subscription]:
        return self._subscription_repository.find_by_status(status)
