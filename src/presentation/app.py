"""Main application window with sidebar navigation."""

from __future__ import annotations

from functools import partial
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.presentation import theme as t
from src.presentation.clients_view import ClientsView
from src.presentation.dashboard_view import DashboardView
from src.presentation.login_view import LoginView
from src.presentation.reports_view import ReportsView
from src.presentation.subscriptions_view import SubscriptionsView
from src.presentation.widgets import SidebarButton, show_error
from src.presentation.workouts_view import WorkoutsView

WINDOW_TITLE = "Фитнес-центр — ИС"
MIN_WIDTH = 1200
MIN_HEIGHT = 700

NAV_ITEMS = [
    ("dashboard", "Панель"),
    ("clients", "Клиенты"),
    ("subscriptions", "Абонементы"),
    ("workouts", "Тренировки"),
    ("reports", "Отчёты"),
]


class FitnessCenterApp:
    """Top-level desktop application shell."""

    def __init__(self) -> None:
        t.apply_global_theme()
        self._container = ApplicationContainer()
        self._root = ctk.CTk()
        self._root.title(WINDOW_TITLE)
        self._root.minsize(MIN_WIDTH, MIN_HEIGHT)
        self._root.geometry(f"{MIN_WIDTH}x{MIN_HEIGHT}")
        self._root.configure(fg_color=t.BG_MAIN)

        self._content_holder = ctk.CTkFrame(self._root, fg_color=t.BG_MAIN)
        self._content_holder.pack(fill="both", expand=True)

        self._sidebar_buttons: dict[str, SidebarButton] = {}
        self._views: dict[str, ctk.CTkFrame] = {}
        self._current_view_key: str | None = None
        self._main_shell: ctk.CTkFrame | None = None
        self._view_area: ctk.CTkFrame | None = None

        self._show_login()

    def run(self) -> None:
        self._root.mainloop()

    def _clear_holder(self) -> None:
        for child in self._content_holder.winfo_children():
            child.destroy()
        self._sidebar_buttons.clear()
        self._views.clear()
        self._main_shell = None
        self._view_area = None
        self._current_view_key = None

    def _show_login(self) -> None:
        self._clear_holder()
        login = LoginView(self._content_holder, self._container, on_success=self._show_main)
        login.pack(fill="both", expand=True)

    def _show_main(self) -> None:
        self._clear_holder()
        self._build_main_shell()
        self._navigate("dashboard")

    def _build_main_shell(self) -> None:
        self._main_shell = ctk.CTkFrame(self._content_holder, fg_color=t.BG_MAIN)
        self._main_shell.pack(fill="both", expand=True)
        self._main_shell.grid_columnconfigure(1, weight=1)
        self._main_shell.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(
            self._main_shell,
            fg_color=t.SIDEBAR_BG,
            width=t.SIDEBAR_WIDTH,
            corner_radius=0,
            border_color=t.BORDER,
            border_width=0,
        )
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="Фитнес-центр",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).pack(fill="x", padx=t.PADDING, pady=(t.PADDING, 4))

        user = self._container.auth_service.current_user
        role_text = user.role if user else ""
        username_text = user.username if user else ""
        ctk.CTkLabel(
            sidebar,
            text=f"{username_text}\n{role_text}",
            font=t.FONT_CAPTION,
            text_color=t.TEXT_SECONDARY,
            anchor="w",
            justify="left",
        ).pack(fill="x", padx=t.PADDING, pady=(0, t.PADDING))

        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, padx=t.PADDING_SM, pady=t.PADDING_SM)

        for key, label in NAV_ITEMS:
            btn = SidebarButton(
                nav_frame,
                text=label,
                command=partial(self._navigate, key),
                is_active=(key == "dashboard"),
            )
            btn.pack(fill="x", pady=3)
            self._sidebar_buttons[key] = btn

        ctk.CTkButton(
            sidebar,
            text="Выйти",
            command=self._logout,
            font=t.FONT_BODY,
            height=40,
            corner_radius=t.CORNER_RADIUS,
            fg_color=t.SURFACE,
            hover_color=t.HOVER,
            text_color=t.TEXT_SECONDARY,
            border_color=t.BORDER,
            border_width=1,
        ).pack(fill="x", padx=t.PADDING, pady=t.PADDING)

        self._view_area = ctk.CTkFrame(self._main_shell, fg_color=t.BG_MAIN)
        self._view_area.grid(row=0, column=1, sticky="nsew")
        self._view_area.grid_columnconfigure(0, weight=1)
        self._view_area.grid_rowconfigure(0, weight=1)

        self._views = {
            "dashboard": DashboardView(self._view_area, self._container),
            "clients": ClientsView(self._view_area, self._container),
            "subscriptions": SubscriptionsView(self._view_area, self._container),
            "workouts": WorkoutsView(self._view_area, self._container),
            "reports": ReportsView(self._view_area, self._container),
        }

    def _navigate(self, key: str) -> None:
        if self._view_area is None:
            return

        for view in self._views.values():
            view.grid_forget()

        for nav_key, btn in self._sidebar_buttons.items():
            btn.set_active(nav_key == key)

        view = self._views[key]
        view.grid(row=0, column=0, sticky="nsew")
        view.tkraise()
        self._current_view_key = key

        if hasattr(view, "refresh"):
            try:
                view.refresh()
            except Exception as exc:
                show_error("Ошибка", f"Не удалось обновить раздел.\n\n{exc}")

    def _logout(self) -> None:
        self._container.auth_service.logout()
        self._show_login()
