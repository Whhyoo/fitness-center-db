"""Dashboard overview screen."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.presentation import theme as t
from src.presentation.widgets import PageHeader, StatCard, show_error


class DashboardView(ctk.CTkFrame):
    """Statistics overview: clients, subscriptions, revenue."""

    def __init__(self, master: Any, container: ApplicationContainer) -> None:
        super().__init__(master, fg_color=t.BG_MAIN)
        self._container = container
        self.grid_columnconfigure(0, weight=1)

        PageHeader(
            self,
            title="Панель управления",
            subtitle="Обзор ключевых показателей фитнес-центра",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=1, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        for col in range(3):
            cards.grid_columnconfigure(col, weight=1, uniform="cards")

        self._clients_card = StatCard(cards, "Клиенты", subtitle="Всего зарегистрировано")
        self._clients_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self._subs_card = StatCard(cards, "Активные абонементы", subtitle="Действующие на сегодня")
        self._subs_card.grid(row=0, column=1, sticky="nsew", padx=8)

        self._revenue_card = StatCard(cards, "Выручка", subtitle="За текущий месяц")
        self._revenue_card.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        extras = ctk.CTkFrame(self, fg_color="transparent")
        extras.grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        for col in range(2):
            extras.grid_columnconfigure(col, weight=1, uniform="extras")

        self._workouts_card = StatCard(extras, "Тренировки", subtitle="Всего в расписании")
        self._workouts_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self._trainers_card = StatCard(extras, "Тренеры", subtitle="В штате")
        self._trainers_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        summary_frame = ctk.CTkFrame(
            self,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        summary_frame.grid(row=3, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        summary_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            summary_frame,
            text="Статусы абонементов",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        self._summary_label = ctk.CTkLabel(
            summary_frame,
            text="Загрузка…",
            font=t.FONT_BODY,
            text_color=t.TEXT_SECONDARY,
            anchor="w",
            justify="left",
        )
        self._summary_label.grid(row=1, column=0, sticky="ew", padx=t.PADDING, pady=(0, t.PADDING))

    def refresh(self) -> None:
        try:
            report = self._container.report_service
            client_count = report.get_client_count()
            active_subs = report.get_active_subscriptions_count()
            trainer_count = report.get_trainer_count()
            workout_count = report.get_workout_count()

            now = datetime.now()
            month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            revenue_data = report.get_revenue_report(month_start, now)
            revenue = revenue_data["total_revenue"]

            self._clients_card.set_value(str(client_count))
            self._subs_card.set_value(str(active_subs))
            self._revenue_card.set_value(f"{revenue:,.0f} ₽".replace(",", " "))
            self._workouts_card.set_value(str(workout_count))
            self._trainers_card.set_value(str(trainer_count))

            summary = report.get_membership_summary()
            status_labels = {
                "active": "Активные",
                "expired": "Истёкшие",
                "cancelled": "Отменённые",
                "suspended": "Приостановленные",
            }
            lines = [
                f"{status_labels.get(key, key)}: {count}"
                for key, count in summary.items()
            ]
            self._summary_label.configure(text="\n".join(lines) if lines else "Нет данных об абонементах")
        except Exception as exc:
            show_error("Ошибка загрузки", f"Не удалось загрузить панель управления.\n\n{exc}")
