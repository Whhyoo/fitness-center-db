/*
    Fitness Center Database - Triggers and Stored Procedures
    Database: FitnessCenter
*/

USE FitnessCenter;
GO

/* ============================================================================
   Trigger: trg_Subscription_Audit
   Logs INSERT/UPDATE/DELETE on Subscriptions to AuditLog
   ============================================================================ */

IF OBJECT_ID(N'dbo.trg_Subscription_Audit', N'TR') IS NOT NULL
    DROP TRIGGER dbo.trg_Subscription_Audit;
GO

CREATE TRIGGER dbo.trg_Subscription_Audit
ON dbo.Subscriptions
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM inserted) AND NOT EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.AuditLog (TableName, RecordId, Action, OldValues, NewValues, ChangedBy)
        SELECT
            N'Subscriptions',
            i.SubscriptionId,
            N'INSERT',
            NULL,
            CONCAT(
                N'ClientId=', i.ClientId,
                N'; MembershipTypeId=', i.MembershipTypeId,
                N'; StartDate=', CONVERT(NVARCHAR(10), i.StartDate, 120),
                N'; EndDate=', CONVERT(NVARCHAR(10), i.EndDate, 120),
                N'; Status=', i.Status
            ),
            SUSER_SNAME()
        FROM inserted AS i;
    END

    IF EXISTS (SELECT 1 FROM inserted) AND EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.AuditLog (TableName, RecordId, Action, OldValues, NewValues, ChangedBy)
        SELECT
            N'Subscriptions',
            i.SubscriptionId,
            N'UPDATE',
            CONCAT(
                N'ClientId=', d.ClientId,
                N'; MembershipTypeId=', d.MembershipTypeId,
                N'; StartDate=', CONVERT(NVARCHAR(10), d.StartDate, 120),
                N'; EndDate=', CONVERT(NVARCHAR(10), d.EndDate, 120),
                N'; Status=', d.Status
            ),
            CONCAT(
                N'ClientId=', i.ClientId,
                N'; MembershipTypeId=', i.MembershipTypeId,
                N'; StartDate=', CONVERT(NVARCHAR(10), i.StartDate, 120),
                N'; EndDate=', CONVERT(NVARCHAR(10), i.EndDate, 120),
                N'; Status=', i.Status
            ),
            SUSER_SNAME()
        FROM inserted AS i
        INNER JOIN deleted AS d ON d.SubscriptionId = i.SubscriptionId;
    END

    IF NOT EXISTS (SELECT 1 FROM inserted) AND EXISTS (SELECT 1 FROM deleted)
    BEGIN
        INSERT INTO dbo.AuditLog (TableName, RecordId, Action, OldValues, NewValues, ChangedBy)
        SELECT
            N'Subscriptions',
            d.SubscriptionId,
            N'DELETE',
            CONCAT(
                N'ClientId=', d.ClientId,
                N'; MembershipTypeId=', d.MembershipTypeId,
                N'; StartDate=', CONVERT(NVARCHAR(10), d.StartDate, 120),
                N'; EndDate=', CONVERT(NVARCHAR(10), d.EndDate, 120),
                N'; Status=', d.Status
            ),
            NULL,
            SUSER_SNAME()
        FROM deleted AS d;
    END
END;
GO

/* ============================================================================
   Trigger: trg_Payment_Validate
   Validates payment amount > 0 before insert/update
   ============================================================================ */

IF OBJECT_ID(N'dbo.trg_Payment_Validate', N'TR') IS NOT NULL
    DROP TRIGGER dbo.trg_Payment_Validate;
GO

