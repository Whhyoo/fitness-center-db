"""Login screen for the fitness center application."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.presentation import theme as t
from src.presentation.widgets import FormField, show_error

LOGIN_CARD_WIDTH = 520
LOGIN_INNER_PADX = 48
LOGIN_INNER_PADY = 48
FIELD_HEIGHT = 44


class LoginView(ctk.CTkFrame):
    """Username/password authentication screen."""

    def __init__(
        self,
        master: Any,
        container: ApplicationContainer,
        on_success: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=t.BG_MAIN)
        self._container = container
        self._on_success = on_success

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        card = ctk.CTkFrame(
            self,
            fg_color=t.SURFACE,
            corner_radius=12,
            border_color=t.BORDER,
            border_width=1,
            width=LOGIN_CARD_WIDTH,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent", width=LOGIN_CARD_WIDTH)
        inner.pack(fill="both", expand=True, padx=LOGIN_INNER_PADX, pady=LOGIN_INNER_PADY)
        inner.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            inner,
            text="Фитнес-центр",
            font=t.FONT_H1,
            text_color=t.TEXT_PRIMARY,
            anchor="center",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 8))

        ctk.CTkLabel(
            inner,
            text="Информационная система",
            font=t.FONT_BODY,
            text_color=t.TEXT_SECONDARY,
            anchor="center",
        ).grid(row=1, column=0, sticky="ew", pady=(0, 32))

        form = ctk.CTkFrame(inner, fg_color="transparent")
        form.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        form.grid_columnconfigure(0, weight=1)

        self._username = FormField(
            form,
            "Имя пользователя",
            placeholder="Введите логин",
            height=FIELD_HEIGHT,
        )
        self._username.grid(row=0, column=0, sticky="ew", pady=(0, 20))

        self._password = FormField(
            form,
            "Пароль",
            placeholder="Введите пароль",
            height=FIELD_HEIGHT,
        )
        self._password.grid(row=1, column=0, sticky="ew", pady=(0, 28))

        if isinstance(self._password.widget, ctk.CTkEntry):
            self._password.widget.configure(show="•")
            self._password.widget.bind("<Return>", lambda _e: self._login())

        ctk.CTkButton(
            inner,
            text="Войти",
            command=self._login,
            font=t.FONT_BODY_BOLD,
            height=48,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(primary=True),
        ).grid(row=3, column=0, sticky="ew", pady=(0, 24))

        ctk.CTkLabel(
            inner,
            text="Демо: admin / admin123",
            font=t.FONT_CAPTION,
            text_color=t.TEXT_SECONDARY,
            anchor="center",
        ).grid(row=4, column=0, sticky="ew")

        card.update_idletasks()
        card.configure(height=max(card.winfo_reqheight(), 460))

        self.after(100, lambda: self._username.widget.focus())

    def _login(self) -> None:
        username = self._username.get()
        password = self._password.get()

        if not username or not password:
            show_error("Ошибка входа", "Введите имя пользователя и пароль.")
            return

        try:
            self._container.auth_service.login(username, password)
        except ValueError as exc:
            show_error("Ошибка входа", str(exc))
            return
        except Exception as exc:
            show_error(
                "Ошибка подключения",
                f"Не удалось выполнить вход.\n\n{exc}",
            )
            return

        try:
            self._on_success()
        except Exception as exc:
            show_error(
                "Ошибка запуска",
                f"Вход выполнен, но не удалось открыть приложение.\n\n{exc}",
            )
