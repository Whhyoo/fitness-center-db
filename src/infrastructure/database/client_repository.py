from __future__ import annotations

from datetime import date
from typing import Any

import pyodbc

from src.application.ports.client_repository import ClientRepositoryPort
from src.domain.entities.client import Client
from src.infrastructure.database.mssql_repository import MSSQLRepository


class ClientRepository(MSSQLRepository[Client], ClientRepositoryPort):
    @property
    def table_name(self) -> str:
        return "Clients"

    @property
    def id_column(self) -> str:
        return "ClientId"

    def _get_entity_id(self, entity: Client) -> int:
        if entity.client_id is None:
            raise ValueError("Client ID is required for update")
        return entity.client_id

    def _row_to_entity(self, row: pyodbc.Row) -> Client:
        data = self._column_map(row)
        return Client(
            client_id=data["ClientId"],
            first_name=data["FirstName"],
            last_name=data["LastName"],
            email=data["Email"],
            phone=data["Phone"],
            date_of_birth=data["DateOfBirth"],
            registration_date=data["RegistrationDate"],
            is_active=bool(data["IsActive"]),
            notes=data.get("Notes"),
        )

    def _entity_to_params(self, entity: Client) -> dict[str, Any]:
        return {
            "FirstName": entity.first_name,
            "LastName": entity.last_name,
            "Email": entity.email,
            "Phone": entity.phone,
            "DateOfBirth": entity.date_of_birth,
            "RegistrationDate": entity.registration_date,
            "IsActive": entity.is_active,
            "Notes": entity.notes,
        }

    def find_by_email(self, email: str) -> Client | None:
        query = f"SELECT * FROM {self.table_name} WHERE Email = ?"
        return self._fetch_one(query, (email,))

    def find_by_registration_date_range(
        self, start_date: date, end_date: date
    ) -> list[Client]:
        query = (
            f"SELECT * FROM {self.table_name} "
            f"WHERE RegistrationDate BETWEEN ? AND ? "
            f"ORDER BY {self.id_column}"
        )
        return self._fetch_all(query, (start_date, end_date))
