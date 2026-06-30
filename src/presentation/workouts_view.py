"""Workout scheduling and participant registration screen."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import customtkinter as ctk

from src.bootstrap import ApplicationContainer
from src.domain.entities.workout import Workout
from src.domain.value_objects.workout_status import WorkoutStatus
from src.presentation import theme as t
from src.presentation.widgets import (
    FormField,
    PageHeader,
    TableFrame,
    execute_non_query,
    fetch_rows,
    show_error,
    show_info,
)

_STATUS_LABELS = {
    WorkoutStatus.SCHEDULED: "Запланирована",
    WorkoutStatus.IN_PROGRESS: "Идёт",
    WorkoutStatus.COMPLETED: "Завершена",
    WorkoutStatus.CANCELLED: "Отменена",
}


class WorkoutsView(ctk.CTkFrame):
    """Schedule workouts, view schedule, and register participants."""

    def __init__(self, master: Any, container: ApplicationContainer) -> None:
        super().__init__(master, fg_color=t.BG_MAIN)
        self._container = container
        self._workouts: list[Workout] = []
        self._types_map: dict[str, int] = {}
        self._trainers_map: dict[str, int] = {}
        self._halls_map: dict[str, int] = {}
        self._clients_map: dict[str, int] = {}
        self._selected_workout_id: int | None = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=2)
        self.grid_rowconfigure(4, weight=1)

        PageHeader(
            self,
            title="Тренировки",
            subtitle="Расписание групповых занятий и регистрация участников",
            action_text="Обновить",
            on_action=self.refresh,
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=1, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING_SM)
        top.grid_columnconfigure(0, weight=1)
        top.grid_columnconfigure(1, weight=1)

        schedule_panel = self._build_schedule_panel(top)
        schedule_panel.grid(row=0, column=0, sticky="nsew", padx=(0, t.PADDING_SM))

        participant_panel = self._build_participant_panel(top)
        participant_panel.grid(row=0, column=1, sticky="nsew", padx=(t.PADDING_SM, 0))

        self._table = TableFrame(
            self,
            columns=["ID", "Тип", "Тренер", "Зал", "Начало", "Окончание", "Статус"],
            column_weights=[1, 2, 2, 2, 3, 3, 2],
            on_select=self._on_workout_select,
        )
        self._table.grid(row=2, column=0, sticky="nsew", padx=t.PADDING, pady=(0, t.PADDING_SM))

        ctk.CTkLabel(
            self,
            text="Участники выбранной тренировки",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=3, column=0, sticky="w", padx=t.PADDING, pady=(0, t.PADDING_SM))

        self._participants_table = TableFrame(
            self,
            columns=["Клиент", "Зарегистрирован", "Посещение"],
            column_weights=[3, 2, 1],
        )
        self._participants_table.grid(row=4, column=0, sticky="nsew", padx=t.PADDING, pady=(0, t.PADDING))

    def _build_schedule_panel(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        panel = ctk.CTkFrame(
            parent,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel,
            text="Новая тренировка",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        fields = ctk.CTkFrame(panel, fg_color="transparent")
        fields.grid(row=1, column=0, sticky="ew", padx=t.PADDING)
        fields.grid_columnconfigure(0, weight=1)

        self._type_field = FormField(fields, "Тип", field_type="combobox", values=[])
        self._type_field.grid(row=0, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._trainer_field = FormField(fields, "Тренер", field_type="combobox", values=[])
        self._trainer_field.grid(row=1, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._hall_field = FormField(fields, "Зал", field_type="combobox", values=[])
        self._hall_field.grid(row=2, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        now = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=1)
        self._start_field = FormField(
            fields,
            "Начало",
            placeholder="ГГГГ-ММ-ДД ЧЧ:ММ",
        )
        self._start_field.set(now.strftime("%Y-%m-%d %H:%M"))
        self._start_field.grid(row=3, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        self._end_field = FormField(
            fields,
            "Окончание",
            placeholder="ГГГГ-ММ-ДД ЧЧ:ММ",
        )
        self._end_field.set((now + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"))
        self._end_field.grid(row=4, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        ctk.CTkButton(
            panel,
            text="Запланировать",
            command=self._schedule_workout,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(primary=True),
        ).grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)

        return panel

    def _build_participant_panel(self, parent: ctk.CTkFrame) -> ctk.CTkFrame:
        panel = ctk.CTkFrame(
            parent,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            panel,
            text="Регистрация участника",
            font=t.FONT_H3,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, t.PADDING_SM))

        fields = ctk.CTkFrame(panel, fg_color="transparent")
        fields.grid(row=1, column=0, sticky="ew", padx=t.PADDING)
        fields.grid_columnconfigure(0, weight=1)

        self._participant_client = FormField(fields, "Клиент", field_type="combobox", values=[])
        self._participant_client.grid(row=0, column=0, sticky="ew", pady=(0, t.PADDING_SM))

        ctk.CTkLabel(
            panel,
            text="Сначала выберите тренировку в таблице ниже",
            font=t.FONT_CAPTION,
            text_color=t.TEXT_SECONDARY,
            wraplength=280,
        ).grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=(0, t.PADDING_SM))

        ctk.CTkButton(
            panel,
            text="Зарегистрировать",
            command=self._register_participant,
            font=t.FONT_BODY,
            height=38,
            corner_radius=t.CORNER_RADIUS,
            **t.button_colors(primary=True),
        ).grid(row=3, column=0, sticky="ew", padx=t.PADDING, pady=t.PADDING)

        return panel

    def _load_lookups(self) -> None:
        type_rows = fetch_rows(
            self._container.workout_repository,
            "SELECT WorkoutTypeId, TypeName FROM WorkoutTypes WHERE IsActive = 1 ORDER BY TypeName",
        )
        self._types_map = {row["TypeName"]: row["WorkoutTypeId"] for row in type_rows}
        self._type_field.configure_values(list(self._types_map.keys()) or ["— нет типов —"])

        trainers = self._container.trainer_repository.get_all()
        self._trainers_map = {
            f"{tr.last_name} {tr.first_name}": tr.trainer_id
            for tr in trainers
            if tr.trainer_id is not None
        }
        self._trainer_field.configure_values(list(self._trainers_map.keys()) or ["— нет тренеров —"])

        halls = self._container.hall_repository.get_all()
        self._halls_map = {h.hall_name: h.hall_id for h in halls if h.hall_id is not None}
        self._hall_field.configure_values(list(self._halls_map.keys()) or ["— нет залов —"])

        clients = self._container.client_service.get_all_clients()
        self._clients_map = {
            f"{c.last_name} {c.first_name}": c.client_id
            for c in clients
            if c.client_id is not None
        }
        self._participant_client.configure_values(
            list(self._clients_map.keys()) or ["— нет клиентов —"]
        )

    def _trainer_name(self, trainer_id: int) -> str:
        trainer = self._container.trainer_repository.get_by_id(trainer_id)
        return f"{trainer.last_name} {trainer.first_name}" if trainer else str(trainer_id)

    def _hall_name(self, hall_id: int) -> str:
        hall = self._container.hall_repository.get_by_id(hall_id)
        return hall.hall_name if hall else str(hall_id)

    def _type_name(self, type_id: int) -> str:
        rows = fetch_rows(
            self._container.workout_repository,
            "SELECT TypeName FROM WorkoutTypes WHERE WorkoutTypeId = ?",
            (type_id,),
        )
        return rows[0]["TypeName"] if rows else str(type_id)

    def refresh(self) -> None:
        try:
            self._load_lookups()
            self._workouts = self._container.workout_service.get_all_workouts()
            if not self._workouts:
                self._table.set_empty_state(
                    "Расписание пусто",
                    "Заполните форму выше и нажмите «Запланировать», чтобы добавить тренировку.",
                )
            else:
                rows = [
                    [
                        str(w.workout_id or ""),
                        self._type_name(w.workout_type_id),
                        self._trainer_name(w.trainer_id),
                        self._hall_name(w.hall_id),
                        w.scheduled_start.strftime("%d.%m.%Y %H:%M"),
                        w.scheduled_end.strftime("%d.%m.%Y %H:%M"),
                        _STATUS_LABELS.get(w.status, w.status.value),
                    ]
                    for w in self._workouts
                ]
                self._table.set_rows(rows)

            if self._selected_workout_id:
                self._load_participants(self._selected_workout_id)
            else:
                self._participants_table.set_empty_state(
                    "Участники не выбраны",
                    "Выберите тренировку в таблице, чтобы увидеть и добавить участников.",
                )
        except Exception as exc:
            show_error("Ошибка загрузки", f"Не удалось загрузить расписание.\n\n{exc}")

    def _parse_datetime(self, value: str, field_name: str) -> datetime:
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        raise ValueError(f"{field_name}: используйте формат ГГГГ-ММ-ДД ЧЧ:ММ")

    def _schedule_workout(self) -> None:
        type_name = self._type_field.get()
        trainer_name = self._trainer_field.get()
        hall_name = self._hall_field.get()

        if type_name not in self._types_map:
            show_error("Ошибка", "Выберите тип тренировки.")
            return
        if trainer_name not in self._trainers_map:
            show_error("Ошибка", "Выберите тренера.")
            return
        if hall_name not in self._halls_map:
            show_error("Ошибка", "Выберите зал.")
            return

        try:
            start = self._parse_datetime(self._start_field.get(), "Начало")
            end = self._parse_datetime(self._end_field.get(), "Окончание")
        except ValueError as exc:
            show_error("Ошибка", str(exc))
            return

        workout = Workout(
            workout_type_id=self._types_map[type_name],
            trainer_id=self._trainers_map[trainer_name],
            hall_id=self._halls_map[hall_name],
            scheduled_start=start,
            scheduled_end=end,
            status=WorkoutStatus.SCHEDULED,
        )

        try:
            self._container.workout_service.create_workout(workout)
            show_info("Успех", "Тренировка запланирована.")
            self.refresh()
        except Exception as exc:
            show_error("Ошибка", str(exc))

    def _on_workout_select(self, index: int) -> None:
        workout = self._workouts[index]
        self._selected_workout_id = workout.workout_id
        if self._selected_workout_id:
            self._load_participants(self._selected_workout_id)

    def _load_participants(self, workout_id: int) -> None:
        try:
            rows = fetch_rows(
                self._container.workout_repository,
                "SELECT c.FirstName, c.LastName, wp.RegisteredAt, wp.Attended "
                "FROM WorkoutParticipants wp "
                "JOIN Clients c ON c.ClientId = wp.ClientId "
                "WHERE wp.WorkoutId = ? "
                "ORDER BY wp.RegisteredAt",
                (workout_id,),
            )
            if not rows:
                self._participants_table.set_empty_state(
                    "Нет участников",
                    "Зарегистрируйте клиента с помощью формы справа.",
                )
                return

            table_rows = [
                [
                    f"{row['LastName']} {row['FirstName']}",
                    row["RegisteredAt"].strftime("%d.%m.%Y %H:%M")
                    if hasattr(row["RegisteredAt"], "strftime")
                    else str(row["RegisteredAt"]),
                    "Да" if row["Attended"] else "Нет",
                ]
                for row in rows
            ]
            self._participants_table.set_rows(table_rows)
        except Exception as exc:
            show_error("Ошибка", f"Не удалось загрузить участников.\n\n{exc}")

    def _register_participant(self) -> None:
        if self._selected_workout_id is None:
            show_error("Регистрация", "Сначала выберите тренировку в расписании.")
            return

        client_label = self._participant_client.get()
        if client_label not in self._clients_map:
            show_error("Регистрация", "Выберите клиента из списка.")
            return

        client_id = self._clients_map[client_label]
        try:
            execute_non_query(
                self._container.workout_repository,
                "INSERT INTO WorkoutParticipants (WorkoutId, ClientId) VALUES (?, ?)",
                (self._selected_workout_id, client_id),
            )
            show_info("Успех", f"Клиент {client_label} зарегистрирован на тренировку.")
            self._load_participants(self._selected_workout_id)
        except Exception as exc:
            show_error("Ошибка регистрации", str(exc))
