"""Reusable UI components for the fitness center desktop application."""

from __future__ import annotations

import tkinter.messagebox as messagebox
from collections.abc import Callable
from typing import Any

import customtkinter as ctk

from src.presentation import theme as t


def show_error(title: str, message: str) -> None:
    messagebox.showerror(title, message)


def show_info(title: str, message: str) -> None:
    messagebox.showinfo(title, message)


def show_warning(title: str, message: str) -> None:
    messagebox.showwarning(title, message)


def ask_confirm(title: str, message: str) -> bool:
    return messagebox.askyesno(title, message)


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % rgb


def lerp_color(start: str, end: str, factor: float) -> str:
    r1, g1, b1 = hex_to_rgb(start)
    r2, g2, b2 = hex_to_rgb(end)
    return rgb_to_hex(
        (
            int(r1 + (r2 - r1) * factor),
            int(g1 + (g2 - g1) * factor),
            int(b1 + (b2 - b1) * factor),
        )
    )


def fetch_rows(repository: Any, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Run a read-only query using a repository connection."""
    with repository._connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]


def execute_non_query(repository: Any, query: str, params: tuple[Any, ...] = ()) -> None:
    with repository._connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)


class SidebarButton(ctk.CTkButton):
    """Navigation button with active/inactive states."""

    def __init__(
        self,
        master: Any,
        text: str,
        command: Callable[[], None] | None = None,
        is_active: bool = False,
        **kwargs: Any,
    ) -> None:
        colors = t.button_colors(primary=is_active)
        super().__init__(
            master,
            text=text,
            command=command,
            font=t.FONT_BODY,
            anchor="w",
            height=44,
            corner_radius=t.CORNER_RADIUS,
            **colors,
            **kwargs,
        )

    def set_active(self, active: bool) -> None:
        self.configure(**t.button_colors(primary=active))


class StatCard(ctk.CTkFrame):
    """Dashboard metric card."""

    def __init__(self, master: Any, title: str, value: str = "—", subtitle: str = "") -> None:
        super().__init__(
            master,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=title,
            font=t.FONT_SMALL,
            text_color=t.TEXT_SECONDARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=t.PADDING, pady=(t.PADDING, 0))

        self._value_label = ctk.CTkLabel(
            self,
            text=value,
            font=t.FONT_H2,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        )
        self._value_label.grid(row=1, column=0, sticky="ew", padx=t.PADDING, pady=(4, 0))

        self._subtitle_label = ctk.CTkLabel(
            self,
            text=subtitle,
            font=t.FONT_CAPTION,
            text_color=t.TEXT_SECONDARY,
            anchor="w",
        )
        self._subtitle_label.grid(row=2, column=0, sticky="ew", padx=t.PADDING, pady=(4, t.PADDING))

    def set_value(self, value: str, subtitle: str = "") -> None:
        self._value_label.configure(text=value)
        if subtitle:
            self._subtitle_label.configure(text=subtitle)


class FormField(ctk.CTkFrame):
    """Labelled input field (entry, combobox, or textbox)."""

    def __init__(
        self,
        master: Any,
        label: str,
        field_type: str = "entry",
        values: list[str] | None = None,
        placeholder: str = "",
        height: int = 36,
        **kwargs: Any,
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=label,
            font=t.FONT_SMALL,
            text_color=t.TEXT_SECONDARY,
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 4))

        self.widget: ctk.CTkEntry | ctk.CTkComboBox | ctk.CTkTextbox
        if field_type == "combobox":
            combo_common = {**t.combobox_colors(), "font": t.FONT_BODY, "height": height}
            self.widget = ctk.CTkComboBox(
                self,
                values=values or [],
                state="readonly",
                button_color=t.ACTIVE,
                button_hover_color=t.HOVER,
                dropdown_fg_color=t.SURFACE,
                dropdown_text_color=t.TEXT_PRIMARY,
                dropdown_hover_color=t.HOVER,
                **combo_common,
            )
        elif field_type == "textbox":
            self.widget = ctk.CTkTextbox(
                self,
                fg_color=t.BG_MAIN,
                text_color=t.TEXT_PRIMARY,
                border_color=t.BORDER,
                border_width=1,
                font=t.FONT_BODY,
                height=height,
                **kwargs,
            )
        else:
            entry_common = {**t.entry_colors(), "font": t.FONT_BODY, "height": height, **kwargs}
            self.widget = ctk.CTkEntry(self, placeholder_text=placeholder, **entry_common)

        self.widget.grid(row=1, column=0, sticky="ew")

    def get(self) -> str:
        if isinstance(self.widget, ctk.CTkTextbox):
            return self.widget.get("1.0", "end-1c").strip()
        return self.widget.get().strip()

    def set(self, value: str) -> None:
        if isinstance(self.widget, ctk.CTkTextbox):
            self.widget.delete("1.0", "end")
            self.widget.insert("1.0", value)
        else:
            self.widget.delete(0, "end")
            self.widget.insert(0, value)

    def configure_values(self, values: list[str]) -> None:
        if isinstance(self.widget, ctk.CTkComboBox):
            self.widget.configure(values=values)
            if values:
                self.widget.set(values[0])


class TableFrame(ctk.CTkFrame):
    """Scrollable data table with column headers."""

    def __init__(
        self,
        master: Any,
        columns: list[str],
        column_weights: list[int] | None = None,
        on_select: Callable[[int], None] | None = None,
    ) -> None:
        super().__init__(
            master,
            fg_color=t.SURFACE,
            corner_radius=t.CORNER_RADIUS,
            border_color=t.BORDER,
            border_width=1,
        )
        self._columns = columns
        self._weights = column_weights or [1] * len(columns)
        self._on_select = on_select
        self._selected_row: ctk.CTkFrame | None = None
        self._selected_index: int | None = None
        self._row_frames: list[ctk.CTkFrame] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color=t.ACCENT, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew", padx=1, pady=(1, 0))
        for idx, (col, weight) in enumerate(zip(columns, self._weights, strict=True)):
            header.grid_columnconfigure(idx, weight=weight)
            ctk.CTkLabel(
                header,
                text=col,
                font=t.FONT_BODY_BOLD,
                text_color=t.TEXT_PRIMARY,
                anchor="w",
            ).grid(row=0, column=idx, sticky="ew", padx=12, pady=10)

        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=t.SURFACE,
            scrollbar_button_color=t.ACTIVE,
            scrollbar_button_hover_color=t.HOVER,
        )
        self._scroll.grid(row=1, column=0, sticky="nsew", padx=1, pady=(0, 1))
        self._scroll.grid_columnconfigure(0, weight=1)

        self._empty_frame = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._empty_title = ctk.CTkLabel(
            self._empty_frame,
            text="Нет данных",
            font=t.FONT_BODY,
            text_color=t.TEXT_SECONDARY,
        )
        self._empty_title.pack(pady=(40, 4))
        self._empty_hint = ctk.CTkLabel(
            self._empty_frame,
            text="",
            font=t.FONT_SMALL,
            text_color=t.TEXT_SECONDARY,
            wraplength=500,
        )
        self._empty_hint.pack()

    @property
    def selected_index(self) -> int | None:
        return self._selected_index

    def set_empty_state(self, title: str = "Нет данных", hint: str = "") -> None:
        self.clear_rows()
        self._empty_title.configure(text=title)
        self._empty_hint.configure(text=hint)
        self._empty_frame.grid(row=0, column=0, sticky="ew")
        self._selected_index = None
        self._selected_row = None

    def clear_rows(self) -> None:
        for row_frame in self._row_frames:
            row_frame.destroy()
        self._row_frames.clear()
        self._empty_frame.grid_forget()

    def set_rows(self, rows: list[list[str]]) -> None:
        self.clear_rows()
        if not rows:
            self.set_empty_state()
            return

        for row_idx, cells in enumerate(rows):
            row_frame = ctk.CTkFrame(self._scroll, fg_color="transparent", corner_radius=4)
            row_frame.grid(row=row_idx, column=0, sticky="ew", pady=1)
            row_frame.grid_columnconfigure(0, weight=1)
            self._row_frames.append(row_frame)

            inner = ctk.CTkFrame(row_frame, fg_color="transparent")
            inner.pack(fill="x", padx=4, pady=2)
            for col_idx, (cell, weight) in enumerate(zip(cells, self._weights, strict=True)):
                inner.grid_columnconfigure(col_idx, weight=weight)
                label = ctk.CTkLabel(
                    inner,
                    text=cell,
                    font=t.FONT_BODY,
                    text_color=t.TEXT_PRIMARY,
                    anchor="w",
                )
                label.grid(row=0, column=col_idx, sticky="ew", padx=8, pady=6)

            if self._on_select is not None:
                for widget in (row_frame, inner, *inner.winfo_children()):
                    widget.bind(
                        "<Button-1>",
                        lambda _e, idx=row_idx: self._select_row(idx),
                    )
                    widget.configure(cursor="hand2")

    def _select_row(self, index: int) -> None:
        if self._selected_row is not None:
            self._selected_row.configure(fg_color="transparent")
        self._selected_index = index
        self._selected_row = self._row_frames[index]
        self._selected_row.configure(fg_color=t.ACTIVE)
        if self._on_select is not None:
            self._on_select(index)


class PageHeader(ctk.CTkFrame):
    """Page title with optional action button."""

    def __init__(
        self,
        master: Any,
        title: str,
        subtitle: str = "",
        action_text: str | None = None,
        on_action: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)

        text_frame = ctk.CTkFrame(self, fg_color="transparent")
        text_frame.grid(row=0, column=0, sticky="ew")

        ctk.CTkLabel(
            text_frame,
            text=title,
            font=t.FONT_H1,
            text_color=t.TEXT_PRIMARY,
            anchor="w",
        ).pack(anchor="w")

        if subtitle:
            ctk.CTkLabel(
                text_frame,
                text=subtitle,
                font=t.FONT_BODY,
                text_color=t.TEXT_SECONDARY,
                anchor="w",
            ).pack(anchor="w", pady=(4, 0))

        if action_text and on_action:
            ctk.CTkButton(
                self,
                text=action_text,
                command=on_action,
                font=t.FONT_BODY,
                width=160,
                height=40,
                corner_radius=t.CORNER_RADIUS,
                **t.button_colors(primary=True),
            ).grid(row=0, column=1, padx=(t.PADDING, 0))
