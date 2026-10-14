-- Run as database administrator connected ONLY to gis_rehearsal_20261008.
-- Production and PGREPAIRDB must not be selected.
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'gis_rehearsal_20261008' THEN
        RAISE EXCEPTION 'Wrong database: rehearsal bootstrap refused';
    END IF;
    IF EXISTS (
        SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname IN ('dashboard','dbo','evidence','monitoring','mssql','qgis','revize','web_search')
          AND c.relkind IN ('r','p','v','m','f')
    ) THEN
        RAISE EXCEPTION 'Application objects already exist: bootstrap refused';
    END IF;
END $$;
CREATE SCHEMA IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA postgis VERSION '3.6.1';
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace
        WHERE e.extname='postgis' AND e.extversion='3.6.1' AND n.nspname='postgis'
    ) THEN
        RAISE EXCEPTION 'Unexpected PostGIS namespace/version';
    END IF;
END $$;
GRANT USAGE ON SCHEMA postgis TO PUBLIC;
REVOKE CREATE ON SCHEMA postgis FROM PUBLIC;
-- pg_dump may contain extension configuration-table data, even an empty COPY.
-- Permit the isolated database owner to restore it; do not grant PUBLIC INSERT.
DO $$
DECLARE rehearsal_owner name;
BEGIN
    SELECT r.rolname INTO rehearsal_owner
    FROM pg_database d JOIN pg_roles r ON r.oid=d.datdba
    WHERE d.datname=current_database();
    EXECUTE format('GRANT INSERT ON TABLE postgis.spatial_ref_sys TO %I', rehearsal_owner);
END $$;
COMMIT;
