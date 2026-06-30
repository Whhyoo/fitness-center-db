from __future__ import annotations

from typing import Any

import pyodbc

from src.application.ports.trainer_repository import TrainerRepositoryPort
from src.domain.entities.trainer import Trainer
from src.infrastructure.database.mssql_repository import MSSQLRepository


class TrainerRepository(MSSQLRepository[Trainer], TrainerRepositoryPort):
    @property
    def table_name(self) -> str:
        return "Trainers"

    @property
    def id_column(self) -> str:
        return "TrainerId"

    def _get_entity_id(self, entity: Trainer) -> int:
        if entity.trainer_id is None:
            raise ValueError("Trainer ID is required for update")
        return entity.trainer_id

    def _row_to_entity(self, row: pyodbc.Row) -> Trainer:
        data = self._column_map(row)
        return Trainer(
            trainer_id=data["TrainerId"],
            first_name=data["FirstName"],
            last_name=data["LastName"],
            email=data["Email"],
            phone=data["Phone"],
            specialization=data["Specialization"],
            hire_date=data["HireDate"],
            is_active=bool(data["IsActive"]),
        )

    def _entity_to_params(self, entity: Trainer) -> dict[str, Any]:
        return {
            "FirstName": entity.first_name,
            "LastName": entity.last_name,
            "Email": entity.email,
            "Phone": entity.phone,
            "Specialization": entity.specialization,
            "HireDate": entity.hire_date,
            "IsActive": entity.is_active,
        }

    def find_by_specialization(self, specialization: str) -> list[Trainer]:
        query = (
            f"SELECT * FROM {self.table_name} WHERE Specialization = ? "
            f"ORDER BY {self.id_column}"
        )
        return self._fetch_all(query, (specialization,))
