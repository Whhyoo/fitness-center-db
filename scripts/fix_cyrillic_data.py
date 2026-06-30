"""Fix Cyrillic text corrupted by sqlcmd without UTF-8 encoding."""

from __future__ import annotations

import pyodbc

CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=FitnessCenter;"
    "Trusted_Connection=yes;"
)

CLIENTS = [
    (1, "Иван", "Смирнов"),
    (2, "Анна", "Кузнецова"),
    (3, "Сергей", "Попов"),
    (4, "Ольга", "Лебедева"),
    (5, "Николай", "Новиков"),
    (6, "Татьяна", "Морозова"),
    (7, "Андрей", "Васильев"),
    (8, "Екатерина", "Фёдорова"),
    (9, "Павел", "Михайлов"),
    (10, "Юлия", "Романова"),
    (11, "Виктор", "Орлов"),
    (12, "Дарья", "Соловьёва"),
]

TRAINERS = [
    (1, "Алексей", "Петров", "Силовые тренировки, кроссфит"),
    (2, "Мария", "Иванова", "Йога, пилатес, стретчинг"),
    (3, "Дмитрий", "Соколов", "Кроссфит, функциональный тренинг"),
    (4, "Елена", "Козлова", "Кардио, похудение"),
    (5, "Игорь", "Волков", "Бокс, единоборства"),
]

MEMBERSHIP_TYPES = [
    (1, "Месячный стандарт", "Безлимитный доступ в зал на 30 дней"),
    (2, "Месячный лайт", "До 12 посещений в месяц"),
    (3, "Квартальный", "Безлимитный доступ на 90 дней"),
    (4, "Годовой VIP", "Безлимит + персональные консультации"),
    (5, "Разовое посещение", "Одно посещение зала"),
    (6, "Семейный", "Для двух человек на 30 дней"),
]

WORKOUT_TYPES = [
    (1, "Йога", "Групповая йога для всех уровней"),
    (2, "Кроссфит", "Высокоинтенсивная функциональная тренировка"),
    (3, "Пилатес", "Укрепление корпуса и гибкость"),
    (4, "Силовая", "Тренировка с отягощениями"),
    (5, "Кардио", "Интервальная кардио-тренировка"),
    (6, "Стретчинг", "Растяжка и восстановление"),
    (7, "Бокс", "Групповой бокс для начинающих"),
]

HALLS = [
    (1, "Основной зал", "Универсальный тренажёрный зал"),
    (2, "Зал групповых программ", "Зал для йоги, пилатеса и аэробики"),
    (3, "Зал единоборств", "Зона для бокса и единоборств"),
]

WORKOUT_NOTES = {
    1: "Утренняя йога",
    3: "Силовая для продвинутых",
    5: "Вечернее кардио",
    6: "Бокс для начинающих",
    7: "Йога понедельник",
    9: "Стретчинг",
    11: "Утреннее кардио",
    13: "Отмена по болезни тренера",
}


def main() -> None:
    with pyodbc.connect(CONNECTION_STRING) as conn:
        cursor = conn.cursor()

        for cid, first, last in CLIENTS:
            cursor.execute(
                "UPDATE Clients SET FirstName=?, LastName=? WHERE ClientId=?",
                (first, last, cid),
            )

        for tid, first, last, spec in TRAINERS:
            cursor.execute(
                "UPDATE Trainers SET FirstName=?, LastName=?, Specialization=? "
                "WHERE TrainerId=?",
                (first, last, spec, tid),
            )

        for mid, name, desc in MEMBERSHIP_TYPES:
            cursor.execute(
                "UPDATE MembershipTypes SET TypeName=?, Description=? "
                "WHERE MembershipTypeId=?",
                (name, desc, mid),
            )

        for wid, name, desc in WORKOUT_TYPES:
            cursor.execute(
                "UPDATE WorkoutTypes SET TypeName=?, Description=? "
                "WHERE WorkoutTypeId=?",
                (name, desc, wid),
            )

        for hid, name, desc in HALLS:
            cursor.execute(
                "UPDATE Halls SET HallName=?, Description=? WHERE HallId=?",
                (name, desc, hid),
            )

        for workout_id, note in WORKOUT_NOTES.items():
            cursor.execute(
                "UPDATE Workouts SET Notes=? WHERE WorkoutId=?",
                (note, workout_id),
            )

        conn.commit()
        print("Cyrillic data fixed successfully.")


if __name__ == "__main__":
    main()
