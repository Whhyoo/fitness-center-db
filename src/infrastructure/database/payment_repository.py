from __future__ import annotations

from datetime import datetime
from typing import Any

import pyodbc

from src.application.ports.payment_repository import PaymentRepositoryPort
from src.domain.entities.payment import Payment
from src.domain.value_objects.payment_status import PaymentStatus
from src.infrastructure.database.mssql_repository import MSSQLRepository


class PaymentRepository(MSSQLRepository[Payment], PaymentRepositoryPort):
    @property
    def table_name(self) -> str:
        return "Payments"

    @property
    def id_column(self) -> str:
        return "PaymentId"

    def _get_entity_id(self, entity: Payment) -> int:
        if entity.payment_id is None:
            raise ValueError("Payment ID is required for update")
        return entity.payment_id

    def _row_to_entity(self, row: pyodbc.Row) -> Payment:
        data = self._column_map(row)
        return Payment(
            payment_id=data["PaymentId"],
            subscription_id=data["SubscriptionId"],
            amount=float(data["Amount"]),
            payment_date=data["PaymentDate"],
            payment_method=data["PaymentMethod"],
            status=PaymentStatus(data["Status"]),
            processed_by_user_id=data.get("ProcessedByUserId"),
            notes=data.get("Notes"),
        )

    def _entity_to_params(self, entity: Payment) -> dict[str, Any]:
        return {
            "SubscriptionId": entity.subscription_id,
            "Amount": entity.amount,
            "PaymentDate": entity.payment_date,
            "PaymentMethod": entity.payment_method,
            "Status": entity.status.value,
            "ProcessedByUserId": entity.processed_by_user_id,
            "Notes": entity.notes,
        }

    def find_by_subscription_id(self, subscription_id: int) -> list[Payment]:
        query = (
            f"SELECT * FROM {self.table_name} WHERE SubscriptionId = ? "
            f"ORDER BY PaymentDate DESC"
        )
        return self._fetch_all(query, (subscription_id,))

    def find_by_client_id(self, client_id: int) -> list[Payment]:
        query = (
            f"SELECT p.* FROM {self.table_name} AS p "
            f"INNER JOIN Subscriptions AS s ON p.SubscriptionId = s.SubscriptionId "
            f"WHERE s.ClientId = ? "
            f"ORDER BY p.PaymentDate DESC"
        )
        return self._fetch_all(query, (client_id,))

    def find_by_date_range(
        self, start_date: datetime, end_date: datetime
    ) -> list[Payment]:
        query = (
            f"SELECT * FROM {self.table_name} "
            f"WHERE PaymentDate BETWEEN ? AND ? "
            f"ORDER BY PaymentDate"
        )
        return self._fetch_all(query, (start_date, end_date))

    def get_total_revenue(
        self, start_date: datetime, end_date: datetime
    ) -> float:
        query = (
            f"SELECT COALESCE(SUM(Amount), 0) FROM {self.table_name} "
            f"WHERE PaymentDate BETWEEN ? AND ? AND Status = ?"
        )
        return float(
            self._fetch_scalar(
                query,
                (start_date, end_date, PaymentStatus.COMPLETED.value),
                default=0.0,
            )
        )
