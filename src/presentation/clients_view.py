"""Client management screen with CRUD operations."""

from __future__ import annotations

from datetime import date
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.domain.entities.client import Client
from src.presentation import theme as t
from src.presentation.widgets import (
    FormField,
    PageHeader,
    TableFrame,
    ask_confirm,
    show_error,
    show_info,
)


class ClientsView(ctk.CTkFrame):
    """List, add, edit, and delete clients."""

    def __init__(self, master: Any, container: ApplicationContainer) -> None:
        super().__init__(master, fg_color=t.BG_MAIN)
        self._container = container
        self._clients: list[Client] = []
        self._editing_id: int | None = None

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        PageHeader(
            self,
            title="Клиенты",
            subtitle="Управление базой клиентов фитнес-центра",
            action_text="Обновить",
            on_action=self.refresh,
        ).grid(row=0, column=0, columnspan=2, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        self._table = TableFrame(
            self,
            columns=["ID", "Фамилия", "Имя", "Email", "Телефон", "Статус"],
            column_weights=[1, 2, 2, 3, 2, 1],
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
            text="Данные клиента",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        fields = ctk.CTkFrame(form_panel, fg_color="transparent")
        fields.grid(row=1, column=0, sticky="ew", padx=t.PADDING)
        fields.grid_columnconfigure(0, weight=1)

        self._first_name = FormField(fields, "Имя")
        self._first_name.grid(row=0, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._last_name = FormField(fields, "Фамилия")
        self._last_name.grid(row=1, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._email = FormField(fields, "Email")
        self._email.grid(row=2, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._phone = FormField(fields, "Телефон", placeholder="+7-XXX-XXX-XXXX")
        self._phone.grid(row=3, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._dob = FormField(fields, "Дата рождения", placeholder="ГГГГ-ММ-ДД")
        self._dob.grid(row=4, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._notes = FormField(fields, "Примечания", field_type="textbox", height=80)
        self._notes.grid(row=5, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        buttons = ctk.CTkFrame(form_panel, fg_color="transparent")
        buttons.grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        buttons.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkButton(
            buttons,
            text="Сохранить",
            command=self._save,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(primary=True),
        ).grid(row=0, column=0, padx=(0, 4), sticky="ew")

        ctk.CTkButton(
            buttons,
            text="Новый",
            command=self._clear_form,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(),
        ).grid(row=0, column=1, padx=4, sticky="ew")

        ctk.CTkButton(
            buttons,
            text="Удалить",
            command=self._delete,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            fg_color=t.SURFACE,
            hover_color=t.HOVER,
            text_color=t.TEXT_SECONDARY,
            border_color=t.BORDER,
            border_width=1,
        ).grid(row=0, column=2, padx=(4, 0), sticky="ew")

    def refresh(self) -> None:
        try:
            self._clients = self._container.client_service.get_all_clients()
            if not self._clients:
                self._table.set_empty_state(
                    "Клиентов пока нет",
                    "Заполните форму справа и нажмите «Сохранить», чтобы добавить первого клиента.",
                )
                return

            rows = [
                [
                    str(c.client_id or ""),
                    c.last_name,
                    c.first_name,
                    c.email,
                    c.phone,
                    "Активен" if c.is_active else "Неактивен",
                ]
                for c in self._clients
            ]
            self._table.set_rows(rows)
        except Exception as exc:
            show_error("Ошибка загрузки", f"Не удалось загрузить список клиентов.\n\n{exc}")

    def _on_row_select(self, index: int) -> None:
        client = self._clients[index]
        self._editing_id = client.client_id
        self._first_name.set(client.first_name)
        self._last_name.set(client.last_name)
        self._email.set(client.email)
        self._phone.set(client.phone)
        self._dob.set(client.date_of_birth.isoformat())
        self._notes.set(client.notes or "")

    def _clear_form(self) -> None:
        self._editing_id = None
        for field in (self._first_name, self._last_name, self._email, self._phone, self._dob, self._notes):
            field.set("")
        if self._table._selected_row is not None:
            self._table._selected_row.configure(fg_color="transparent")
            self._table._selected_row = None
            self._table._selected_index = None

    def _parse_date(self, value: str, field_name: str) -> date:
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f"{field_name}: используйте формат ГГГГ-ММ-ДД") from exc

    def _build_client(self) -> Client:
        first = self._first_name.get()
        last = self._last_name.get()
        email = self._email.get()
        phone = self._phone.get()
        if not all([first, last, email, phone]):
            raise ValueError("Заполните обязательные поля: имя, фамилия, email, телефон.")

        existing = None
        if self._editing_id is not None:
            existing = self._container.client_service.get_client(self._editing_id)

        return Client(
            client_id=self._editing_id,
            first_name=first,
            last_name=last,
            email=email,
            phone=phone,
            date_of_birth=self._parse_date(self._dob.get() or "2000-01-01", "Дата рождения"),
            registration_date=existing.registration_date if existing else date.today(),
            is_active=existing.is_active if existing else True,
            notes=self._notes.get() or None,
        )

    def _save(self) -> None:
        try:
            client = self._build_client()
            if self._editing_id is None:
                self._container.client_service.register_client(client)
                show_info("Успех", "Клиент успешно зарегистрирован.")
            else:
                self._container.client_service.update_client(client)
                show_info("Успех", "Данные клиента обновлены.")
            self._clear_form()
            self.refresh()
        except Exception as exc:
            show_error("Ошибка сохранения", str(exc))

    def _delete(self) -> None:
        if self._editing_id is None:
            show_error("Удаление", "Выберите клиента из списка.")
            return
        if not ask_confirm("Удаление", "Удалить выбранного клиента?"):
            return
        try:
            self._container.client_service.delete_client(self._editing_id)
            show_info("Успех", "Клиент удалён.")
            self._clear_form()
            self.refresh()
        except Exception as exc:
            show_error("Ошибка удаления", str(exc))
