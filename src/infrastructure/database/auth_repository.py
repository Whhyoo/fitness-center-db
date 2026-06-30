from __future__ import annotations

import hashlib

import pyodbc

from src.application.ports.auth_repository import AuthRepositoryPort, AuthUser
from src.infrastructure.config import DatabaseSettings, get_database_settings


class AuthRepository(AuthRepositoryPort):
    def __init__(self, settings: DatabaseSettings | None = None) -> None:
        self._settings = settings or get_database_settings()

    def authenticate(self, username: str, password: str) -> AuthUser | None:
        query = (
            "SELECT UserId, Username, PasswordHash, Role "
            "FROM Users WHERE Username = ? AND IsActive = 1"
        )
        with pyodbc.connect(self._settings.connection_string) as connection:
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            row = cursor.fetchone()
            if row is None:
                return None
            stored_hash = row.PasswordHash
            if stored_hash != self._hash_password(password):
                return None
            return AuthUser(
                user_id=row.UserId,
                username=row.Username,
                role=row.Role,
            )

    def find_by_username(self, username: str) -> AuthUser | None:
        query = (
            "SELECT UserId, Username, Role FROM Users "
            "WHERE Username = ? AND IsActive = 1"
        )
        with pyodbc.connect(self._settings.connection_string) as connection:
            cursor = connection.cursor()
            cursor.execute(query, (username,))
            row = cursor.fetchone()
            if row is None:
                return None
            return AuthUser(
                user_id=row.UserId,
                username=row.Username,
                role=row.Role,
            )

    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
