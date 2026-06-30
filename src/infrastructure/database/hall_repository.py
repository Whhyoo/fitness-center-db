from __future__ import annotations

from typing import Any

import pyodbc

from src.application.ports.hall_repository import HallRepositoryPort
from src.domain.entities.hall import Hall
from src.infrastructure.database.mssql_repository import MSSQLRepository


class HallRepository(MSSQLRepository[Hall], HallRepositoryPort):
    @property
    def table_name(self) -> str:
        return "Halls"

    @property
    def id_column(self) -> str:
        return "HallId"

    def _get_entity_id(self, entity: Hall) -> int:
        if entity.hall_id is None:
            raise ValueError("Hall ID is required for update")
        return entity.hall_id

    def _row_to_entity(self, row: pyodbc.Row) -> Hall:
        data = self._column_map(row)
        return Hall(
            hall_id=data["HallId"],
            hall_name=data["HallName"],
            capacity=data["Capacity"],
            floor_number=data["FloorNumber"],
            description=data.get("Description"),
            is_active=bool(data["IsActive"]),
        )

    def _entity_to_params(self, entity: Hall) -> dict[str, Any]:
        return {
            "HallName": entity.hall_name,
            "Capacity": entity.capacity,
            "FloorNumber": entity.floor_number,
            "Description": entity.description,
            "IsActive": entity.is_active,
        }

    def find_by_name(self, name: str) -> Hall | None:
        query = f"SELECT * FROM {self.table_name} WHERE HallName = ?"
        return self._fetch_one(query, (name,))
