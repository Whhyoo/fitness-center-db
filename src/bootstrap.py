"""Application composition root for wiring services to adapters."""

from __future__ import annotations

from src.application.services.auth_service import AuthService
from src.application.services.client_service import ClientService
from src.application.services.report_service import ReportService
from src.application.services.subscription_service import SubscriptionService
from src.application.services.workout_service import WorkoutService
from src.infrastructure.database.auth_repository import AuthRepository
from src.infrastructure.database.client_repository import ClientRepository
from src.infrastructure.database.hall_repository import HallRepository
from src.infrastructure.database.payment_repository import PaymentRepository
from src.infrastructure.database.subscription_repository import SubscriptionRepository
from src.infrastructure.database.trainer_repository import TrainerRepository
from src.infrastructure.database.workout_repository import WorkoutRepository


class ApplicationContainer:
    """Wires infrastructure adapters to application services."""

    def __init__(self) -> None:
        self.client_repository = ClientRepository()
        self.subscription_repository = SubscriptionRepository()
        self.trainer_repository = TrainerRepository()
        self.workout_repository = WorkoutRepository()
        self.hall_repository = HallRepository()
        self.payment_repository = PaymentRepository()
        self.auth_repository = AuthRepository()

        self.client_service = ClientService(self.client_repository)
        self.subscription_service = SubscriptionService(
            self.subscription_repository,
            self.client_repository,
        )
        self.workout_service = WorkoutService(
            self.workout_repository,
            self.trainer_repository,
            self.hall_repository,
        )
        self.report_service = ReportService(
            self.client_repository,
            self.subscription_repository,
            self.payment_repository,
            self.workout_repository,
            self.trainer_repository,
        )
        self.auth_service = AuthService(self.auth_repository)
