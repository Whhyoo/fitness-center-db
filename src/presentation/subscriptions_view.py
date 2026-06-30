"""Subscription sales and management screen."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.domain.entities.subscription import Subscription
from src.domain.value_objects.subscription_status import SubscriptionStatus
from src.presentation import theme as t
from src.presentation.widgets import (
    FormField,
    PageHeader,
    TableFrame,
    ask_confirm,
    fetch_rows,
    show_error,
    show_info,
)

_STATUS_LABELS = {
    SubscriptionStatus.ACTIVE: "Активный",
    SubscriptionStatus.EXPIRED: "Истёкший",
    SubscriptionStatus.CANCELLED: "Отменён",
    SubscriptionStatus.SUSPENDED: "Приостановлен",
}


class SubscriptionsView(ctk.CTkFrame):
    """Sell subscriptions and view the subscription list."""

    def __init__(self, master: Any, container: ApplicationContainer) -> None:
        super().__init__(master, fg_color=t.BG_MAIN)
        self._container = container
        self._subscriptions: list[Subscription] = []
        self._clients_map: dict[str, int] = {}
        self._types_map: dict[str, dict[str, Any]] = {}

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        PageHeader(
            self,
            title="Абонементы",
            subtitle="Продажа и управление абонементами клиентов",
            action_text="Обновить",
            on_action=self.refresh,
        ).grid(row=0, column=0, columnspan=2, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        self._table = TableFrame(
            self,
            columns=["ID", "Клиент", "Тип", "Начало", "Окончание", "Статус"],
            column_weights=[1, 3, 2, 2, 2, 2],
            on_select=self._on_row_select,
        )
        self._table.grid(row=1, column=0, sticky="nsew", padx=(t.PADDING, t.PADDING_SM), pady=t.PADDING)

        form_panel = ctk.CTkFrame(
            self,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        form_panel.grid(row=1, column=1, sticky="nsew", padx=(t.PADDING_SM, t.PADDING), pady=t.PADDING)
        form_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form_panel,
            text="Продать абонемент",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        fields = ctk.CTkFrame(form_panel, fg_color="transparent")
        fields.grid(row=1, column=0, sticky="ew", padx=t.PADDING)
        fields.grid_columnconfigure(0, weight=1)

        self._client_field = FormField(fields, "Клиент", field_type="combobox", values=[])
        self._client_field.grid(row=0, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._type_field = FormField(fields, "Тип абонемента", field_type="combobox", values=[])
        self._type_field.grid(row=1, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._start_date = FormField(fields, "Дата начала", placeholder="ГГГГ-ММ-ДД")
        self._start_date.set(date.today().isoformat())
        self._start_date.grid(row=2, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        buttons = ctk.CTkFrame(form_panel, fg_color="transparent")
        buttons.grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        buttons.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            buttons,
            text="Продать",
            command=self._sell,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(primary=True),
        ).grid(row=0, column=0, padx=(0, 4), sticky="ew")

        ctk.CTkButton(
            buttons,
            text="Отменить",
            command=self._cancel_selected,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(),
        ).grid(row=0, column=1, padx=(4, 0), sticky="ew")

        self._selected_id: int | None = None

    def _load_lookups(self) -> None:
        clients = self._container.client_service.get_all_clients()
        self._clients_map = {
            f"{c.last_name} {c.first_name} (ID {c.client_id})": c.client_id
            for c in clients
            if c.client_id is not None
        }
        client_labels = list(self._clients_map.keys())
        self._client_field.configure_values(client_labels if client_labels else ["— нет клиентов —"])

        rows = fetch_rows(
            self._container.subscription_repository,
            "SELECT MembershipTypeId, TypeName, DurationDays, Price "
            "FROM MembershipTypes WHERE IsActive = 1 ORDER BY MembershipTypeId",
        )
        self._types_map = {
            f"{row['TypeName']} — {row['Price']:,.0f} ₽".replace(",", " "): row
            for row in rows
        }
        type_labels = list(self._types_map.keys())
        self._type_field.configure_values(type_labels if type_labels else ["— нет типов —"])

    def _client_name(self, client_id: int) -> str:
        client = self._container.client_service.get_client(client_id)
        if client is None:
            return str(client_id)
        return f"{client.last_name} {client.first_name}"

    def _type_name(self, type_id: int) -> str:
        rows = fetch_rows(
            self._container.subscription_repository,
            "SELECT TypeName FROM MembershipTypes WHERE MembershipTypeId = ?",
            (type_id,),
        )
        return rows[0]["TypeName"] if rows else str(type_id)

    def refresh(self) -> None:
        try:
            self._load_lookups()
            self._subscriptions = self._container.subscription_service.get_all_subscriptions()
            if not self._subscriptions:
                self._table.set_empty_state(
                    "Абонементов пока нет",
                    "Выберите клиента и тип абонемента справа, чтобы оформить первую продажу.",
                )
                return

            rows = [
                [
                    str(s.subscription_id or ""),
                    self._client_name(s.client_id),
                    self._type_name(s.membership_type_id),
                    s.start_date.isoformat(),
                    s.end_date.isoformat(),
                    _STATUS_LABELS.get(s.status, s.status.value),
                ]
                for s in self._subscriptions
            ]
            self._table.set_rows(rows)
        except Exception as exc:
            show_error("Ошибка загрузки", f"Не удалось загрузить абонементы.\n\n{exc}")

    def _on_row_select(self, index: int) -> None:
        sub = self._subscriptions[index]
        self._selected_id = sub.subscription_id

    def _sell(self) -> None:
        client_label = self._client_field.get()
        type_label = self._type_field.get()
        if client_label not in self._clients_map:
            show_error("Ошибка", "Выберите клиента из списка.")
            return
        if type_label not in self._types_map:
            show_error("Ошибка", "Выберите тип абонемента.")
            return

        try:
            start = date.fromisoformat(self._start_date.get())
        except ValueError:
            show_error("Ошибка", "Дата начала: используйте формат ГГГГ-ММ-ДД.")
            return

        type_data = self._types_map[type_label]
        end = start + timedelta(days=int(type_data["DurationDays"]))
        user = self._container.auth_service.current_user

        subscription = Subscription(
            client_id=self._clients_map[client_label],
            membership_type_id=int(type_data["MembershipTypeId"]),
            start_date=start,
            end_date=end,
            status=SubscriptionStatus.ACTIVE,
            sold_by_user_id=user.user_id if user else None,
        )

        try:
            self._container.subscription_service.create_subscription(subscription)
            show_info("Успех", "Абонемент успешно оформлен.")
            self.refresh()
        except Exception as exc:
            show_error("Ошибка продажи", str(exc))

    def _cancel_selected(self) -> None:
        if self._selected_id is None:
            show_error("Отмена", "Выберите абонемент из списка.")
            return
        if not ask_confirm("Отмена абонемента", "Отменить выбранный абонемент?"):
            return
        try:
            self._container.subscription_service.cancel_subscription(self._selected_id)
            show_info("Успех", "Абонемент отменён.")
            self._selected_id = None
            self.refresh()
        except Exception as exc:
            show_error("Ошибка", str(exc))
