"""Revenue and analytics reports screen."""

from __future__ import annotations

from datetime import date, datetime, time
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.presentation import theme as t
from src.presentation.widgets import FormField, PageHeader, StatCard, show_error


class ReportsView(ctk.CTkFrame):
    """Revenue report display with configurable date range."""

    def __init__(self, master: Any, container: ApplicationContainer) -> None:
        super().__init__(master, fg_color=t.BG_MAIN)
        self._container = container
        self.grid_columnconfigure(0, weight=1)

        PageHeader(
            self,
            title="Отчёты",
            subtitle="Финансовая аналитика и статистика платежей",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        filter_panel = ctk.CTkFrame(
            self,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        filter_panel.grid(row=1, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        filter_panel.grid_columnconfigure((0, 1, 2), weight=1)

        today = date.today()
        month_start = today.replace(day=1)

        self._start_field = FormField(filter_panel, "Дата начала", placeholder="ГГГГ-ММ-ДД")
        self._start_field.set(month_start.isoformat())
        self._start_field.grid(row=0, column=0, sticky="ew", padx=(t.PADDING, 8), pady=t.PADDING)

        self._end_field = FormField(filter_panel, "Дата окончания", placeholder="ГГГГ-ММ-ДД")
        self._end_field.set(today.isoformat())
        self._end_field.grid(row=0, column=1, sticky="ew", padx=8, pady=t.PADDING)

        ctk.CTkButton(
            filter_panel,
            text="Сформировать",
            command=self._generate,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(primary=True),
        ).grid(row=0, column=2, sticky="ew", padx=(8, t.PADDING), pady=t.PADDING)

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)
        for col in range(3):
            cards.grid_columnconfigure(col, weight=1, uniform="report")

        self._revenue_card = StatCard(cards, "Общая выручка", "—", "За выбранный период")
        self._revenue_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self._count_card = StatCard(cards, "Количество платежей", "—", "Проведённых операций")
        self._count_card.grid(row=0, column=1, sticky="nsew", padx=8)

        self._avg_card = StatCard(cards, "Средний чек", "—", "На одну операцию")
        self._avg_card.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        detail = ctk.CTkFrame(
            self,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        detail.grid(row=3, column=0, sticky="nsew", padx=t.PADDING, pady=t.PADDING)
        detail.grid_columnconfigure(0, weight=1)
        detail.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            detail,
            text="Сводка",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        self._summary_label = ctk.CTkLabel(
            detail,
            text="Укажите период и нажмите «Сформировать», чтобы получить отчёт.",
            font=t.FONT_BODY,
            text_color=t.TEXT_SECONDARY,
            anchor="nw",
            justify="left",
            wraplength=900,
        )
        self._summary_label.grid(row=1, column=0, sticky="nsew", padx=t.PADDING, pady=(0, t.PADDING))

    def refresh(self) -> None:
        self._generate()

    def _parse_date(self, value: str, field_name: str) -> date:
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f"{field_name}: используйте формат ГГГГ-ММ-ДД") from exc

    def _generate(self) -> None:
        try:
            start_date = self._parse_date(self._start_field.get(), "Дата начала")
            end_date = self._parse_date(self._end_field.get(), "Дата окончания")
            if end_date < start_date:
                show_error("Ошибка", "Дата окончания не может быть раньше даты начала.")
                return

            start_dt = datetime.combine(start_date, time.min)
            end_dt = datetime.combine(end_date, time.max)

            report = self._container.report_service.get_revenue_report(start_dt, end_dt)
            total = report["total_revenue"]
            count = int(report["payment_count"])
            average = report["average_payment"]

            self._revenue_card.set_value(f"{total:,.0f} ₽".replace(",", " "))
            self._count_card.set_value(str(count))
            self._avg_card.set_value(f"{average:,.0f} ₽".replace(",", " "))

            if count == 0:
                self._summary_label.configure(
                    text=(
                        f"За период с {start_date.strftime('%d.%m.%Y')} "
                        f"по {end_date.strftime('%d.%m.%Y')} платежей не найдено.\n\n"
                        "Попробуйте расширить диапазон дат или оформите абонемент."
                    )
                )
            else:
                self._summary_label.configure(
                    text=(
                        f"Отчёт за период: {start_date.strftime('%d.%m.%Y')} — "
                        f"{end_date.strftime('%d.%m.%Y')}\n\n"
                        f"Общая выручка: {total:,.2f} ₽\n"
                        f"Количество платежей: {count}\n"
                        f"Средний чек: {average:,.2f} ₽"
                    ).replace(",", " ")
                )
        except ValueError as exc:
            show_error("Ошибка", str(exc))
        except Exception as exc:
            show_error("Ошибка отчёта", f"Не удалось сформировать отчёт.\n\n{exc}")
