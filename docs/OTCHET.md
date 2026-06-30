# ОТЧЁТ ПО УЧЕБНОЙ ПРАКТИКЕ

**Тема:** Разработка, администрирование и защита базы данных информационной системы фитнес-центра на MSSQL

**Предметная область:** Фитнес-центр (Fitness Center)

**СУБД:** Microsoft SQL Server 2022 Developer  
**Клиентское приложение:** Python 3.14, CustomTkinter (тёмная монохромная тема)  
**Архитектура приложения:** Гексагональная (domain / application / infrastructure / presentation)

---

## Содержание

1. [Введение](#1-введение)
2. [Построение концептуальной модели](#2-построение-концептуальной-модели)
3. [Построение логической модели](#3-построение-логической-модели)
4. [Физическое проектирование](#4-физическое-проектирование)
5. [Администрирование и безопасность](#5-администрирование-и-безопасность)
6. [Заключение](#6-заключение)
7. [Список источников](#7-список-источников)
8. [Приложения](#8-приложения)

---

## 1. Введение

### 1.1. Актуальность темы

Современный фитнес-центр представляет собой сложную организационную систему, включающую учёт клиентов, продажу абонементов, планирование групповых и персональных тренировок, управление персоналом и финансовую отчётность. Эффективное функционирование такого предприятия невозможно без централизованного хранения данных и надёжной системы управления ими. База данных является ядром информационной системы (ИС), обеспечивающей целостность, согласованность и безопасность данных.

Актуальность разработки специализированной ИС для фитнес-центра обусловлена необходимостью автоматизации рутинных операций ресепшена, снижения числа ошибок при оформлении абонементов, контроля загрузки залов и тренеров, а также формирования аналитической отчётности для руководства.

### 1.2. Цель и задачи практики

**Цель практики** — проектирование, реализация и администрирование реляционной базы данных `FitnessCenter` на платформе Microsoft SQL Server 2022 Developer, а также разработка клиентского приложения для работы с данными.

**Задачи:**

1. Провести анализ предметной области и выделить основные сущности и связи.
2. Построить концептуальную и логическую модели данных в третьей нормальной форме (3НФ).
3. Реализовать физическую схему базы данных: таблицы, ограничения целостности, индексы.
4. Разработать хранимые процедуры и триггеры для автоматизации бизнес-логики.
5. Настроить систему безопасности: роли, учётные записи, аудит изменений.
6. Создать настольное клиентское приложение на Python с графическим интерфейсом CustomTkinter.
7. Провести тестирование и подготовить документацию.

### 1.3. Объект и предмет исследования

**Объект исследования** — информационная система управления деятельностью фитнес-центра.

**Предмет исследования** — методы проектирования, администрирования и защиты реляционных баз данных на СУБД Microsoft SQL Server.

### 1.4. Используемые технологии

| Компонент | Технология |
|-----------|------------|
| СУБД | Microsoft SQL Server 2022 Developer |
| Язык запросов | Transact-SQL (T-SQL) |
| Серверный слой | Хранимые процедуры, триггеры, роли БД |
| Клиентское приложение | Python 3.14 |
| Доступ к данным | pyodbc, ODBC Driver 17 for SQL Server |
| Архитектура приложения | Гексагональная (ports & adapters) |
| GUI | CustomTkinter (тёмная монохромная тема) |
| Конфигурация | pydantic-settings, python-dotenv |

---

## 2. Построение концептуальной модели

### 2.1. Анализ предметной области

Фитнес-центр осуществляет следующие основные виды деятельности:

- **Регистрация и ведение клиентской базы** — сбор персональных данных, контактов, истории посещений.
- **Продажа абонементов** — оформление подписок различных типов (месячные, квартальные, годовые, разовые, семейные).
- **Планирование тренировок** — составление расписания групповых занятий с привязкой к тренеру, залу и типу тренировки.
- **Регистрация участников** — запись клиентов на конкретные тренировки, учёт посещаемости.
- **Финансовый учёт** — приём платежей за абонементы, формирование отчётов о выручке.
- **Управление персоналом** — учёт тренеров, их специализаций и расписания.
- **Администрирование** — управление пользователями системы, аудит изменений, резервное копирование.

### 2.2. Выделение сущностей

В результате анализа выделены следующие основные сущности предметной области:

| Сущность | Описание |
|----------|----------|
| **Client (Клиент)** | Физическое лицо, посещающее фитнес-центр |
| **Subscription (Абонемент)** | Договор между клиентом и центром на оказание услуг в определённый период |
| **MembershipType (Тип абонемента)** | Справочник тарифных планов с ценой и сроком действия |
| **Trainer (Тренер)** | Сотрудник, проводящий тренировки |
| **Workout (Тренировка)** | Запланированное групповое занятие |
| **WorkoutType (Тип тренировки)** | Справочник видов занятий (йога, кроссфит, пилатес и др.) |
| **Hall (Зал)** | Помещение для проведения тренировок |
| **WorkoutParticipant (Участник тренировки)** | Связь клиента с конкретной тренировкой |
| **Payment (Платёж)** | Финансовая операция по оплате абонемента |
| **User (Пользователь)** | Учётная запись сотрудника для доступа к ИС |
| **AuditLog (Журнал аудита)** | Запись изменений критичных данных |

### 2.3. Описание связей (ER-модель)

Концептуальная ER-модель включает следующие связи:

```
MembershipTypes ──< Subscriptions >── Clients
                        │
                        └──< Payments

WorkoutTypes ──< Workouts >── Trainers
                    │
                    ├── Halls
                    └──< WorkoutParticipants >── Clients

Trainers ──< Users (опционально, для учётных записей тренеров)

Subscriptions ──> Users (SoldByUserId — кто оформил продажу)
Payments ──> Users (ProcessedByUserId — кто провёл платёж)
```

**Типы связей:**

- Клиент — Абонемент: **1:N** (один клиент может иметь несколько абонементов за историю).
- Тип абонемента — Абонемент: **1:N**.
- Абонемент — Платёж: **1:N** (в текущей реализации один платёж при продаже).
- Тренер — Тренировка: **1:N**.
- Зал — Тренировка: **1:N**.
- Тип тренировки — Тренировка: **1:N**.
- Тренировка — Участник: **1:N** (связь M:N между Client и Workout реализована через WorkoutParticipants).
- Клиент — Участник: **1:N**.

### 2.4. Атрибуты ключевых сущностей

**Client:** идентификатор, имя, фамилия, email, телефон, дата рождения, дата регистрации, статус активности, примечания.

**Subscription:** идентификатор, клиент, тип абонемента, даты начала и окончания, статус (active / expired / cancelled / suspended), продавец.

**Trainer:** идентификатор, ФИО, email, телефон, специализация, дата приёма на работу, статус.

**Workout:** идентификатор, тип, тренер, зал, время начала и окончания, статус (scheduled / in_progress / completed / cancelled), примечания.

**Hall:** идентификатор, название, вместимость, этаж, описание, статус.

### 2.5. Диаграмма концептуальной модели

```mermaid
erDiagram
    Clients ||--o{ Subscriptions : has
    MembershipTypes ||--o{ Subscriptions : defines
    Subscriptions ||--o{ Payments : paid_by
    Clients ||--o{ WorkoutParticipants : participates
    Workouts ||--o{ WorkoutParticipants : includes
    WorkoutTypes ||--o{ Workouts : categorizes
    Trainers ||--o{ Workouts : conducts
    Halls ||--o{ Workouts : hosts
    Trainers ||--o| Users : linked_to
    Users ||--o{ Subscriptions : sells
    Users ||--o{ Payments : processes
```

---

## 3. Построение логической модели

### 3.1. Нормализация до 3НФ

Логическая модель спроектирована в **третьей нормальной форме (3НФ)**:

- **1НФ:** все атрибуты атомарны; повторяющихся групп нет.
- **2НФ:** каждый неключевой атрибут полностью зависит от первичного ключа; справочники `MembershipTypes`, `WorkoutTypes`, `Halls` вынесены отдельно.
- **3НФ:** транзитивных зависимостей нет; цена и длительность абонемента хранятся в `MembershipTypes`, а не дублируются в `Subscriptions`.

### 3.2. Структура таблиц базы данных FitnessCenter

База данных содержит **11 таблиц**:

| № | Таблица | Назначение | Первичный ключ |
|---|---------|------------|----------------|
| 1 | Clients | Клиенты | ClientId (IDENTITY) |
| 2 | MembershipTypes | Типы абонементов | MembershipTypeId |
| 3 | Subscriptions | Абонементы клиентов | SubscriptionId |
| 4 | Trainers | Тренеры | TrainerId |
| 5 | Halls | Залы | HallId |
| 6 | WorkoutTypes | Типы тренировок | WorkoutTypeId |
| 7 | Workouts | Расписание тренировок | WorkoutId |
| 8 | WorkoutParticipants | Участники тренировок | ParticipantId |
| 9 | Payments | Платежи | PaymentId |
| 10 | Users | Пользователи ИС | UserId |
| 11 | AuditLog | Журнал аудита | AuditId (BIGINT) |

### 3.3. Ограничения целостности

Для обеспечения корректности данных применены:

- **Первичные ключи (PK)** — на всех таблицах.
- **Внешние ключи (FK)** — связи между Clients, Subscriptions, Payments, Workouts и справочниками.
- **Уникальные ограничения (UQ)** — Email клиентов и тренеров, Username пользователей, названия типов и залов.
- **Проверочные ограничения (CHECK)** — положительная цена и длительность, корректные статусы, дата окончания ≥ даты начала, допустимые способы оплаты.
- **Значения по умолчанию (DEFAULT)** — даты создания, статусы «active» / «scheduled» / «completed».

### 3.4. Индексы

Для оптимизации запросов созданы некластеризованные индексы:

- `IX_Clients_LastName_FirstName`, `IX_Clients_IsActive`
- `IX_Subscriptions_ClientId`, `IX_Subscriptions_Status_EndDate`
- `IX_Workouts_ScheduledStart`, `IX_Workouts_TrainerId`
- `IX_WorkoutParticipants_ClientId`
- `IX_Payments_SubscriptionId`, `IX_Payments_PaymentDate`
- `IX_AuditLog_TableName_RecordId`
- `IX_Users_Role` (фильтрованный индекс)

### 3.5. Примеры SQL-запросов

**Запрос 1. Список активных абонементов с данными клиента:**

```sql
SELECT
    c.LastName + N' ' + c.FirstName AS ClientName,
    mt.TypeName,
    s.StartDate,
    s.EndDate,
    s.Status
FROM dbo.Subscriptions AS s
INNER JOIN dbo.Clients AS c ON c.ClientId = s.ClientId
INNER JOIN dbo.MembershipTypes AS mt ON mt.MembershipTypeId = s.MembershipTypeId
WHERE s.Status = N'active'
ORDER BY s.EndDate;
```

**Запрос 2. Расписание тренировок на ближайшую неделю:**

```sql
SELECT
    w.WorkoutId,
    wt.TypeName,
    t.FirstName + N' ' + t.LastName AS TrainerName,
    h.HallName,
    w.ScheduledStart,
    w.ScheduledEnd,
    w.Status
FROM dbo.Workouts AS w
INNER JOIN dbo.WorkoutTypes AS wt ON wt.WorkoutTypeId = w.WorkoutTypeId
INNER JOIN dbo.Trainers AS t ON t.TrainerId = w.TrainerId
INNER JOIN dbo.Halls AS h ON h.HallId = w.HallId
WHERE w.ScheduledStart BETWEEN SYSUTCDATETIME() AND DATEADD(DAY, 7, SYSUTCDATETIME())
  AND w.Status = N'scheduled'
ORDER BY w.ScheduledStart;
```

**Запрос 3. Выручка по способам оплаты за период:**

```sql
SELECT
    PaymentMethod,
    COUNT(*) AS PaymentCount,
    SUM(Amount) AS TotalRevenue
FROM dbo.Payments
WHERE Status = N'completed'
  AND CAST(PaymentDate AS DATE) BETWEEN '2025-06-01' AND '2025-06-30'
GROUP BY PaymentMethod
ORDER BY TotalRevenue DESC;
```

**Запрос 4. Клиенты, зарегистрированные на конкретную тренировку:**

```sql
SELECT
    c.LastName,
    c.FirstName,
    wp.RegisteredAt,
    wp.Attended
FROM dbo.WorkoutParticipants AS wp
INNER JOIN dbo.Clients AS c ON c.ClientId = wp.ClientId
WHERE wp.WorkoutId = 7
ORDER BY wp.RegisteredAt;
```

---

## 4. Физическое проектирование

### 4.1. Развёртывание на Microsoft SQL Server 2022

База данных `FitnessCenter` создаётся скриптом `database/01_schema.sql`. Развёртывание выполняется последовательным запуском четырёх SQL-скриптов:

1. `01_schema.sql` — создание БД, таблиц, ограничений, индексов.
2. `02_triggers_procedures.sql` — триггеры и хранимые процедуры.
3. `03_security.sql` — логины, пользователи, роли, права доступа.
4. `04_seed_data.sql` — тестовые данные.

### 4.2. Хранимые процедуры

Реализовано **5 хранимых процедур**:

| Процедура | Назначение |
|-----------|------------|
| `sp_RegisterClient` | Регистрация нового клиента с проверкой уникальности email и корректности данных |
| `sp_SellSubscription` | Продажа абонемента: создание записи в Subscriptions и Payments в одной транзакции |
| `sp_ScheduleWorkout` | Планирование тренировки с проверкой двойного бронирования тренера и зала |
| `sp_GetClientWorkouts` | Получение истории тренировок клиента за указанный период |
| `sp_GetRevenueReport` | Формирование отчёта о выручке по способам оплаты и типам абонементов |

**Пример использования `sp_SellSubscription`:**

```sql
DECLARE @SubId INT, @PayId INT;

EXEC dbo.sp_SellSubscription
    @ClientId = 1,
    @MembershipTypeId = 1,
    @StartDate = '2025-07-01',
    @SoldByUserId = 5,
    @PaymentMethod = N'card',
    @NewSubscriptionId = @SubId OUTPUT,
    @NewPaymentId = @PayId OUTPUT;

SELECT @SubId AS SubscriptionId, @PayId AS PaymentId;
```

### 4.3. Триггеры

Реализовано **2 триггера**:

**1. `trg_Subscription_Audit`** — срабатывает AFTER INSERT, UPDATE, DELETE на таблице `Subscriptions`. Записывает в `AuditLog` старые и новые значения изменённых полей, имя пользователя (`SUSER_SNAME()`) и время изменения. Обеспечивает прослеживаемость операций с абонементами.

**2. `trg_Payment_Validate`** — срабатывает AFTER INSERT, UPDATE на таблице `Payments`. Проверяет, что сумма платежа > 0, способ оплаты и статус соответствуют допустимым значениям. При нарушении выполняет `ROLLBACK TRANSACTION`.

### 4.4. Клиентское приложение на Python

#### 4.4.1. Архитектура

Приложение построено по принципам **гексагональной архитектуры** (ports and adapters):

```
presentation/     ← GUI (CustomTkinter): экраны, виджеты, тема
application/      ← Сервисы и порты (use cases, интерфейсы репозиториев)
domain/           ← Доменные сущности и value objects
infrastructure/   ← Реализация репозиториев (pyodbc → MSSQL)
bootstrap.py      ← Composition root (связывание зависимостей)
```

**Доменные сущности:** `Client`, `Subscription`, `Trainer`, `Workout`, `Hall`, `Payment`.

**Сервисы приложения:** `AuthService`, `ClientService`, `SubscriptionService`, `WorkoutService`, `ReportService`.

**Репозитории:** `ClientRepository`, `SubscriptionRepository`, `TrainerRepository`, `WorkoutRepository`, `HallRepository`, `PaymentRepository`, `AuthRepository`.

#### 4.4.2. Графический интерфейс

Интерфейс реализован на **CustomTkinter** в **тёмной монохромной** цветовой схеме:

- Фон: `#121212`, поверхности: `#1E1E1E`
- Текст: `#E0E0E0` / `#9E9E9E`
- Шрифт: Segoe UI
- Боковая панель навигации шириной 220 px

**Разделы приложения:**

| Раздел | Функциональность |
|--------|------------------|
| Панель | Сводная статистика: клиенты, абонементы, выручка, тренировки, тренеры |
| Клиенты | CRUD-операции с клиентской базой |
| Абонементы | Продажа и отмена абонементов |
| Тренировки | Планирование занятий, регистрация участников |
| Отчёты | Финансовая аналитика за выбранный период |

#### 4.4.3. Подключение к базе данных

Параметры подключения задаются в файле `.env`:

```
DB_SERVER=localhost
DB_NAME=FitnessCenter
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_TRUSTED_CONNECTION=yes
```

Доступ к данным осуществляется через библиотеку **pyodbc** с использованием Windows Authentication (Trusted Connection).

---

## 5. Администрирование и безопасность

### 5.1. Ролевая модель доступа

В базе данных определены **4 роли**:

| Роль | Назначение | Основные права |
|------|------------|----------------|
| `role_admin` | Администратор | Полный доступ ко всем объектам схемы dbo (SELECT, INSERT, UPDATE, DELETE, EXECUTE) |
| `role_manager` | Менеджер | Управление клиентами, абонементами, платежами, тренировками; просмотр аудита; выполнение всех процедур |
| `role_trainer` | Тренер | Просмотр расписания, клиентов; управление участниками тренировок |
| `role_receptionist` | Ресепшн | Регистрация клиентов, продажа абонементов, регистрация на тренировки |

**SQL Server logins** (уровень экземпляра):

| Login | Пароль | Роль БД |
|-------|--------|---------|
| fc_admin | Fc@Admin2026! | role_admin |
| fc_manager | Fc@Manager2026! | role_manager |
| fc_trainer | Fc@Trainer2026! | role_trainer |
| fc_receptionist | Fc@Reception2026! | role_receptionist |

Принцип **минимальных привилегий** реализован через разграничение прав: ресепшн не может удалять записи, тренер не может продавать абонементы, менеджер не имеет доступа к управлению пользователями.

### 5.2. Аутентификация в приложении

Учётные записи приложения хранятся в таблице `Users`. Пароли хешируются алгоритмом **SHA-256** перед сравнением. Роли приложения (`admin`, `manager`, `trainer`, `receptionist`) соответствуют должностным обязанностям сотрудников.

### 5.3. Аудит изменений

Триггер `trg_Subscription_Audit` автоматически фиксирует все изменения в таблице `Subscriptions` в журнале `AuditLog`:

- Имя таблицы и идентификатор записи
- Тип операции (INSERT / UPDATE / DELETE)
- Старые и новые значения полей
- Имя пользователя СУБД и время изменения

Это обеспечивает возможность расследования инцидентов и контроля действий персонала.

### 5.4. Резервное копирование

**Рекомендуемая стратегия резервного копирования:**

**Полная резервная копия (еженедельно):**

```sql
BACKUP DATABASE FitnessCenter
TO DISK = N'C:\Backup\FitnessCenter_Full.bak'
WITH FORMAT, INIT, NAME = N'FitnessCenter-Full Backup',
     COMPRESSION, STATS = 10;
```

**Дифференциальная копия (ежедневно):**

```sql
BACKUP DATABASE FitnessCenter
TO DISK = N'C:\Backup\FitnessCenter_Diff.bak'
WITH DIFFERENTIAL, INIT, NAME = N'FitnessCenter-Diff Backup',
     COMPRESSION, STATS = 10;
```

**Журнал транзакций (каждый час при высокой нагрузке):**

```sql
BACKUP LOG FitnessCenter
TO DISK = N'C:\Backup\FitnessCenter_Log.trn'
WITH INIT, NAME = N'FitnessCenter-Log Backup', STATS = 10;
```

**Восстановление из полной копии:**

```sql
USE master;
ALTER DATABASE FitnessCenter SET SINGLE_USER WITH ROLLBACK IMMEDIATE;

RESTORE DATABASE FitnessCenter
FROM DISK = N'C:\Backup\FitnessCenter_Full.bak'
WITH REPLACE;

ALTER DATABASE FitnessCenter SET MULTI_USER;
```

### 5.5. Тестирование

Тестирование проводилось на нескольких уровнях:

1. **Модульное тестирование** — проверка сервисов аутентификации, регистрации клиентов (файл `tests/test_backend.py`).
2. **Тестирование ограничений БД** — попытки вставки некорректных данных (отрицательная сумма платежа, дублирующий email).
3. **Тестирование триггеров** — проверка записи в AuditLog при изменении абонемента; откат транзакции при невалидном платеже.
4. **Тестирование процедур** — проверка двойного бронирования тренера/зала в `sp_ScheduleWorkout`; атомарность продажи в `sp_SellSubscription`.
5. **Интеграционное тестирование GUI** — проверка всех экранов приложения, CRUD-операций, формирования отчётов.

**Результаты:** все ключевые сценарии работают корректно; ограничения целостности и триггеры предотвращают некорректные операции.

---

## 6. Заключение

В ходе учебной практики была спроектирована и реализована информационная система фитнес-центра, включающая реляционную базу данных `FitnessCenter` на Microsoft SQL Server 2022 Developer и настольное клиентское приложение на Python 3.14 с графическим интерфейсом CustomTkinter.

**Основные результаты работы:**

1. Разработана концептуальная и логическая модель данных в 3НФ, включающая 11 таблиц с полным набором ограничений целостности и индексов.
2. Реализованы 5 хранимых процедур для автоматизации ключевых бизнес-операций и 2 триггера для аудита и валидации данных.
3. Настроена система безопасности с 4 ролями базы данных и разграничением прав доступа по принципу минимальных привилегий.
4. Создано клиентское приложение с гексагональной архитектурой, обеспечивающее удобную работу с данными через тёмный монохромный интерфейс.
5. Подготовлены инструкции по резервному копированию, документация и руководство пользователя.

Поставленная цель практики достигнута. Разработанная система может быть использована в качестве основы для реальной ИС фитнес-центра с возможностью дальнейшего расширения функциональности (мобильное приложение для клиентов, интеграция с платёжными системами, расширенная аналитика).

---

## 7. Список источников

1. Коннolly, Т. Базы данных. Проектирование, реализация и сопровождение. Теория и практика / Т. Коннolly, К. Бегг. — 3-е изд. — М.: Вильямс, 2016. — 1440 с.

2. Date, C. J. An Introduction to Database Systems / C. J. Date. — 8th ed. — Boston: Addison-Wesley, 2004. — 1024 p.

3. Microsoft Docs. SQL Server Technical Documentation [Электронный ресурс]. — URL: https://learn.microsoft.com/en-us/sql/sql-server/ (дата обращения: 29.06.2025).

4. Microsoft Docs. Database Engine Permissions [Электронный ресурс]. — URL: https://learn.microsoft.com/en-us/sql/relational-databases/security/permissions-database-engine (дата обращения: 29.06.2025).

5. Microsoft Docs. Back Up and Restore of SQL Server Databases [Электронный ресурс]. — URL: https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/ (дата обращения: 29.06.2025).

6. Fowler, M. Patterns of Enterprise Application Architecture / M. Fowler. — Boston: Addison-Wesley, 2002. — 560 p.

7. Cockburn, A. Hexagonal Architecture [Электронный ресурс] // Alistair Cockburn. — URL: https://alistair.cockburn.us/hexagonal-architecture/ (дата обращения: 29.06.2025).

8. CustomTkinter Documentation [Электронный ресурс]. — URL: https://customtkinter.tomschimansky.com/ (дата обращения: 29.06.2025).

9. Python Software Foundation. Python Documentation [Электронный ресурс]. — URL: https://docs.python.org/3/ (дата обращения: 29.06.2025).

10. pyodbc Documentation [Электронный ресурс]. — URL: https://github.com/mkleehammer/pyodbc/wiki (дата обращения: 29.06.2025).

11. ГOST Р ИСО/МЭК 27001-2021. Информационная технология. Методы и средства обеспечения безопасности. Системы менеджмента информационной безопасности. Требования. — М.: Стандартинформ, 2021.

12. Кузнецов, С. Д. Основы баз данных / С. Д. Кузнецов. — 2-е изд. — М.: Интернет-Университет Информационных Технологий (ИНТУИТ), 2017. — 484 с.

---

## 8. Приложения

### Приложение А. Учётные записи приложения

| Логин | Пароль | Роль |
|-------|--------|------|
| admin | admin123 | Администратор |
| manager_olga | manager123 | Менеджер |
| trainer_petrov | trainer123 | Тренер |
| trainer_ivanova | trainer123 | Тренер |
| reception_anna | reception123 | Ресепшн |

### Приложение Б. Учётные записи SQL Server

| Login | Пароль | Роль БД |
|-------|--------|---------|
| fc_admin | Fc@Admin2026! | role_admin |
| fc_manager | Fc@Manager2026! | role_manager |
| fc_trainer | Fc@Trainer2026! | role_trainer |
| fc_receptionist | Fc@Reception2026! | role_receptionist |

### Приложение В. Инструкция по развёртыванию и запуску

**Требования:**

- Windows 10/11
- SQL Server 2022 Developer (или Express)
- Python 3.14 (или 3.12+)
- ODBC Driver 17 for SQL Server

**Шаг 1. Развёртывание базы данных**

```powershell
cd C:\Users\alexa\Projects\fitness-center-db
sqlcmd -S localhost -E -i database\01_schema.sql
sqlcmd -S localhost -E -i database\02_triggers_procedures.sql
sqlcmd -S localhost -E -i database\03_security.sql
sqlcmd -S localhost -E -i database\04_seed_data.sql
```

**Шаг 2. Настройка окружения Python**

```powershell
copy .env.example .env
pip install -r requirements.txt
```

**Шаг 3. Запуск приложения**

```powershell
python main.py
```

**Шаг 4. Вход в систему**

На экране входа введите логин и пароль из Приложения А (например, `admin` / `admin123`).

### Приложение Г. Структура файлов проекта

```
fitness-center-db/
├── database/
│   ├── 01_schema.sql
│   ├── 02_triggers_procedures.sql
│   ├── 03_security.sql
│   └── 04_seed_data.sql
├── src/
│   ├── domain/
│   ├── application/
│   ├── infrastructure/
│   └── presentation/
├── docs/
│   ├── OTCHET.md
│   └── RUKOVODSTVO_POLZOVATELYA.md
├── tests/
├── main.py
├── requirements.txt
└── .env.example
```

### Приложение Д. Тестовые данные

После выполнения `04_seed_data.sql` в базе содержится:

- 6 типов абонементов
- 7 типов тренировок
- 3 зала
- 5 тренеров
- 5 пользователей приложения
- 12 клиентов
- 14 абонементов
- 14 платежей
- 13 тренировок
- 28 записей участников тренировок

---

*Отчёт подготовлен в рамках учебной практики по дисциплине «Базы данных».*
