-- Run one table at a time in the configured MSSQL database.
-- The operator approved proceeding with independently verified backup set
-- 22645 despite deferring RESTORE VERIFYONLY and an isolated restore.
-- Default is a read-only preflight. Change all three controls only for apply.
DECLARE @TableName sysname = N'Zarizeni_kalorimetry';
DECLARE @Apply bit = 0;
DECLARE @RestoreProofDeferred bit = 0;
DECLARE @Confirm nvarchar(64) = N'';

SET NOCOUNT ON;
SET XACT_ABORT ON;
SET LOCK_TIMEOUT 5000;

IF @TableName NOT IN (N'Zarizeni_kalorimetry', N'Zarizeni_elektromery',
                      N'Zarizeni_plynomery', N'Zarizeni_vodomery')
    THROW 51000, 'Table is outside the approved four-device scope.', 1;

DECLARE @ObjectName nvarchar(300) = N'dbo.' + QUOTENAME(@TableName);
DECLARE @ObjectId int = OBJECT_ID(@ObjectName, N'U');
DECLARE @OldPk sysname;
DECLARE @OldPkIndexId int;
DECLARE @NewPk sysname = N'PK_' + @TableName + N'_fid';
DECLARE @Sql nvarchar(max);

IF DB_NAME() <> (
    SELECT bs.database_name FROM msdb.dbo.backupset AS bs
    WHERE bs.backup_set_id = 22645 AND bs.type = 'D'
      AND bs.is_copy_only = 1 AND bs.has_backup_checksums = 1
      AND bs.is_damaged = 0
)
    THROW 51012, 'Run in the exact database protected by backup set 22645.', 1;
IF @ObjectId IS NULL
    THROW 51001, 'Expected source device table is missing.', 1;

SELECT @OldPk = kc.name, @OldPkIndexId = kc.unique_index_id
FROM sys.key_constraints AS kc
JOIN sys.index_columns AS ic ON ic.object_id = kc.parent_object_id
                             AND ic.index_id = kc.unique_index_id
                             AND ic.key_ordinal = 1
JOIN sys.columns AS c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
WHERE kc.parent_object_id = @ObjectId AND kc.type = 'PK'
  AND c.name = N'identifikace'
  AND NOT EXISTS (
      SELECT 1 FROM sys.index_columns AS other
      WHERE other.object_id = ic.object_id AND other.index_id = ic.index_id
        AND other.key_ordinal > 1
  );
IF @OldPk IS NULL
    THROW 51002, 'Current PK is not the expected single identifikace key.', 1;

IF NOT EXISTS (
    SELECT 1 FROM sys.columns AS c JOIN sys.types AS t ON t.user_type_id = c.user_type_id
    WHERE c.object_id = @ObjectId AND c.name = N'fid'
      AND t.name = N'bigint' AND c.is_nullable = 0 AND c.is_identity = 1
)
    THROW 51003, 'fid is not BIGINT NOT NULL IDENTITY.', 1;

IF NOT EXISTS (
    SELECT 1 FROM sys.key_constraints AS kc
    JOIN sys.index_columns AS ic ON ic.object_id = kc.parent_object_id
                                 AND ic.index_id = kc.unique_index_id
                                 AND ic.key_ordinal = 1
    JOIN sys.columns AS c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
    WHERE kc.parent_object_id = @ObjectId AND kc.type = 'UQ'
      AND c.name = N'identifikace'
      AND NOT EXISTS (
          SELECT 1 FROM sys.index_columns AS other
          WHERE other.object_id = ic.object_id AND other.index_id = ic.index_id
            AND other.key_ordinal > 1
      )
)
    THROW 51004, 'Independent UNIQUE constraint on identifikace is missing.', 1;

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes AS i
    JOIN sys.index_columns AS ic ON ic.object_id = i.object_id
                                 AND ic.index_id = i.index_id AND ic.key_ordinal = 1
    JOIN sys.columns AS c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
    WHERE i.object_id = @ObjectId AND i.is_unique = 1 AND i.has_filter = 0
      AND i.is_disabled = 0 AND c.name = N'fid'
      AND NOT EXISTS (
          SELECT 1 FROM sys.index_columns AS other
          WHERE other.object_id = i.object_id AND other.index_id = i.index_id
            AND other.key_ordinal > 1
      )
)
    THROW 51005, 'Unfiltered unique index on fid is missing.', 1;

IF EXISTS (SELECT 1 FROM sys.foreign_keys
           WHERE referenced_object_id = @ObjectId AND key_index_id = @OldPkIndexId)
    THROW 51006, 'A foreign key references the old PK index.', 1;

IF EXISTS (
    SELECT 1 FROM sys.sql_expression_dependencies AS d
    JOIN sys.sql_modules AS m ON m.object_id = d.referencing_id
    WHERE d.referenced_id = @ObjectId AND m.is_schema_bound = 1
)
    THROW 51007, 'A schema-bound object depends on this table.', 1;

SET @Sql = N'IF EXISTS (SELECT 1 FROM ' + @ObjectName
         + N' GROUP BY [fid] HAVING COUNT_BIG(*) > 1) '
         + N'THROW 51008, ''Duplicate fid values found.'', 1;';
EXEC sys.sp_executesql @Sql;

SELECT DB_NAME() AS database_name, @TableName AS table_name,
       @OldPk AS old_pk, @NewPk AS proposed_pk,
       @Apply AS apply_requested, @RestoreProofDeferred AS restore_proof_deferred;

IF @Apply = 0 RETURN;
IF @RestoreProofDeferred <> 1 OR @Confirm <> N'SWITCH_MSSQL_DEVICE_PK_TO_FID'
    THROW 51009, 'Operator-approved restore deferral and exact apply confirmation required.', 1;
IF EXISTS (SELECT 1 FROM sys.objects WHERE name = @NewPk AND schema_id = SCHEMA_ID(N'dbo'))
    THROW 51010, 'Proposed PK name already exists.', 1;

BEGIN TRY
    BEGIN TRANSACTION;
    SET @Sql = N'ALTER TABLE ' + @ObjectName + N' DROP CONSTRAINT ' + QUOTENAME(@OldPk) + N';'
             + N'ALTER TABLE ' + @ObjectName + N' ADD CONSTRAINT ' + QUOTENAME(@NewPk)
             + N' PRIMARY KEY CLUSTERED ([fid]);';
    EXEC sys.sp_executesql @Sql;

    IF NOT EXISTS (
        SELECT 1 FROM sys.key_constraints AS kc
        JOIN sys.index_columns AS ic ON ic.object_id = kc.parent_object_id
                                     AND ic.index_id = kc.unique_index_id
                                     AND ic.key_ordinal = 1
        JOIN sys.columns AS c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        WHERE kc.parent_object_id = @ObjectId AND kc.type = 'PK'
          AND kc.name = @NewPk AND c.name = N'fid'
    )
        THROW 51011, 'New fid PK was not found after DDL.', 1;

    COMMIT TRANSACTION;
    SELECT @TableName AS table_name, @NewPk AS primary_key, N'verified' AS status;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
