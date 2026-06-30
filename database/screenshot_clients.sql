USE FitnessCenter;
GO

/* Рисунок 3 - Создание таблицы «Клиент» с помощью запроса */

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
GO
