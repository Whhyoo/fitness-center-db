/*
    Fitness Center Database - Seed Data
    Database: FitnessCenter

    Realistic sample data for development and testing.
    Safe to re-run: checks for existing data before inserting.
*/

USE FitnessCenter;
GO

SET NOCOUNT ON;

/* ============================================================================
   Membership Types (Абонементы)
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.MembershipTypes)
BEGIN
    INSERT INTO dbo.MembershipTypes (TypeName, Description, DurationDays, Price, MaxVisitsPerMonth)
    VALUES
        (N'Месячный стандарт', N'Безлимитный доступ в зал на 30 дней', 30, 3500.00, NULL),
        (N'Месячный лайт', N'До 12 посещений в месяц', 30, 2500.00, 12),
        (N'Квартальный', N'Безлимитный доступ на 90 дней', 90, 9000.00, NULL),
        (N'Годовой VIP', N'Безлимит + персональные консультации', 365, 30000.00, NULL),
        (N'Разовое посещение', N'Одно посещение зала', 1, 500.00, 1),
        (N'Семейный', N'Для двух человек на 30 дней', 30, 6000.00, NULL);
END
GO

/* ============================================================================
   Workout Types
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.WorkoutTypes)
BEGIN
    INSERT INTO dbo.WorkoutTypes (TypeName, Description, DefaultDurationMinutes, MaxParticipants)
    VALUES
        (N'Йога', N'Групповая йога для всех уровней', 60, 20),
        (N'Кроссфит', N'Высокоинтенсивная функциональная тренировка', 45, 15),
        (N'Пилатес', N'Укрепление корпуса и гибкость', 55, 18),
        (N'Силовая', N'Тренировка с отягощениями', 60, 12),
        (N'Кардио', N'Интервальная кардио-тренировка', 45, 25),
        (N'Стретчинг', N'Растяжка и восстановление', 40, 20),
        (N'Бокс', N'Групповой бокс для начинающих', 60, 16);
END
GO

/* ============================================================================
   Halls (Залы)
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Halls)
BEGIN
    INSERT INTO dbo.Halls (HallName, Capacity, FloorNumber, Description)
    VALUES
        (N'Основной зал', 40, 1, N'Универсальный тренажёрный зал'),
        (N'Зал групповых программ', 25, 2, N'Зал для йоги, пилатеса и аэробики'),
        (N'Зал единоборств', 20, 1, N'Зона для бокса и единоборств');
END
GO

/* ============================================================================
   Trainers
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Trainers)
BEGIN
    INSERT INTO dbo.Trainers (FirstName, LastName, Email, Phone, Specialization, HireDate)
    VALUES
        (N'Алексей', N'Петров', N'petrov.a@fitnesscenter.ru', N'+7-916-111-2233', N'Силовые тренировки, кроссфит', '2019-03-15'),
        (N'Мария', N'Иванова', N'ivanova.m@fitnesscenter.ru', N'+7-916-222-3344', N'Йога, пилатес, стретчинг', '2020-06-01'),
        (N'Дмитрий', N'Соколов', N'sokolov.d@fitnesscenter.ru', N'+7-916-333-4455', N'Кроссфит, функциональный тренинг', '2018-11-20'),
        (N'Елена', N'Козлова', N'kozlova.e@fitnesscenter.ru', N'+7-916-444-5566', N'Кардио, похудение', '2021-02-10'),
        (N'Игорь', N'Волков', N'volkov.i@fitnesscenter.ru', N'+7-916-555-6677', N'Бокс, единоборства', '2017-09-05');
END
GO

/* ============================================================================
   Users (application accounts)
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Users)
BEGIN
    INSERT INTO dbo.Users (Username, PasswordHash, Role, TrainerId)
    VALUES
        (N'admin', N'240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', N'admin', NULL),
        (N'manager_olga', N'866485796cfa8d7c0cf7111640205b83076433547577511d81f8030ae99ecea5', N'manager', NULL),
        (N'trainer_petrov', N'5b3d264e4cdc2c39ca6708b3e1e21f082722be12e63ee21484bdbe15735ab066', N'trainer', 1),
        (N'trainer_ivanova', N'5b3d264e4cdc2c39ca6708b3e1e21f082722be12e63ee21484bdbe15735ab066', N'trainer', 2),
        (N'reception_anna', N'5145dba3b6bda2d610d2c5c435a1c2481eefd3146b6a7e004ad73f794386e031', N'receptionist', NULL);
END
GO

/* ============================================================================
   Clients (12 clients)
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Clients)
BEGIN
    INSERT INTO dbo.Clients (FirstName, LastName, Email, Phone, DateOfBirth, RegistrationDate)
    VALUES
        (N'Иван', N'Смирнов', N'smirnov.ivan@gmail.com', N'+7-903-100-0001', '1990-05-12', '2024-01-10'),
        (N'Анна', N'Кузнецова', N'kuznetsova.anna@mail.ru', N'+7-903-100-0002', '1988-08-23', '2024-01-15'),
        (N'Сергей', N'Попов', N'popov.sergey@yandex.ru', N'+7-903-100-0003', '1995-02-14', '2024-02-01'),
        (N'Ольга', N'Лебедева', N'lebedeva.olga@gmail.com', N'+7-903-100-0004', '1992-11-30', '2024-02-20'),
        (N'Николай', N'Новиков', N'novikov.n@mail.ru', N'+7-903-100-0005', '1985-07-07', '2024-03-05'),
        (N'Татьяна', N'Морозова', N'morozova.t@gmail.com', N'+7-903-100-0006', '1998-04-18', '2024-03-18'),
        (N'Андрей', N'Васильев', N'vasiliev.a@yandex.ru', N'+7-903-100-0007', '1991-09-25', '2024-04-02'),
        (N'Екатерина', N'Фёдорова', N'fedorova.k@mail.ru', N'+7-903-100-0008', '1993-12-03', '2024-04-15'),
        (N'Павел', N'Михайлов', N'mikhailov.p@gmail.com', N'+7-903-100-0009', '1987-06-19', '2024-05-01'),
        (N'Юлия', N'Романова', N'romanova.y@yandex.ru', N'+7-903-100-0010', '1996-01-28', '2024-05-20'),
        (N'Виктор', N'Орлов', N'orlov.v@mail.ru', N'+7-903-100-0011', '1989-10-11', '2024-06-10'),
        (N'Дарья', N'Соловьёва', N'solovyova.d@gmail.com', N'+7-903-100-0012', '1994-03-22', '2024-06-25');
END
GO

/* ============================================================================
   Subscriptions
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Subscriptions)
BEGIN
    INSERT INTO dbo.Subscriptions (ClientId, MembershipTypeId, StartDate, EndDate, Status, SoldByUserId)
    VALUES
        (1, 1, '2025-01-01', '2025-01-31', N'expired', 5),
        (1, 3, '2025-02-01', '2025-05-01', N'active', 5),
        (2, 1, '2025-03-01', '2025-03-31', N'expired', 5),
        (2, 1, '2025-04-01', '2025-04-30', N'active', 5),
        (3, 2, '2025-05-01', '2025-05-31', N'active', 5),
        (4, 4, '2025-01-15', '2026-01-14', N'active', 2),
        (5, 1, '2025-06-01', '2025-06-30', N'active', 5),
        (6, 2, '2025-06-10', '2025-07-09', N'active', 5),
        (7, 3, '2025-04-01', '2025-06-29', N'active', 5),
        (8, 1, '2025-05-15', '2025-06-14', N'cancelled', 5),
        (9, 6, '2025-06-01', '2025-06-30', N'active', 5),
        (10, 1, '2025-06-20', '2025-07-19', N'active', 5),
        (11, 5, '2025-06-28', '2025-06-29', N'expired', 5),
        (12, 2, '2025-06-15', '2025-07-14', N'active', 5);
END
GO

/* ============================================================================
   Payments
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Payments)
BEGIN
    INSERT INTO dbo.Payments (SubscriptionId, Amount, PaymentDate, PaymentMethod, Status, ProcessedByUserId)
    VALUES
        (1,  3500.00, '2025-01-01 10:30:00', N'card',          N'completed', 5),
        (2,  9000.00, '2025-02-01 11:00:00', N'bank_transfer', N'completed', 5),
        (3,  3500.00, '2025-03-01 09:15:00', N'cash',          N'completed', 5),
        (4,  3500.00, '2025-04-01 14:20:00', N'card',          N'completed', 5),
        (5,  2500.00, '2025-05-01 16:45:00', N'online',        N'completed', 5),
        (6, 30000.00, '2025-01-15 12:00:00', N'bank_transfer', N'completed', 2),
        (7,  3500.00, '2025-06-01 10:00:00', N'card',          N'completed', 5),
        (8,  2500.00, '2025-06-10 11:30:00', N'cash',          N'completed', 5),
        (9,  9000.00, '2025-04-01 13:00:00', N'card',          N'completed', 5),
        (10, 3500.00, '2025-05-15 15:00:00', N'card',          N'refunded',  5),
        (11, 6000.00, '2025-06-01 09:00:00', N'bank_transfer', N'completed', 5),
        (12, 3500.00, '2025-06-20 17:30:00', N'online',        N'completed', 5),
        (13,  500.00, '2025-06-28 18:00:00', N'cash',          N'completed', 5),
        (14, 2500.00, '2025-06-15 10:45:00', N'card',          N'completed', 5);
END
GO

/* ============================================================================
   Workouts
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.Workouts)
BEGIN
    INSERT INTO dbo.Workouts (WorkoutTypeId, TrainerId, HallId, ScheduledStart, ScheduledEnd, Status, Notes)
    VALUES
        -- Past completed workouts
        (1, 2, 2, '2025-06-20 09:00:00', '2025-06-20 10:00:00', N'completed', N'Утренняя йога'),
        (2, 3, 1, '2025-06-20 18:00:00', '2025-06-20 18:45:00', N'completed', NULL),
        (4, 1, 1, '2025-06-21 10:00:00', '2025-06-21 11:00:00', N'completed', N'Силовая для продвинутых'),
        (3, 2, 2, '2025-06-22 11:00:00', '2025-06-22 11:55:00', N'completed', NULL),
        (5, 4, 1, '2025-06-23 19:00:00', '2025-06-23 19:45:00', N'completed', N'Вечернее кардио'),
        (7, 5, 3, '2025-06-24 17:00:00', '2025-06-24 18:00:00', N'completed', N'Бокс для начинающих'),
        -- Upcoming scheduled workouts
        (1, 2, 2, '2025-06-30 09:00:00', '2025-06-30 10:00:00', N'scheduled', N'Йога понедельник'),
        (2, 3, 1, '2025-06-30 18:00:00', '2025-06-30 18:45:00', N'scheduled', NULL),
        (6, 2, 2, '2025-07-01 10:00:00', '2025-07-01 10:40:00', N'scheduled', N'Стретчинг'),
        (4, 1, 1, '2025-07-01 19:00:00', '2025-07-01 20:00:00', N'scheduled', NULL),
        (5, 4, 1, '2025-07-02 08:00:00', '2025-07-02 08:45:00', N'scheduled', N'Утреннее кардио'),
        (7, 5, 3, '2025-07-02 18:30:00', '2025-07-02 19:30:00', N'scheduled', NULL),
        -- Cancelled
        (3, 2, 2, '2025-06-25 12:00:00', '2025-06-25 12:55:00', N'cancelled', N'Отмена по болезни тренера');
END
GO

/* ============================================================================
   Workout Participants
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM dbo.WorkoutParticipants)
BEGIN
    INSERT INTO dbo.WorkoutParticipants (WorkoutId, ClientId, Attended, RegisteredAt)
    VALUES
        -- Workout 1: Yoga (completed)
        (1, 1, 1, '2025-06-19 14:00:00'),
        (1, 2, 1, '2025-06-19 15:30:00'),
        (1, 4, 1, '2025-06-19 16:00:00'),
        (1, 6, 0, '2025-06-19 17:00:00'),
        -- Workout 2: CrossFit (completed)
        (2, 3, 1, '2025-06-19 10:00:00'),
        (2, 5, 1, '2025-06-19 11:00:00'),
        (2, 7, 1, '2025-06-19 12:00:00'),
        -- Workout 3: Strength (completed)
        (3, 5, 1, '2025-06-20 08:00:00'),
        (3, 9, 1, '2025-06-20 09:00:00'),
        -- Workout 4: Pilates (completed)
        (4, 2, 1, '2025-06-21 09:00:00'),
        (4, 8, 1, '2025-06-21 10:00:00'),
        (4, 10, 1, '2025-06-21 11:00:00'),
        -- Workout 5: Cardio (completed)
        (5, 1, 1, '2025-06-22 14:00:00'),
        (5, 6, 1, '2025-06-22 15:00:00'),
        (5, 12, 1, '2025-06-22 16:00:00'),
        -- Workout 6: Boxing (completed)
        (6, 3, 1, '2025-06-23 10:00:00'),
        (6, 11, 1, '2025-06-23 11:00:00'),
        -- Upcoming workouts (registered, not yet attended)
        (7, 1, 0, '2025-06-28 10:00:00'),
        (7, 2, 0, '2025-06-28 11:00:00'),
        (7, 4, 0, '2025-06-28 12:00:00'),
        (8, 3, 0, '2025-06-28 13:00:00'),
        (8, 5, 0, '2025-06-28 14:00:00'),
        (9, 6, 0, '2025-06-29 09:00:00'),
        (9, 8, 0, '2025-06-29 10:00:00'),
        (10, 7, 0, '2025-06-29 11:00:00'),
        (10, 9, 0, '2025-06-29 12:00:00'),
        (11, 10, 0, '2025-06-29 13:00:00'),
        (11, 12, 0, '2025-06-29 14:00:00'),
        (12, 11, 0, '2025-06-29 15:00:00');
END
GO

/* ============================================================================
   Verification summary
   ============================================================================ */

SELECT N'MembershipTypes'    AS Entity, COUNT(*) AS RecordCount FROM dbo.MembershipTypes
UNION ALL SELECT N'WorkoutTypes',       COUNT(*) FROM dbo.WorkoutTypes
UNION ALL SELECT N'Halls',              COUNT(*) FROM dbo.Halls
UNION ALL SELECT N'Trainers',           COUNT(*) FROM dbo.Trainers
UNION ALL SELECT N'Users',              COUNT(*) FROM dbo.Users
UNION ALL SELECT N'Clients',            COUNT(*) FROM dbo.Clients
UNION ALL SELECT N'Subscriptions',      COUNT(*) FROM dbo.Subscriptions
UNION ALL SELECT N'Payments',           COUNT(*) FROM dbo.Payments
UNION ALL SELECT N'Workouts',           COUNT(*) FROM dbo.Workouts
UNION ALL SELECT N'WorkoutParticipants', COUNT(*) FROM dbo.WorkoutParticipants
ORDER BY Entity;
GO

PRINT N'Seed data loaded successfully.';
GO
