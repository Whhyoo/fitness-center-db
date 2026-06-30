from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import Any, Generator, Generic, TypeVar

import pyodbc

from src.infrastructure.config import DatabaseSettings, get_database_settings

T = TypeVar("T")


class MSSQLRepository(ABC, Generic[T]):
    """Base MSSQL repository providing connection management and CRUD helpers."""

    def __init__(self, settings: DatabaseSettings | None = None) -> None:
        self._settings = settings or get_database_settings()

    @property
    @abstractmethod
    def table_name(self) -> str:
        ...

    @property
    @abstractmethod
    def id_column(self) -> str:
        ...

    @abstractmethod
    def _row_to_entity(self, row: pyodbc.Row) -> T:
        ...

    @abstractmethod
    def _entity_to_params(self, entity: T) -> dict[str, Any]:
        ...

    @contextmanager
    def _connection(self) -> Generator[pyodbc.Connection, None, None]:
        connection = pyodbc.connect(self._settings.connection_string)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_by_id(self, entity_id: int) -> T | None:
        query = f"SELECT * FROM {self.table_name} WHERE {self.id_column} = ?"
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, (entity_id,))
            row = cursor.fetchone()
            return self._row_to_entity(row) if row else None

    def get_all(self) -> list[T]:
        query = f"SELECT * FROM {self.table_name} ORDER BY {self.id_column}"
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query)
            return [self._row_to_entity(row) for row in cursor.fetchall()]

    def create(self, entity: T) -> T:
        params = self._entity_to_params(entity)
        columns = ", ".join(params.keys())
        placeholders = ", ".join("?" for _ in params)
        query = (
            f"INSERT INTO {self.table_name} ({columns}) "
            f"OUTPUT INSERTED.* "
            f"VALUES ({placeholders})"
        )
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, tuple(params.values()))
            row = cursor.fetchone()
            if row is None:
                raise RuntimeError(f"Failed to create entity in {self.table_name}")
            return self._row_to_entity(row)

    def update(self, entity: T) -> T:
        entity_id = self._get_entity_id(entity)
        params = self._entity_to_params(entity)
        set_clause = ", ".join(f"{column} = ?" for column in params)
        query = (
            f"UPDATE {self.table_name} SET {set_clause} "
            f"OUTPUT INSERTED.* "
            f"WHERE {self.id_column} = ?"
        )
        values = tuple(params.values()) + (entity_id,)
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, values)
            row = cursor.fetchone()
            if row is None:
                raise RuntimeError(
                    f"Entity with {self.id_column}={entity_id} not found in "
                    f"{self.table_name}"
                )
            return self._row_to_entity(row)

    def delete(self, entity_id: int) -> bool:
        query = f"DELETE FROM {self.table_name} WHERE {self.id_column} = ?"
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, (entity_id,))
            return cursor.rowcount > 0

    def _fetch_all(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> list[T]:
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, params)
            return [self._row_to_entity(row) for row in cursor.fetchall()]

    def _fetch_one(
        self, query: str, params: tuple[Any, ...] = ()
    ) -> T | None:
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return self._row_to_entity(row) if row else None

    def _fetch_scalar(
        self, query: str, params: tuple[Any, ...] = (), default: Any = None
    ) -> Any:
        with self._connection() as connection:
            cursor = connection.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return row[0] if row and row[0] is not None else default

    @abstractmethod
    def _get_entity_id(self, entity: T) -> int:
        ...

    @staticmethod
    def _column_map(row: pyodbc.Row) -> dict[str, Any]:
        return {
            column[0]: row[index]
            for index, column in enumerate(row.cursor_description)
        }
