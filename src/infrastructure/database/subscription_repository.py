from __future__ import annotations

from typing import Any

import pyodbc

from src.application.ports.subscription_repository import SubscriptionRepositoryPort
from src.domain.entities.subscription import Subscription
from src.domain.value_objects.subscription_status import SubscriptionStatus
from src.infrastructure.database.mssql_repository import MSSQLRepository


class SubscriptionRepository(
    MSSQLRepository[Subscription], SubscriptionRepositoryPort
):
    @property
    def table_name(self) -> str:
        return "Subscriptions"

    @property
    def id_column(self) -> str:
        return "SubscriptionId"

    def _get_entity_id(self, entity: Subscription) -> int:
        if entity.subscription_id is None:
            raise ValueError("Subscription ID is required for update")
        return entity.subscription_id

    def _row_to_entity(self, row: pyodbc.Row) -> Subscription:
        data = self._column_map(row)
        return Subscription(
            subscription_id=data["SubscriptionId"],
            client_id=data["ClientId"],
            membership_type_id=data["MembershipTypeId"],
            start_date=data["StartDate"],
            end_date=data["EndDate"],
            status=SubscriptionStatus(data["Status"]),
            sold_by_user_id=data.get("SoldByUserId"),
        )

    def _entity_to_params(self, entity: Subscription) -> dict[str, Any]:
        return {
            "ClientId": entity.client_id,
            "MembershipTypeId": entity.membership_type_id,
            "StartDate": entity.start_date,
            "EndDate": entity.end_date,
            "Status": entity.status.value,
            "SoldByUserId": entity.sold_by_user_id,
        }

    def find_by_client_id(self, client_id: int) -> list[Subscription]:
        query = (
            f"SELECT * FROM {self.table_name} WHERE ClientId = ? "
            f"ORDER BY {self.id_column}"
        )
        return self._fetch_all(query, (client_id,))

    def find_by_status(self, status: SubscriptionStatus) -> list[Subscription]:
        query = (
            f"SELECT * FROM {self.table_name} WHERE Status = ? "
            f"ORDER BY {self.id_column}"
        )
        return self._fetch_all(query, (status.value,))
