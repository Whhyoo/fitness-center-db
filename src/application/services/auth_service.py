from __future__ import annotations

from src.application.ports.auth_repository import AuthRepositoryPort, AuthUser


class AuthService:
    def __init__(self, auth_repository: AuthRepositoryPort) -> None:
        self._repository = auth_repository
        self._current_user: AuthUser | None = None

    def login(self, username: str, password: str) -> AuthUser:
        user = self._repository.authenticate(username, password)
        if user is None:
            raise ValueError("Invalid username or password")
        self._current_user = user
        return user

    def logout(self) -> None:
        self._current_user = None

    @property
    def current_user(self) -> AuthUser | None:
        return self._current_user

    @property
    def is_authenticated(self) -> bool:
        return self._current_user is not None

    def get_user_by_username(self, username: str) -> AuthUser | None:
        return self._repository.find_by_username(username)
