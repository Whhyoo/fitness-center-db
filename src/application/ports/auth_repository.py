from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class AuthUser:
    user_id: int
    username: str
    role: str


class AuthRepositoryPort(ABC):
    @abstractmethod
    def authenticate(self, username: str, password: str) -> AuthUser | None:
        ...

    @abstractmethod
    def find_by_username(self, username: str) -> AuthUser | None:
        ...
