/*
    Fitness Center Database - Security
    Database: FitnessCenter

    Creates database roles and sample SQL logins with appropriate permissions.
    Run on SQL Server instance with sysadmin privileges.
*/

USE master;
GO

/* ============================================================================
   Sample SQL Logins (instance level)
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'fc_admin')
    CREATE LOGIN fc_admin WITH PASSWORD = N'Fc@Admin2026!', CHECK_POLICY = ON;
GO

IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'fc_manager')
    CREATE LOGIN fc_manager WITH PASSWORD = N'Fc@Manager2026!', CHECK_POLICY = ON;
GO

IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'fc_trainer')
    CREATE LOGIN fc_trainer WITH PASSWORD = N'Fc@Trainer2026!', CHECK_POLICY = ON;
GO

IF NOT EXISTS (SELECT 1 FROM sys.server_principals WHERE name = N'fc_receptionist')
    CREATE LOGIN fc_receptionist WITH PASSWORD = N'Fc@Reception2026!', CHECK_POLICY = ON;
GO

USE FitnessCenter;
GO

/* ============================================================================
   Database Users mapped to logins
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'fc_admin')
    CREATE USER fc_admin FOR LOGIN fc_admin;
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'fc_manager')
    CREATE USER fc_manager FOR LOGIN fc_manager;
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'fc_trainer')
    CREATE USER fc_trainer FOR LOGIN fc_trainer;
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'fc_receptionist')
    CREATE USER fc_receptionist FOR LOGIN fc_receptionist;
GO

/* ============================================================================
   Database Roles
   ============================================================================ */

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'role_admin' AND type = N'R')
    CREATE ROLE role_admin;
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'role_manager' AND type = N'R')
    CREATE ROLE role_manager;
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'role_trainer' AND type = N'R')
    CREATE ROLE role_trainer;
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'role_receptionist' AND type = N'R')
    CREATE ROLE role_receptionist;
GO

/* ============================================================================
   Assign users to roles
   ============================================================================ */

IF NOT EXISTS (
    SELECT 1 FROM sys.database_role_members AS drm
    INNER JOIN sys.database_principals AS r ON r.principal_id = drm.role_principal_id
    INNER JOIN sys.database_principals AS m ON m.principal_id = drm.member_principal_id
    WHERE r.name = N'role_admin' AND m.name = N'fc_admin'
)
    ALTER ROLE role_admin ADD MEMBER fc_admin;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.database_role_members AS drm
    INNER JOIN sys.database_principals AS r ON r.principal_id = drm.role_principal_id
    INNER JOIN sys.database_principals AS m ON m.principal_id = drm.member_principal_id
    WHERE r.name = N'role_manager' AND m.name = N'fc_manager'
)
    ALTER ROLE role_manager ADD MEMBER fc_manager;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.database_role_members AS drm
    INNER JOIN sys.database_principals AS r ON r.principal_id = drm.role_principal_id
    INNER JOIN sys.database_principals AS m ON m.principal_id = drm.member_principal_id
    WHERE r.name = N'role_trainer' AND m.name = N'fc_trainer'
)
    ALTER ROLE role_trainer ADD MEMBER fc_trainer;
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.database_role_members AS drm
    INNER JOIN sys.database_principals AS r ON r.principal_id = drm.role_principal_id
    INNER JOIN sys.database_principals AS m ON m.principal_id = drm.member_principal_id
    WHERE r.name = N'role_receptionist' AND m.name = N'fc_receptionist'
)
    ALTER ROLE role_receptionist ADD MEMBER fc_receptionist;
GO

/* ============================================================================
   role_admin - Full access
   ============================================================================ */

GRANT SELECT, INSERT, UPDATE, DELETE ON SCHEMA::dbo TO role_admin;
GRANT EXECUTE ON SCHEMA::dbo TO role_admin;
GO

/* ============================================================================
   role_manager - Business operations, reports, no user/security management
   ============================================================================ */

GRANT SELECT, INSERT, UPDATE ON dbo.Clients TO role_manager;
GRANT SELECT, INSERT, UPDATE ON dbo.Subscriptions TO role_manager;
GRANT SELECT, INSERT, UPDATE ON dbo.Payments TO role_manager;
GRANT SELECT, INSERT, UPDATE ON dbo.Workouts TO role_manager;
GRANT SELECT, INSERT, UPDATE, DELETE ON dbo.WorkoutParticipants TO role_manager;
GRANT SELECT ON dbo.MembershipTypes TO role_manager;
GRANT SELECT ON dbo.WorkoutTypes TO role_manager;
GRANT SELECT ON dbo.Trainers TO role_manager;
GRANT SELECT ON dbo.Halls TO role_manager;
GRANT SELECT ON dbo.AuditLog TO role_manager;

GRANT EXECUTE ON dbo.sp_RegisterClient TO role_manager;
GRANT EXECUTE ON dbo.sp_SellSubscription TO role_manager;
GRANT EXECUTE ON dbo.sp_ScheduleWorkout TO role_manager;
GRANT EXECUTE ON dbo.sp_GetClientWorkouts TO role_manager;
GRANT EXECUTE ON dbo.sp_GetRevenueReport TO role_manager;
GO

/* ============================================================================
   role_trainer - View schedules, manage own workouts and attendance
   ============================================================================ */

GRANT SELECT ON dbo.Clients TO role_trainer;
GRANT SELECT ON dbo.Trainers TO role_trainer;
GRANT SELECT ON dbo.Halls TO role_trainer;
GRANT SELECT ON dbo.WorkoutTypes TO role_trainer;
GRANT SELECT ON dbo.Workouts TO role_trainer;
GRANT SELECT, INSERT, UPDATE ON dbo.WorkoutParticipants TO role_trainer;

GRANT EXECUTE ON dbo.sp_GetClientWorkouts TO role_trainer;
GO

/* ============================================================================
   role_receptionist - Front desk: register clients, sell subscriptions, payments
   ============================================================================ */

GRANT SELECT, INSERT, UPDATE ON dbo.Clients TO role_receptionist;
GRANT SELECT ON dbo.MembershipTypes TO role_receptionist;
GRANT SELECT, INSERT ON dbo.Subscriptions TO role_receptionist;
GRANT SELECT, INSERT ON dbo.Payments TO role_receptionist;
GRANT SELECT ON dbo.Workouts TO role_receptionist;
GRANT SELECT, INSERT ON dbo.WorkoutParticipants TO role_receptionist;
GRANT SELECT ON dbo.Trainers TO role_receptionist;
GRANT SELECT ON dbo.Halls TO role_receptionist;
GRANT SELECT ON dbo.WorkoutTypes TO role_receptionist;

GRANT EXECUTE ON dbo.sp_RegisterClient TO role_receptionist;
GRANT EXECUTE ON dbo.sp_SellSubscription TO role_receptionist;
GRANT EXECUTE ON dbo.sp_GetClientWorkouts TO role_receptionist;
GO

PRINT N'Security roles, logins, and permissions configured successfully.';
PRINT N'Sample logins: fc_admin, fc_manager, fc_trainer, fc_receptionist';
GO
