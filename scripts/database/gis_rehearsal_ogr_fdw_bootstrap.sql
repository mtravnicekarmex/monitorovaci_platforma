-- Run as administrator, only after restoring the current-state rehearsal copy.
-- No foreign server, credentials, user mappings or foreign tables are created here.
BEGIN;

DO $$
BEGIN
    IF current_database() <> 'gis_rehearsal_20261008' THEN
        RAISE EXCEPTION 'Wrong database: rehearsal only';
    END IF;
    IF to_regclass('dashboard."Map_Layers"') IS NULL
       OR to_regnamespace('mssql') IS NULL THEN
        RAISE EXCEPTION 'Restore the rehearsal copy first';
    END IF;
END $$;

CREATE EXTENSION IF NOT EXISTS ogr_fdw WITH SCHEMA mssql VERSION '1.1';

DO $$
DECLARE
    rehearsal_owner name;
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_extension e
        JOIN pg_namespace n ON n.oid = e.extnamespace
        WHERE e.extname = 'ogr_fdw'
          AND e.extversion = '1.1' AND n.nspname = 'mssql'
    ) THEN
        RAISE EXCEPTION 'Unexpected ogr_fdw version or schema';
    END IF;

    SELECT r.rolname INTO STRICT rehearsal_owner
    FROM pg_database d
    JOIN pg_roles r ON r.oid = d.datdba
    WHERE d.datname = current_database();

    EXECUTE format('GRANT USAGE ON FOREIGN DATA WRAPPER ogr_fdw TO %I', rehearsal_owner);
END $$;

COMMIT;
