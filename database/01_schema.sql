/*
    Fitness Center Database - Schema
    Database: FitnessCenter
    Subject: Фитнес-центр (Fitness Center)
    Normalization: 3NF
*/

USE master;
GO

IF NOT EXISTS (SELECT 1 FROM sys.databases WHERE name = N'FitnessCenter')
BEGIN
    CREATE DATABASE FitnessCenter;
END
GO

USE FitnessCenter;
GO

/* ============================================================================
   Lookup / Reference Tables
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'MembershipTypes' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.MembershipTypes
    (
        MembershipTypeId   INT            IDENTITY(1, 1) NOT NULL,
        TypeName           NVARCHAR(100)  NOT NULL,
        Description        NVARCHAR(500)  NULL,
        DurationDays       INT            NOT NULL,
        Price              DECIMAL(10, 2) NOT NULL,
        MaxVisitsPerMonth  INT            NULL,
        IsActive           BIT            NOT NULL CONSTRAINT DF_MembershipTypes_IsActive DEFAULT (1),
        CreatedAt          DATETIME2(0)   NOT NULL CONSTRAINT DF_MembershipTypes_CreatedAt DEFAULT (SYSUTCDATETIME()),

        CONSTRAINT PK_MembershipTypes PRIMARY KEY CLUSTERED (MembershipTypeId),
        CONSTRAINT UQ_MembershipTypes_TypeName UNIQUE (TypeName),
        CONSTRAINT CK_MembershipTypes_DurationDays CHECK (DurationDays > 0),
        CONSTRAINT CK_MembershipTypes_Price CHECK (Price >= 0),
        CONSTRAINT CK_MembershipTypes_MaxVisits CHECK (MaxVisitsPerMonth IS NULL OR MaxVisitsPerMonth > 0)
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'WorkoutTypes' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.WorkoutTypes
    (
        WorkoutTypeId          INT            IDENTITY(1, 1) NOT NULL,
        TypeName               NVARCHAR(100)  NOT NULL,
        Description            NVARCHAR(500)  NULL,
        DefaultDurationMinutes INT            NOT NULL,
        MaxParticipants        INT            NOT NULL,
        IsActive               BIT            NOT NULL CONSTRAINT DF_WorkoutTypes_IsActive DEFAULT (1),

        CONSTRAINT PK_WorkoutTypes PRIMARY KEY CLUSTERED (WorkoutTypeId),
        CONSTRAINT UQ_WorkoutTypes_TypeName UNIQUE (TypeName),
        CONSTRAINT CK_WorkoutTypes_Duration CHECK (DefaultDurationMinutes BETWEEN 15 AND 240),
        CONSTRAINT CK_WorkoutTypes_MaxParticipants CHECK (MaxParticipants > 0)
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Halls' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Halls
    (
        HallId       INT            IDENTITY(1, 1) NOT NULL,
        HallName     NVARCHAR(100)  NOT NULL,
        Capacity     INT            NOT NULL,
        FloorNumber  INT            NOT NULL,
        Description  NVARCHAR(500)  NULL,
        IsActive     BIT            NOT NULL CONSTRAINT DF_Halls_IsActive DEFAULT (1),

        CONSTRAINT PK_Halls PRIMARY KEY CLUSTERED (HallId),
        CONSTRAINT UQ_Halls_HallName UNIQUE (HallName),
        CONSTRAINT CK_Halls_Capacity CHECK (Capacity > 0),
        CONSTRAINT CK_Halls_FloorNumber CHECK (FloorNumber >= 0)
    );
END
GO

/* ============================================================================
   Core Entity Tables
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Clients' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Clients
    (
        ClientId         INT            IDENTITY(1, 1) NOT NULL,
        FirstName        NVARCHAR(100)  NOT NULL,
        LastName         NVARCHAR(100)  NOT NULL,
        Email            NVARCHAR(255)  NOT NULL,
        Phone            NVARCHAR(20)   NOT NULL,
        DateOfBirth      DATE           NOT NULL,
        RegistrationDate DATE           NOT NULL CONSTRAINT DF_Clients_RegistrationDate DEFAULT (CAST(SYSUTCDATETIME() AS DATE)),
        IsActive         BIT            NOT NULL CONSTRAINT DF_Clients_IsActive DEFAULT (1),
        Notes            NVARCHAR(1000) NULL,

        CONSTRAINT PK_Clients PRIMARY KEY CLUSTERED (ClientId),
        CONSTRAINT UQ_Clients_Email UNIQUE (Email),
        CONSTRAINT CK_Clients_FirstName CHECK (LEN(LTRIM(RTRIM(FirstName))) > 0),
        CONSTRAINT CK_Clients_LastName CHECK (LEN(LTRIM(RTRIM(LastName))) > 0),
        CONSTRAINT CK_Clients_DateOfBirth CHECK (DateOfBirth <= CAST(SYSUTCDATETIME() AS DATE))
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Trainers' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Trainers
    (
        TrainerId      INT            IDENTITY(1, 1) NOT NULL,
        FirstName      NVARCHAR(100)  NOT NULL,
        LastName       NVARCHAR(100)  NOT NULL,
        Email          NVARCHAR(255)  NOT NULL,
        Phone          NVARCHAR(20)   NOT NULL,
        Specialization NVARCHAR(200)  NOT NULL,
        HireDate       DATE           NOT NULL,
        IsActive       BIT            NOT NULL CONSTRAINT DF_Trainers_IsActive DEFAULT (1),

        CONSTRAINT PK_Trainers PRIMARY KEY CLUSTERED (TrainerId),
        CONSTRAINT UQ_Trainers_Email UNIQUE (Email),
        CONSTRAINT CK_Trainers_HireDate CHECK (HireDate <= CAST(SYSUTCDATETIME() AS DATE))
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Users' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Users
    (
        UserId        INT            IDENTITY(1, 1) NOT NULL,
        Username      NVARCHAR(50)   NOT NULL,
        PasswordHash  NVARCHAR(256)  NOT NULL,
        Role          NVARCHAR(50)   NOT NULL,
        TrainerId     INT            NULL,
        IsActive      BIT            NOT NULL CONSTRAINT DF_Users_IsActive DEFAULT (1),
        CreatedAt     DATETIME2(0)   NOT NULL CONSTRAINT DF_Users_CreatedAt DEFAULT (SYSUTCDATETIME()),
        LastLoginAt   DATETIME2(0)   NULL,

        CONSTRAINT PK_Users PRIMARY KEY CLUSTERED (UserId),
        CONSTRAINT UQ_Users_Username UNIQUE (Username),
        CONSTRAINT FK_Users_Trainers FOREIGN KEY (TrainerId) REFERENCES dbo.Trainers (TrainerId),
        CONSTRAINT CK_Users_Role CHECK (Role IN (N'admin', N'manager', N'trainer', N'receptionist'))
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Subscriptions' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Subscriptions
    (
        SubscriptionId   INT            IDENTITY(1, 1) NOT NULL,
        ClientId         INT            NOT NULL,
        MembershipTypeId INT            NOT NULL,
        StartDate        DATE           NOT NULL,
        EndDate          DATE           NOT NULL,
        Status           NVARCHAR(20)   NOT NULL CONSTRAINT DF_Subscriptions_Status DEFAULT (N'active'),
        SoldByUserId     INT            NULL,
        CreatedAt        DATETIME2(0)   NOT NULL CONSTRAINT DF_Subscriptions_CreatedAt DEFAULT (SYSUTCDATETIME()),

        CONSTRAINT PK_Subscriptions PRIMARY KEY CLUSTERED (SubscriptionId),
        CONSTRAINT FK_Subscriptions_Clients FOREIGN KEY (ClientId) REFERENCES dbo.Clients (ClientId),
        CONSTRAINT FK_Subscriptions_MembershipTypes FOREIGN KEY (MembershipTypeId) REFERENCES dbo.MembershipTypes (MembershipTypeId),
        CONSTRAINT FK_Subscriptions_Users FOREIGN KEY (SoldByUserId) REFERENCES dbo.Users (UserId),
        CONSTRAINT CK_Subscriptions_EndDate CHECK (EndDate >= StartDate),
        CONSTRAINT CK_Subscriptions_Status CHECK (Status IN (N'active', N'expired', N'cancelled', N'suspended'))
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Workouts' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Workouts
    (
        WorkoutId       INT            IDENTITY(1, 1) NOT NULL,
        WorkoutTypeId   INT            NOT NULL,
        TrainerId       INT            NOT NULL,
        HallId          INT            NOT NULL,
        ScheduledStart  DATETIME2(0)   NOT NULL,
        ScheduledEnd    DATETIME2(0)   NOT NULL,
        Status          NVARCHAR(20)   NOT NULL CONSTRAINT DF_Workouts_Status DEFAULT (N'scheduled'),
        Notes           NVARCHAR(500)  NULL,
        CreatedAt       DATETIME2(0)   NOT NULL CONSTRAINT DF_Workouts_CreatedAt DEFAULT (SYSUTCDATETIME()),

        CONSTRAINT PK_Workouts PRIMARY KEY CLUSTERED (WorkoutId),
        CONSTRAINT FK_Workouts_WorkoutTypes FOREIGN KEY (WorkoutTypeId) REFERENCES dbo.WorkoutTypes (WorkoutTypeId),
        CONSTRAINT FK_Workouts_Trainers FOREIGN KEY (TrainerId) REFERENCES dbo.Trainers (TrainerId),
        CONSTRAINT FK_Workouts_Halls FOREIGN KEY (HallId) REFERENCES dbo.Halls (HallId),
        CONSTRAINT CK_Workouts_ScheduledEnd CHECK (ScheduledEnd > ScheduledStart),
        CONSTRAINT CK_Workouts_Status CHECK (Status IN (N'scheduled', N'in_progress', N'completed', N'cancelled'))
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'WorkoutParticipants' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.WorkoutParticipants
    (
        ParticipantId INT           IDENTITY(1, 1) NOT NULL,
        WorkoutId     INT           NOT NULL,
        ClientId      INT           NOT NULL,
        Attended      BIT           NOT NULL CONSTRAINT DF_WorkoutParticipants_Attended DEFAULT (0),
        RegisteredAt  DATETIME2(0)  NOT NULL CONSTRAINT DF_WorkoutParticipants_RegisteredAt DEFAULT (SYSUTCDATETIME()),

        CONSTRAINT PK_WorkoutParticipants PRIMARY KEY CLUSTERED (ParticipantId),
        CONSTRAINT FK_WorkoutParticipants_Workouts FOREIGN KEY (WorkoutId) REFERENCES dbo.Workouts (WorkoutId),
        CONSTRAINT FK_WorkoutParticipants_Clients FOREIGN KEY (ClientId) REFERENCES dbo.Clients (ClientId),
        CONSTRAINT UQ_WorkoutParticipants_Workout_Client UNIQUE (WorkoutId, ClientId)
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'Payments' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.Payments
    (
        PaymentId     INT            IDENTITY(1, 1) NOT NULL,
        SubscriptionId INT           NOT NULL,
        Amount        DECIMAL(10, 2) NOT NULL,
        PaymentDate   DATETIME2(0)   NOT NULL CONSTRAINT DF_Payments_PaymentDate DEFAULT (SYSUTCDATETIME()),
        PaymentMethod NVARCHAR(30)   NOT NULL,
        Status        NVARCHAR(20)   NOT NULL CONSTRAINT DF_Payments_Status DEFAULT (N'completed'),
        ProcessedByUserId INT        NULL,
        Notes         NVARCHAR(500)  NULL,

        CONSTRAINT PK_Payments PRIMARY KEY CLUSTERED (PaymentId),
        CONSTRAINT FK_Payments_Subscriptions FOREIGN KEY (SubscriptionId) REFERENCES dbo.Subscriptions (SubscriptionId),
        CONSTRAINT FK_Payments_Users FOREIGN KEY (ProcessedByUserId) REFERENCES dbo.Users (UserId),
        CONSTRAINT CK_Payments_Amount CHECK (Amount > 0),
        CONSTRAINT CK_Payments_PaymentMethod CHECK (PaymentMethod IN (N'cash', N'card', N'bank_transfer', N'online')),
        CONSTRAINT CK_Payments_Status CHECK (Status IN (N'pending', N'completed', N'refunded', N'failed'))
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.tables WHERE name = N'AuditLog' AND schema_id = SCHEMA_ID(N'dbo'))
BEGIN
    CREATE TABLE dbo.AuditLog
    (
        AuditId     BIGINT         IDENTITY(1, 1) NOT NULL,
        TableName   NVARCHAR(128)  NOT NULL,
        RecordId    INT            NOT NULL,
        Action      NVARCHAR(10)   NOT NULL,
        OldValues   NVARCHAR(MAX)  NULL,
        NewValues   NVARCHAR(MAX)  NULL,
        ChangedBy   NVARCHAR(128)  NOT NULL CONSTRAINT DF_AuditLog_ChangedBy DEFAULT (SUSER_SNAME()),
        ChangedAt   DATETIME2(0)   NOT NULL CONSTRAINT DF_AuditLog_ChangedAt DEFAULT (SYSUTCDATETIME()),

        CONSTRAINT PK_AuditLog PRIMARY KEY CLUSTERED (AuditId),
        CONSTRAINT CK_AuditLog_Action CHECK (Action IN (N'INSERT', N'UPDATE', N'DELETE'))
    );
END
GO

/* ============================================================================
   Indexes
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Clients_LastName_FirstName' AND object_id = OBJECT_ID(N'dbo.Clients'))
    CREATE NONCLUSTERED INDEX IX_Clients_LastName_FirstName ON dbo.Clients (LastName, FirstName);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Clients_IsActive' AND object_id = OBJECT_ID(N'dbo.Clients'))
    CREATE NONCLUSTERED INDEX IX_Clients_IsActive ON dbo.Clients (IsActive) INCLUDE (FirstName, LastName, Email);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Subscriptions_ClientId' AND object_id = OBJECT_ID(N'dbo.Subscriptions'))
    CREATE NONCLUSTERED INDEX IX_Subscriptions_ClientId ON dbo.Subscriptions (ClientId) INCLUDE (Status, StartDate, EndDate);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Subscriptions_Status_EndDate' AND object_id = OBJECT_ID(N'dbo.Subscriptions'))
    CREATE NONCLUSTERED INDEX IX_Subscriptions_Status_EndDate ON dbo.Subscriptions (Status, EndDate);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Workouts_ScheduledStart' AND object_id = OBJECT_ID(N'dbo.Workouts'))
    CREATE NONCLUSTERED INDEX IX_Workouts_ScheduledStart ON dbo.Workouts (ScheduledStart) INCLUDE (TrainerId, HallId, Status);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Workouts_TrainerId' AND object_id = OBJECT_ID(N'dbo.Workouts'))
    CREATE NONCLUSTERED INDEX IX_Workouts_TrainerId ON dbo.Workouts (TrainerId, ScheduledStart);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_WorkoutParticipants_ClientId' AND object_id = OBJECT_ID(N'dbo.WorkoutParticipants'))
    CREATE NONCLUSTERED INDEX IX_WorkoutParticipants_ClientId ON dbo.WorkoutParticipants (ClientId) INCLUDE (WorkoutId, Attended);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Payments_SubscriptionId' AND object_id = OBJECT_ID(N'dbo.Payments'))
    CREATE NONCLUSTERED INDEX IX_Payments_SubscriptionId ON dbo.Payments (SubscriptionId);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Payments_PaymentDate' AND object_id = OBJECT_ID(N'dbo.Payments'))
    CREATE NONCLUSTERED INDEX IX_Payments_PaymentDate ON dbo.Payments (PaymentDate) INCLUDE (Amount, Status);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_AuditLog_TableName_RecordId' AND object_id = OBJECT_ID(N'dbo.AuditLog'))
    CREATE NONCLUSTERED INDEX IX_AuditLog_TableName_RecordId ON dbo.AuditLog (TableName, RecordId, ChangedAt DESC);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Users_Role' AND object_id = OBJECT_ID(N'dbo.Users'))
    CREATE NONCLUSTERED INDEX IX_Users_Role ON dbo.Users (Role) WHERE IsActive = 1;
GO

PRINT N'Schema created successfully for database FitnessCenter.';
GO
