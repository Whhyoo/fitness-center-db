/*
    Fitness Center - Backup job for SQL Server Agent
    Run after starting "SQL Server Agent (MSSQLSERVER)" service.
*/

USE msdb;
GO

IF EXISTS (SELECT 1 FROM msdb.dbo.sysjobs WHERE name = N'backup_fitness')
BEGIN
    EXEC msdb.dbo.sp_delete_job @job_name = N'backup_fitness', @delete_unused_schedule = 1;
END
GO

EXEC msdb.dbo.sp_add_job
    @job_name = N'backup_fitness',
    @enabled = 1,
    @description = N'Weekly full backup of FitnessCenter database';
GO

EXEC msdb.dbo.sp_add_jobstep
    @job_name = N'backup_fitness',
    @step_name = N'step_1',
    @subsystem = N'TSQL',
    @command = N'BACKUP DATABASE FitnessCenter TO DISK = N''C:\Backup\FitnessCenter.bak'' WITH INIT, NOFORMAT, SKIP, NOUNLOAD, STATS = 10;',
    @database_name = N'master',
    @on_success_action = 1,
    @on_fail_action = 2;
GO

EXEC msdb.dbo.sp_add_schedule
    @schedule_name = N'backup_fitness_weekly',
    @enabled = 1,
    @freq_type = 8,
    @freq_interval = 1,
    @freq_subday_type = 1,
    @freq_recurrence_factor = 1,
    @active_start_time = 0;
GO

EXEC msdb.dbo.sp_attach_schedule
    @job_name = N'backup_fitness',
    @schedule_name = N'backup_fitness_weekly';
GO

EXEC msdb.dbo.sp_add_jobserver
    @job_name = N'backup_fitness';
GO

PRINT N'Job backup_fitness created successfully.';
GO
