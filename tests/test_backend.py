"""Integration tests against FitnessCenter database."""

from __future__ import annotations

from datetime import datetime

import pytest

from src.bootstrap import ApplicationContainer


@pytest.fixture
def container() -> ApplicationContainer:
    return ApplicationContainer()


def test_database_connection(container: ApplicationContainer) -> None:
    clients = container.client_service.get_all_clients()
    assert len(clients) >= 1


def test_authentication(container: ApplicationContainer) -> None:
    user = container.auth_service.login("admin", "admin123")
    assert user.username == "admin"
    assert user.role == "admin"
    container.auth_service.logout()
    assert not container.auth_service.is_authenticated


def test_invalid_login(container: ApplicationContainer) -> None:
    with pytest.raises(ValueError, match="Invalid username or password"):
        container.auth_service.login("admin", "wrong")


def test_revenue_report(container: ApplicationContainer) -> None:
    report = container.report_service.get_revenue_report(
        datetime(2024, 1, 1),
        datetime.now(),
    )
    assert report["total_revenue"] >= 0
    assert report["payment_count"] >= 0
