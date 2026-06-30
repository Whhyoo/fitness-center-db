from __future__ import annotations

from datetime import datetime

from src.application.ports.client_repository import ClientRepositoryPort
from src.application.ports.payment_repository import PaymentRepositoryPort
from src.application.ports.subscription_repository import SubscriptionRepositoryPort
from src.application.ports.trainer_repository import TrainerRepositoryPort
from src.application.ports.workout_repository import WorkoutRepositoryPort
from src.domain.value_objects.subscription_status import SubscriptionStatus


class ReportService:
    def __init__(
        self,
        client_repository: ClientRepositoryPort,
        subscription_repository: SubscriptionRepositoryPort,
        payment_repository: PaymentRepositoryPort,
        workout_repository: WorkoutRepositoryPort,
        trainer_repository: TrainerRepositoryPort,
    ) -> None:
        self._client_repository = client_repository
        self._subscription_repository = subscription_repository
        self._payment_repository = payment_repository
        self._workout_repository = workout_repository
        self._trainer_repository = trainer_repository

    def get_membership_summary(self) -> dict[str, int]:
        subscriptions = self._subscription_repository.get_all()
        summary: dict[str, int] = {status.value: 0 for status in SubscriptionStatus}
        for subscription in subscriptions:
            summary[subscription.status.value] += 1
        return summary

    def get_revenue_report(
        self, start_date: datetime, end_date: datetime
    ) -> dict[str, float]:
        total_revenue = self._payment_repository.get_total_revenue(start_date, end_date)
        payments = self._payment_repository.find_by_date_range(start_date, end_date)
        return {
            "total_revenue": total_revenue,
            "payment_count": float(len(payments)),
            "average_payment": total_revenue / len(payments) if payments else 0.0,
        }

    def get_client_count(self) -> int:
        return len(self._client_repository.get_all())

    def get_trainer_count(self) -> int:
        return len(self._trainer_repository.get_all())

    def get_workout_count(self) -> int:
        return len(self._workout_repository.get_all())

    def get_active_subscriptions_count(self) -> int:
        active = self._subscription_repository.find_by_status(SubscriptionStatus.ACTIVE)
        return len(active)
