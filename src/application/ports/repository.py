from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

T = TypeVar("T")
ID = TypeVar("ID", int, str)


class RepositoryPort(ABC, Generic[T, ID]):
    """Base port for CRUD repository operations."""

    @abstractmethod
    def get_by_id(self, entity_id: ID) -> Optional[T]:
        ...

    @abstractmethod
    def get_all(self) -> list[T]:
        ...

    @abstractmethod
    def create(self, entity: T) -> T:
        ...

    @abstractmethod
    def update(self, entity: T) -> T:
        ...

    @abstractmethod
    def delete(self, entity_id: ID) -> bool:
        ...