CREATE TRIGGER dbo.trg_Payment_Validate
ON dbo.Payments
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1 FROM inserted WHERE Amount <= 0)
    BEGIN
        RAISERROR(N'Payment amount must be greater than zero.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END

    IF EXISTS (SELECT 1 FROM inserted WHERE PaymentMethod NOT IN (N'cash', N'card', N'bank_transfer', N'online'))
    BEGIN
        RAISERROR(N'Invalid payment method.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END

    IF EXISTS (SELECT 1 FROM inserted WHERE Status NOT IN (N'pending', N'completed', N'refunded', N'failed'))
    BEGIN
        RAISERROR(N'Invalid payment status.', 16, 1);
        ROLLBACK TRANSACTION;
        RETURN;
    END
END;
GO

/* ============================================================================
   Procedure: sp_RegisterClient
   ============================================================================ */

IF OBJECT_ID(N'dbo.sp_RegisterClient', N'P') IS NOT NULL
    DROP PROCEDURE dbo.sp_RegisterClient;
GO

CREATE PROCEDURE dbo.sp_RegisterClient
    @FirstName        NVARCHAR(100),
    @LastName         NVARCHAR(100),
    @Email            NVARCHAR(255),
    @Phone            NVARCHAR(20),
    @DateOfBirth      DATE,
    @Notes            NVARCHAR(1000) = NULL,
    @NewClientId      INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    IF @FirstName IS NULL OR LEN(LTRIM(RTRIM(@FirstName))) = 0
    BEGIN
        RAISERROR(N'First name is required.', 16, 1);
        RETURN;
    END

    IF @LastName IS NULL OR LEN(LTRIM(RTRIM(@LastName))) = 0
    BEGIN
        RAISERROR(N'Last name is required.', 16, 1);
        RETURN;
    END

    IF @DateOfBirth > CAST(SYSUTCDATETIME() AS DATE)
    BEGIN
        RAISERROR(N'Date of birth cannot be in the future.', 16, 1);
        RETURN;
    END

    IF EXISTS (SELECT 1 FROM dbo.Clients WHERE Email = @Email)
    BEGIN
        RAISERROR(N'A client with this email already exists.', 16, 1);
        RETURN;
    END

    INSERT INTO dbo.Clients (FirstName, LastName, Email, Phone, DateOfBirth, Notes)
    VALUES (@FirstName, @LastName, @Email, @Phone, @DateOfBirth, @Notes);

    SET @NewClientId = SCOPE_IDENTITY();
END;
GO

/* ============================================================================
   Procedure: sp_SellSubscription
   ============================================================================ */

IF OBJECT_ID(N'dbo.sp_SellSubscription', N'P') IS NOT NULL
    DROP PROCEDURE dbo.sp_SellSubscription;
GO

CREATE PROCEDURE dbo.sp_SellSubscription
    @ClientId           INT,
    @MembershipTypeId   INT,
    @StartDate          DATE,
    @SoldByUserId       INT = NULL,
    @PaymentMethod      NVARCHAR(30),
    @NewSubscriptionId  INT OUTPUT,
    @NewPaymentId       INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @DurationDays INT;
    DECLARE @Price        DECIMAL(10, 2);
    DECLARE @EndDate      DATE;

    IF NOT EXISTS (SELECT 1 FROM dbo.Clients WHERE ClientId = @ClientId AND IsActive = 1)
    BEGIN
        RAISERROR(N'Client not found or inactive.', 16, 1);
        RETURN;
    END

    SELECT @DurationDays = DurationDays, @Price = Price
    FROM dbo.MembershipTypes
    WHERE MembershipTypeId = @MembershipTypeId AND IsActive = 1;

    IF @DurationDays IS NULL
    BEGIN
        RAISERROR(N'Membership type not found or inactive.', 16, 1);
        RETURN;
    END

    SET @EndDate = DATEADD(DAY, @DurationDays, @StartDate);

    BEGIN TRANSACTION;

    INSERT INTO dbo.Subscriptions (ClientId, MembershipTypeId, StartDate, EndDate, Status, SoldByUserId)
    VALUES (@ClientId, @MembershipTypeId, @StartDate, @EndDate, N'active', @SoldByUserId);

    SET @NewSubscriptionId = SCOPE_IDENTITY();

    INSERT INTO dbo.Payments (SubscriptionId, Amount, PaymentMethod, Status, ProcessedByUserId)
    VALUES (@NewSubscriptionId, @Price, @PaymentMethod, N'completed', @SoldByUserId);

    SET @NewPaymentId = SCOPE_IDENTITY();

    COMMIT TRANSACTION;
END;
GO

/* ============================================================================
   Procedure: sp_ScheduleWorkout
   ============================================================================ */

IF OBJECT_ID(N'dbo.sp_ScheduleWorkout', N'P') IS NOT NULL
    DROP PROCEDURE dbo.sp_ScheduleWorkout;
GO

CREATE PROCEDURE dbo.sp_ScheduleWorkout
    @WorkoutTypeId   INT,
    @TrainerId       INT,
    @HallId          INT,
    @ScheduledStart  DATETIME2(0),
    @ScheduledEnd    DATETIME2(0),
    @Notes           NVARCHAR(500) = NULL,
    @NewWorkoutId    INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @HallCapacity INT;

    IF @ScheduledEnd <= @ScheduledStart
    BEGIN
        RAISERROR(N'Scheduled end must be after scheduled start.', 16, 1);
        RETURN;
    END

    IF NOT EXISTS (SELECT 1 FROM dbo.Trainers WHERE TrainerId = @TrainerId AND IsActive = 1)
    BEGIN
        RAISERROR(N'Trainer not found or inactive.', 16, 1);
        RETURN;
    END

    IF NOT EXISTS (SELECT 1 FROM dbo.WorkoutTypes WHERE WorkoutTypeId = @WorkoutTypeId AND IsActive = 1)
    BEGIN
        RAISERROR(N'Workout type not found or inactive.', 16, 1);
        RETURN;
    END

    SELECT @HallCapacity = Capacity
    FROM dbo.Halls
    WHERE HallId = @HallId AND IsActive = 1;

    IF @HallCapacity IS NULL
    BEGIN
        RAISERROR(N'Hall not found or inactive.', 16, 1);
        RETURN;
    END

    -- Trainer double-booking check
    IF EXISTS (
        SELECT 1
        FROM dbo.Workouts
        WHERE TrainerId = @TrainerId
          AND Status IN (N'scheduled', N'in_progress')
          AND @ScheduledStart < ScheduledEnd
          AND @ScheduledEnd > ScheduledStart
    )
    BEGIN
        RAISERROR(N'Trainer is already scheduled for another workout at this time.', 16, 1);
        RETURN;
    END

    -- Hall double-booking check
    IF EXISTS (
        SELECT 1
        FROM dbo.Workouts
        WHERE HallId = @HallId
          AND Status IN (N'scheduled', N'in_progress')
          AND @ScheduledStart < ScheduledEnd
          AND @ScheduledEnd > ScheduledStart
    )
    BEGIN
        RAISERROR(N'Hall is already booked for another workout at this time.', 16, 1);
        RETURN;
    END

    INSERT INTO dbo.Workouts (WorkoutTypeId, TrainerId, HallId, ScheduledStart, ScheduledEnd, Notes)
    VALUES (@WorkoutTypeId, @TrainerId, @HallId, @ScheduledStart, @ScheduledEnd, @Notes);

    SET @NewWorkoutId = SCOPE_IDENTITY();
END;
GO

/* ============================================================================
   Procedure: sp_GetClientWorkouts
   ============================================================================ */

IF OBJECT_ID(N'dbo.sp_GetClientWorkouts', N'P') IS NOT NULL
    DROP PROCEDURE dbo.sp_GetClientWorkouts;
GO

CREATE PROCEDURE dbo.sp_GetClientWorkouts
    @ClientId   INT,
    @FromDate   DATETIME2(0) = NULL,
    @ToDate     DATETIME2(0) = NULL
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM dbo.Clients WHERE ClientId = @ClientId)
    BEGIN
        RAISERROR(N'Client not found.', 16, 1);
        RETURN;
    END

    SELECT
        w.WorkoutId,
        wt.TypeName          AS WorkoutType,
        t.FirstName + N' ' + t.LastName AS TrainerName,
        h.HallName,
        w.ScheduledStart,
        w.ScheduledEnd,
        w.Status             AS WorkoutStatus,
        wp.Attended,
        wp.RegisteredAt
    FROM dbo.WorkoutParticipants AS wp
    INNER JOIN dbo.Workouts AS w ON w.WorkoutId = wp.WorkoutId
    INNER JOIN dbo.WorkoutTypes AS wt ON wt.WorkoutTypeId = w.WorkoutTypeId
    INNER JOIN dbo.Trainers AS t ON t.TrainerId = w.TrainerId
    INNER JOIN dbo.Halls AS h ON h.HallId = w.HallId
    WHERE wp.ClientId = @ClientId
      AND (@FromDate IS NULL OR w.ScheduledStart >= @FromDate)
      AND (@ToDate IS NULL OR w.ScheduledStart <= @ToDate)
    ORDER BY w.ScheduledStart DESC;
END;
GO

/* ============================================================================
   Procedure: sp_GetRevenueReport
   ============================================================================ */

IF OBJECT_ID(N'dbo.sp_GetRevenueReport', N'P') IS NOT NULL
    DROP PROCEDURE dbo.sp_GetRevenueReport;
GO

CREATE PROCEDURE dbo.sp_GetRevenueReport
    @StartDate DATE,
    @EndDate   DATE
AS
BEGIN
    SET NOCOUNT ON;

    IF @EndDate < @StartDate
    BEGIN
        RAISERROR(N'End date must be on or after start date.', 16, 1);
        RETURN;
    END

    -- Summary by payment method
    SELECT
        p.PaymentMethod,
        COUNT(*)           AS PaymentCount,
        SUM(p.Amount)      AS TotalRevenue
    FROM dbo.Payments AS p
    WHERE p.Status = N'completed'
      AND CAST(p.PaymentDate AS DATE) BETWEEN @StartDate AND @EndDate
    GROUP BY p.PaymentMethod
    ORDER BY TotalRevenue DESC;

    -- Summary by membership type
    SELECT
        mt.TypeName        AS MembershipType,
        COUNT(p.PaymentId) AS PaymentCount,
        SUM(p.Amount)      AS TotalRevenue
    FROM dbo.Payments AS p
    INNER JOIN dbo.Subscriptions AS s ON s.SubscriptionId = p.SubscriptionId
    INNER JOIN dbo.MembershipTypes AS mt ON mt.MembershipTypeId = s.MembershipTypeId
    WHERE p.Status = N'completed'
      AND CAST(p.PaymentDate AS DATE) BETWEEN @StartDate AND @EndDate
    GROUP BY mt.TypeName
    ORDER BY TotalRevenue DESC;

    -- Grand total
    SELECT
        @StartDate         AS ReportStartDate,
        @EndDate           AS ReportEndDate,
        COUNT(*)           AS TotalPayments,
        ISNULL(SUM(Amount), 0) AS GrandTotalRevenue
    FROM dbo.Payments
    WHERE Status = N'completed'
      AND CAST(PaymentDate AS DATE) BETWEEN @StartDate AND @EndDate;
END;
GO

PRINT N'Triggers and stored procedures created successfully.';
GO
