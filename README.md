# Фитнес-центр — информационная система

Учебная практика: разработка, администрирование и защита базы данных на **Microsoft SQL Server** с клиентским приложением на **Python (CustomTkinter)**.

## Требования

- Windows 10/11
- SQL Server 2022 (Developer или Express)
- Python 3.12+
- ODBC Driver 17 for SQL Server

## Быстрый старт

### 1. Развернуть базу данных

В SSMS или через `sqlcmd` выполните скрипты **по порядку**:

```powershell
cd C:\Users\alexa\Projects\fitness-center-db
sqlcmd -S localhost -E -f 65001 -i database\01_schema.sql
sqlcmd -S localhost -E -f 65001 -i database\02_triggers_procedures.sql
sqlcmd -S localhost -E -f 65001 -i database\03_security.sql
sqlcmd -S localhost -E -f 65001 -i database\04_seed_data.sql
```

### 2. Настроить окружение

```powershell
copy .env.example .env
pip install -r requirements.txt
```

### 3. Запустить приложение

```powershell
python main.py
```

Откройте проект в **PyCharm**: `File → Open → fitness-center-db`.

## Учётные записи приложения

| Логин | Пароль | Роль |
|-------|--------|------|
| `admin` | `admin123` | Администратор |
| `manager_olga` | `manager123` | Менеджер |
| `trainer_petrov` | `trainer123` | Тренер |
| `reception_anna` | `reception123` | Ресепшн |

## Структура проекта

```
fitness-center-db/
├── database/          # SQL-скрипты (схема, процедуры, безопасность, данные)
├── src/
│   ├── domain/        # Доменные сущности
│   ├── application/   # Сервисы и порты (use cases)
│   ├── infrastructure/# Репозитории MSSQL (pyodbc)
│   └── presentation/  # GUI CustomTkinter
├── docs/              # Отчёт и руководство пользователя
├── main.py            # Точка входа
└── requirements.txt
```

## SQL Server logins (администрирование БД)

| Login | Пароль | Роль БД |
|-------|--------|---------|
| `fc_admin` | `Fc@Admin2026!` | role_admin |
| `fc_manager` | `Fc@Manager2026!` | role_manager |
| `fc_trainer` | `Fc@Trainer2026!` | role_trainer |
| `fc_receptionist` | `Fc@Reception2026!` | role_receptionist |

## Документация

- [Отчёт о практике](docs/OTCHET.md)
- [Руководство пользователя](docs/RUKOVODSTVO_POLZOVATELYA.md)
