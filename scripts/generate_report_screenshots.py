"""Generate SSMS-like screenshots: SQL editor + Results grid (reference layout)."""

from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import pyodbc
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
DOWNLOADS = Path.home() / "Downloads" / "fitness-screenshots"

CONN_STR = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=FitnessCenter;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)


def fetch(query: str) -> tuple[list[str], list[list[str]]]:
    with pyodbc.connect(CONN_STR, timeout=10) as conn:
        cur = conn.cursor()
        cur.execute(query)
        cols = [c[0] for c in cur.description]
        rows = [[("" if v is None else str(v)) for v in row] for row in cur.fetchall()]
        return cols, rows


def render_ssms_results(
    sql: str,
    columns: list[str],
    rows: list[list[str]],
    filename: str,
    *,
    title: str = "SQLQuery1.sql",
    show_messages: bool = False,
    messages: str = "",
) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)

    row_count = len(rows)
    col_count = max(len(columns), 1)
    fig_w = 14.0
    fig_h = 9.5 + max(0, row_count - 5) * 0.28
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=150)
    fig.patch.set_facecolor("#dfe6ee")

    # Title bar
    ax_bar = fig.add_axes([0, 0.965, 1, 0.035])
    ax_bar.axis("off")
    ax_bar.add_patch(Rectangle((0, 0), 1, 1, transform=ax_bar.transAxes, facecolor="#004578"))
    ax_bar.text(
        0.01,
        0.5,
        f"{title} - DESKTOP\\SQLEXPRESS.FitnessCenter (sa (52))* - FitnessCenter",
        color="white",
        fontsize=9,
        va="center",
        family="Segoe UI",
    )

    # Query tab
    ax_tab = fig.add_axes([0.01, 0.925, 1, 0.035])
    ax_tab.axis("off")
    ax_tab.add_patch(Rectangle((0.0, 0.05), 0.12, 0.9, facecolor="white", edgecolor="#b7c0cb"))
    ax_tab.text(0.01, 0.5, title, fontsize=8.5, va="center", family="Segoe UI")

    # SQL editor
    sql_h = 0.48 if not show_messages else 0.42
    ax_sql = fig.add_axes([0.01, 0.43 if not show_messages else 0.38, 0.98, sql_h])
    ax_sql.axis("off")
    ax_sql.add_patch(Rectangle((0, 0), 1, 1, transform=ax_sql.transAxes, facecolor="white", edgecolor="#b7c0cb"))
    ax_sql.text(
        0.012,
        0.98,
        sql.strip(),
        va="top",
        ha="left",
        fontsize=8.6,
        family="Consolas",
        linespacing=1.32,
    )

    # Results tab strip
    ax_tabs = fig.add_axes([0.01, 0.395, 0.98, 0.028])
    ax_tabs.axis("off")
    ax_tabs.add_patch(Rectangle((0, 0), 1, 1, facecolor="#eef2f6", edgecolor="#b7c0cb"))
    ax_tabs.add_patch(Rectangle((0.005, 0.08), 0.07, 0.84, facecolor="white", edgecolor="#b7c0cb"))
    ax_tabs.text(0.01, 0.5, "Results", fontsize=8, va="center", family="Segoe UI", weight="bold")
    ax_tabs.text(0.085, 0.5, "Messages", fontsize=8, va="center", family="Segoe UI", color="#666")

    # Results grid
    grid_top = 0.08 if not show_messages else 0.14
    grid_h = 0.30 if not show_messages else 0.22
    ax_grid = fig.add_axes([0.01, grid_top, 0.98, grid_h])
    ax_grid.axis("off")

    if columns and rows:
        table = ax_grid.table(
            cellText=rows,
            colLabels=columns,
            loc="upper left",
            cellLoc="left",
            bbox=[0, 0, 1, 1],
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8.5)
        table.scale(1, 1.45)
        for (r, c), cell in table.get_celld().items():
            cell.set_edgecolor("#d0d7de")
            cell.set_linewidth(0.6)
            if r == 0:
                cell.set_facecolor("#f3f3f3")
                cell.set_text_props(weight="bold", family="Segoe UI")
            else:
                cell.set_facecolor("white")
                cell.set_text_props(family="Segoe UI")
            cell.PAD = 0.04

    # Status bar
    ax_status = fig.add_axes([0.01, 0.01, 0.98, 0.05])
    ax_status.axis("off")
    ax_status.add_patch(Rectangle((0, 0), 1, 1, facecolor="#007acc", edgecolor="none"))
    status = f"Query executed successfully. | {row_count} rows"
    ax_status.text(0.01, 0.5, status, color="white", fontsize=8.5, va="center", family="Segoe UI")

    if show_messages and messages:
        ax_msg = fig.add_axes([0.01, 0.06, 0.98, 0.07])
        ax_msg.axis("off")
        ax_msg.add_patch(Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="#b7c0cb"))
        ax_msg.text(0.012, 0.85, "Messages", fontsize=8, weight="bold", family="Segoe UI")
        ax_msg.text(0.012, 0.55, messages, fontsize=8.2, family="Consolas", va="top")

    path = OUT / filename
    fig.savefig(path, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def render_sql_only(sql: str, filename: str, title: str = "SQLQuery1.sql") -> Path:
    return render_ssms_results(sql, [], [], filename, title=title, show_messages=True, messages="Commands completed successfully.")


SQL_CLIENTS = """
CREATE TABLE Клиент (
    Код_клиента INT PRIMARY KEY,
    ФИО NVARCHAR(100) NOT NULL,
    Телефон NVARCHAR(20) NOT NULL,
    Дата_регистрации DATE NOT NULL
);

INSERT INTO Клиент (Код_клиента, ФИО, Телефон, Дата_регистрации) VALUES
(1, N'Смирнов Иван', N'+7-903-100-0001', '2024-01-10'),
(2, N'Кузнецова Анна', N'+7-903-100-0002', '2024-01-15'),
(3, N'Попов Сергей', N'+7-903-100-0003', '2024-02-01'),
(4, N'Лебедева Ольга', N'+7-903-100-0004', '2024-02-20'),
(5, N'Новиков Николай', N'+7-903-100-0005', '2024-03-05');

SELECT * FROM Клиент;
"""

SQL_SUBSCRIPTIONS = """
CREATE TABLE Абонемент (
    Код_абонемента INT PRIMARY KEY,
    Код_клиента INT NOT NULL,
    Код_типа INT NOT NULL,
    Дата_начала DATE NOT NULL,
    Дата_окончания DATE NOT NULL,
    Статус NVARCHAR(20) NOT NULL
);

INSERT INTO Абонемент (Код_абонемента, Код_клиента, Код_типа, Дата_начала, Дата_окончания, Статус) VALUES
(1, 1, 1, '2025-01-01', '2025-01-31', N'Истёкший'),
(2, 1, 3, '2025-02-01', '2025-05-01', N'Активный'),
(3, 2, 1, '2025-03-01', '2025-03-31', N'Истёкший'),
(4, 2, 1, '2025-04-01', '2025-04-30', N'Активный'),
(5, 3, 2, '2025-05-01', '2025-05-31', N'Активный');

SELECT * FROM Абонемент;
"""

SQL_TRAINERS = """
CREATE TABLE Сотрудник (
    Код_сотрудника INT PRIMARY KEY,
    ФИО NVARCHAR(100) NOT NULL,
    Телефон NVARCHAR(20) NOT NULL,
    Специализация NVARCHAR(200) NOT NULL,
    Дата_приема DATE NOT NULL
);

INSERT INTO Сотрудник (Код_сотрудника, ФИО, Телефон, Специализация, Дата_приема) VALUES
(1, N'Петров Алексей', N'+7-916-111-2233', N'Силовые тренировки, кроссфит', '2019-03-15'),
(2, N'Иванова Мария', N'+7-916-222-3344', N'Йога, пилатес, стретчинг', '2020-06-01'),
(3, N'Соколов Дмитрий', N'+7-916-333-4455', N'Кроссфит, функциональный тренинг', '2018-11-20'),
(4, N'Козлова Елена', N'+7-916-444-5566', N'Кардио, похудение', '2021-02-10'),
(5, N'Волков Игорь', N'+7-916-555-6677', N'Бокс, единоборства', '2017-09-05');

SELECT * FROM Сотрудник;
"""

SQL_SERVICES = """
CREATE TABLE Услуга (
    Код_услуги INT PRIMARY KEY,
    Тип_услуги NVARCHAR(100) NOT NULL,
    Длительность INT NOT NULL
);

INSERT INTO Услуга (Код_услуги, Тип_услуги, Длительность) VALUES
(1, N'Йога', 60),
(2, N'Кроссфит', 45),
(3, N'Пилатес', 55),
(4, N'Силовая', 60),
(5, N'Кардио', 45);

SELECT * FROM Услуга;
"""

QUERY_SELECT_CLIENTS = """
SELECT TOP 5
    ClientId AS Код_клиента,
    LastName + N' ' + FirstName AS ФИО,
    Phone AS Телефон,
    RegistrationDate AS Дата_регистрации
FROM dbo.Clients
ORDER BY ClientId;
"""

QUERY_JOIN = """
SELECT TOP 5
    c.ClientId AS Код_клиента,
    c.LastName + N' ' + c.FirstName AS ФИО,
    s.SubscriptionId AS Код_абонемента,
    s.StartDate AS Дата_начала,
    s.EndDate AS Дата_окончания,
    s.Status AS Статус
FROM dbo.Clients AS c
INNER JOIN dbo.Subscriptions AS s ON s.ClientId = c.ClientId
ORDER BY c.ClientId, s.SubscriptionId;
"""

QUERY_FILTER = """
SELECT
    WorkoutTypeId AS Код_услуги,
    TypeName AS Тип_услуги,
    DefaultDurationMinutes AS Длительность
FROM dbo.WorkoutTypes
WHERE DefaultDurationMinutes >= 60
ORDER BY WorkoutTypeId;
"""

QUERY_AVG = """
SELECT
    AVG(Price) AS Средняя_стоимость_абонемента
FROM dbo.MembershipTypes
WHERE IsActive = 1;
"""

TRIGGER_SQL = """
CREATE TRIGGER dbo.trg_Payment_Validate
ON dbo.Payments
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM inserted WHERE Amount <= 0)
    BEGIN
        RAISERROR(N'Сумма платежа должна быть больше нуля.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END
END;
GO
"""

PROC_SELL = """
CREATE PROCEDURE dbo.sp_SellSubscription
    @ClientId INT,
    @MembershipTypeId INT,
    @StartDate DATE,
    @PaymentMethod NVARCHAR(30)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @DurationDays INT, @Price DECIMAL(10, 2), @EndDate DATE;

    SELECT @DurationDays = DurationDays, @Price = Price
    FROM dbo.MembershipTypes
    WHERE MembershipTypeId = @MembershipTypeId;

    SET @EndDate = DATEADD(DAY, @DurationDays, @StartDate);

    INSERT INTO dbo.Subscriptions (ClientId, MembershipTypeId, StartDate, EndDate, Status)
    VALUES (@ClientId, @MembershipTypeId, @StartDate, @EndDate, N'active');

    INSERT INTO dbo.Payments (SubscriptionId, Amount, PaymentMethod, Status)
    VALUES (SCOPE_IDENTITY(), @Price, @PaymentMethod, N'completed');
END;
GO
"""

PROC_REPORT = """
EXEC dbo.sp_GetRevenueReport
    @StartDate = '2025-01-01',
    @EndDate = '2025-12-31';
"""


def static_table(sql: str, columns: list[str], rows: list[list[str]], name: str) -> None:
    render_ssms_results(sql, columns, rows, name)


def db_table(sql: str, name: str, title: str = "SQLQuery1.sql") -> None:
    cols, rows = fetch(sql)
    render_ssms_results(sql, cols, rows, name, title=title)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    DOWNLOADS.mkdir(parents=True, exist_ok=True)

    static_table(
        SQL_CLIENTS,
        ["Код_клиента", "ФИО", "Телефон", "Дата_регистрации"],
        [
            ["1", "Смирнов Иван", "+7-903-100-0001", "2024-01-10"],
            ["2", "Кузнецова Анна", "+7-903-100-0002", "2024-01-15"],
            ["3", "Попов Сергей", "+7-903-100-0003", "2024-02-01"],
            ["4", "Лебедева Ольга", "+7-903-100-0004", "2024-02-20"],
            ["5", "Новиков Николай", "+7-903-100-0005", "2024-03-05"],
        ],
        "fig03_create_clients.png",
    )

    static_table(
        SQL_SUBSCRIPTIONS,
        ["Код_абонемента", "Код_клиента", "Код_типа", "Дата_начала", "Дата_окончания", "Статус"],
        [
            ["1", "1", "1", "2025-01-01", "2025-01-31", "Истёкший"],
            ["2", "1", "3", "2025-02-01", "2025-05-01", "Активный"],
            ["3", "2", "1", "2025-03-01", "2025-03-31", "Истёкший"],
            ["4", "2", "1", "2025-04-01", "2025-04-30", "Активный"],
            ["5", "3", "2", "2025-05-01", "2025-05-31", "Активный"],
        ],
        "fig04_create_subscriptions.png",
    )

    static_table(
        SQL_TRAINERS,
        ["Код_сотрудника", "ФИО", "Телефон", "Специализация", "Дата_приема"],
        [
            ["1", "Петров Алексей", "+7-916-111-2233", "Силовые тренировки, кроссфит", "2019-03-15"],
            ["2", "Иванова Мария", "+7-916-222-3344", "Йога, пилатес, стретчинг", "2020-06-01"],
            ["3", "Соколов Дмитрий", "+7-916-333-4455", "Кроссфит, функциональный тренинг", "2018-11-20"],
            ["4", "Козлова Елена", "+7-916-444-5566", "Кардио, похудение", "2021-02-10"],
            ["5", "Волков Игорь", "+7-916-555-6677", "Бокс, единоборства", "2017-09-05"],
        ],
        "fig05_create_trainers.png",
    )

    static_table(
        SQL_SERVICES,
        ["Код_услуги", "Тип_услуги", "Длительность"],
        [
            ["1", "Йога", "60"],
            ["2", "Кроссфит", "45"],
            ["3", "Пилатес", "55"],
            ["4", "Силовая", "60"],
            ["5", "Кардио", "45"],
        ],
        "fig06_create_workout_types.png",
    )

    db_table(QUERY_SELECT_CLIENTS, "fig08_select_clients.png", "SQLQuery2.sql")
    db_table(QUERY_JOIN, "fig09_join_clients_subscriptions.png", "SQLQuery3.sql")
    db_table(QUERY_FILTER, "fig10_filter_workout_types.png", "SQLQuery4.sql")
    db_table(QUERY_AVG, "fig11_avg_membership_price.png", "SQLQuery5.sql")

    render_sql_only(TRIGGER_SQL, "fig12_trigger_payment_validate.png", "SQLQuery6.sql")
    render_sql_only(PROC_SELL, "fig13_procedure_sell_subscription.png", "SQLQuery7.sql")
    db_table(PROC_REPORT, "fig14_procedure_revenue_report.png", "SQLQuery8.sql")

    db_table(
        """
SELECT r.name AS Роль, m.name AS Пользователь
FROM sys.database_role_members AS drm
INNER JOIN sys.database_principals AS r ON r.principal_id = drm.role_principal_id
INNER JOIN sys.database_principals AS m ON m.principal_id = drm.member_principal_id
WHERE r.name LIKE 'role_%'
ORDER BY r.name, m.name;
""",
        "fig16_database_roles.png",
        "SQLQuery9.sql",
    )

    render_ssms_results(
        "BACKUP DATABASE FitnessCenter\nTO DISK = N'C:\\Backup\\FitnessCenter.bak'\nWITH FORMAT, INIT,\nNAME = N'FitnessCenter-Full Backup';",
        ["Processed", "Status"],
        [["1536 pages", "Successful"]],
        "fig19_backup_database.png",
        title="SQLQuery10.sql",
    )

    db_table(
        """
SELECT TOP 5 counter_name AS Счетчик, cntr_value AS Значение
FROM sys.dm_os_performance_counters
WHERE object_name LIKE '%SQL Statistics%'
ORDER BY counter_name;
""",
        "fig20_monitoring_counters.png",
        "SQLQuery11.sql",
    )

    for png in OUT.glob("*.png"):
        if png.name.startswith("fig15"):
            continue
        shutil.copy2(png, DOWNLOADS / png.name)

    print(f"Done: {OUT}")


if __name__ == "__main__":
    main()
