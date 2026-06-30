from __future__ import annotations

from datetime import date

from src.application.ports.client_repository import ClientRepositoryPort
from src.domain.entities.client import Client


class ClientService:
    def __init__(self, client_repository: ClientRepositoryPort) -> None:
        self._repository = client_repository

    def get_client(self, client_id: int) -> Client | None:
        return self._repository.get_by_id(client_id)

    def get_all_clients(self) -> list[Client]:
        return self._repository.get_all()

    def register_client(self, client: Client) -> Client:
        existing = self._repository.find_by_email(client.email)
        if existing is not None:
            raise ValueError(f"Client with email {client.email} already exists")
        return self._repository.create(client)

    def update_client(self, client: Client) -> Client:
        if client.client_id is None:
            raise ValueError("Client ID is required for update")
        existing = self._repository.get_by_id(client.client_id)
        if existing is None:
            raise ValueError(f"Client with ID {client.client_id} not found")
        return self._repository.update(client)

    def delete_client(self, client_id: int) -> bool:
        return self._repository.delete(client_id)

    def find_clients_by_registration_period(
        self, start_date: date, end_date: date
    ) -> list[Client]:
        return self._repository.find_by_registration_date_range(start_date, end_date)
