"""Export exact FDW definitions to a protected external admin SQL file only."""
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from decouple import RepositoryEnv
from psycopg2 import sql
from sqlalchemy import URL, create_engine

ROOT = Path(__file__).resolve().parents[2]
TARGET = 'gis_rehearsal_20261008'
TABLES = sorted('Zarizeni_' + medium for medium in ('vodomery', 'plynomery', 'kalorimetry', 'manometry', 'elektromery'))

def main():
    env = RepositoryEnv(str(ROOT / '.env'))
    if TARGET in (env['PGDATABASE'], env['PGREPAIRDB']):
        raise RuntimeError('target_conflicts_with_source')
    directory = Path(os.environ['LOCALAPPDATA']) / 'monitorovaci_platforma/recovery' / TARGET
    output = directory / 'restore_mssql_foreign_tables.sql'
    if not directory.is_dir() or output.exists():
        raise RuntimeError('protected_directory_missing_or_output_exists')
    # Directory ACL was restricted when preparing the production dump.
    engine = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'], host=env['HOST'], port=int(env['PGPORT']), database=env['PGREPAIRDB']), connect_args={'connect_timeout': 5}, echo=False)
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            conn.exec_driver_sql("SET LOCAL statement_timeout='10s'")
            identity = conn.exec_driver_sql('SELECT current_database()').scalar_one()
            if identity != env['PGREPAIRDB']:
                raise RuntimeError('source_identity_mismatch')
            tables = list(conn.exec_driver_sql("SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='mssql' AND c.relkind='f' ORDER BY c.relname").scalars())
            if tables != TABLES:
                raise RuntimeError('unexpected_foreign_table_inventory')
            servers = list(conn.exec_driver_sql("SELECT DISTINCT s.srvname,s.srvtype,s.srvversion,s.srvoptions,w.fdwname FROM pg_foreign_table f JOIN pg_class c ON c.oid=f.ftrelid JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_foreign_server s ON s.oid=f.ftserver JOIN pg_foreign_data_wrapper w ON w.oid=s.srvfdw WHERE n.nspname='mssql'").mappings())
            if len(servers) != 1 or servers[0]['srvname'] != 'mssql_server' or servers[0]['fdwname'] != 'ogr_fdw':
                raise RuntimeError('unexpected_foreign_server')
            if conn.exec_driver_sql("SELECT count(*) FROM pg_user_mappings WHERE srvname='mssql_server'").scalar_one():
                raise RuntimeError('user_mappings_require_separate_review')
            server = servers[0]
            options = [sql.SQL('{} {}').format(sql.Identifier(k), sql.Literal(v)) for k, v in (entry.split('=', 1) for entry in server['srvoptions'])]
            command = sql.SQL('CREATE SERVER {}').format(sql.Identifier(server['srvname']))
            if server['srvtype'] is not None:
                command += sql.SQL(' TYPE {}').format(sql.Literal(server['srvtype']))
            if server['srvversion'] is not None:
                command += sql.SQL(' VERSION {}').format(sql.Literal(server['srvversion']))
            command += sql.SQL(' FOREIGN DATA WRAPPER ogr_fdw OPTIONS ({});').format(sql.SQL(', ').join(options))
            server_ddl = command.as_string(conn.connection.driver_connection)
            conn.rollback()
    finally:
        engine.dispose()

    executable = Path(os.environ['LOCALAPPDATA']) / 'monitorovaci_platforma/tools/postgresql-18.2/client/pg_dump.exe'
    child = {k: v for k, v in os.environ.items() if not k.upper().startswith('PG')}
    child.update(PGHOST=env['HOST'], PGPORT=env['PGPORT'], PGUSER=env['USER'], PGPASSWORD=env['PASSWORD'], PGDATABASE=env['PGREPAIRDB'], PGCONNECT_TIMEOUT='10')
    completed = subprocess.run([str(executable), '--schema-only', '--table=mssql.*', '--strict-names', '--no-owner', '--no-acl', '--no-comments', '--no-security-labels', '--no-publications', '--no-subscriptions', '--lock-wait-timeout=5s'], env=child, capture_output=True, timeout=60)
    if completed.returncode:
        raise RuntimeError('pg_dump_failed_details_suppressed')
    definitions = completed.stdout.decode('utf-8')
    # pg_dump 18's psql-only restrict metacommands are inappropriate in a GUI SQL editor.
    definitions = '\n'.join(line for line in definitions.splitlines() if not line.startswith(('\\restrict ', '\\unrestrict ')))
    if len(re.findall(r'^CREATE FOREIGN TABLE ', definitions, re.M)) != 5 or re.search(r'^(CREATE SERVER|CREATE SCHEMA|CREATE EXTENSION|COPY |INSERT |UPDATE |DELETE |DROP )', definitions, re.M):
        raise RuntimeError('unexpected_dump_contents')
    bootstrap = (ROOT / 'scripts/database/gis_rehearsal_ogr_fdw_bootstrap.sql').read_text(encoding='utf-8').replace('\nBEGIN;\n', '\n').replace('\nCOMMIT;\n', '\n')
    absent_guard = """
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_foreign_server WHERE srvname='mssql_server')
       OR EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
                  WHERE n.nspname='mssql' AND c.relname IN
                  ('Zarizeni_vodomery','Zarizeni_plynomery','Zarizeni_kalorimetry','Zarizeni_manometry','Zarizeni_elektromery')) THEN
        RAISE EXCEPTION 'Existing MSSQL objects require inspection; nothing will be overwritten';
    END IF;
END $$;
"""
    ownership = """
DO $$
DECLARE
    rehearsal_owner name;
    table_name text;
BEGIN
    SELECT r.rolname INTO STRICT rehearsal_owner FROM pg_database d
    JOIN pg_roles r ON r.oid=d.datdba WHERE d.datname=current_database();
    EXECUTE format('ALTER SERVER mssql_server OWNER TO %I', rehearsal_owner);
    EXECUTE format('GRANT USAGE ON SCHEMA mssql TO %I', rehearsal_owner);
    FOREACH table_name IN ARRAY ARRAY['Zarizeni_vodomery','Zarizeni_plynomery','Zarizeni_kalorimetry','Zarizeni_manometry','Zarizeni_elektromery'] LOOP
        EXECUTE format('ALTER FOREIGN TABLE mssql.%I OWNER TO %I', table_name, rehearsal_owner);
        EXECUTE format('REVOKE ALL ON TABLE mssql.%I FROM PUBLIC', table_name);
        EXECUTE format('GRANT SELECT ON TABLE mssql.%I TO %I', table_name, rehearsal_owner);
    END LOOP;
END $$;
"""
    payload = '-- PRIVATE: contains original foreign-server connection options; do not share or commit.\nBEGIN;\nSET LOCAL lock_timeout=\'5s\';\n' + bootstrap + absent_guard + '\n' + server_ddl + '\n' + definitions + '\n' + ownership + '\nCOMMIT;\n'
    with output.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(payload)
    print(json.dumps({'stage': 'admin_sql_prepared_not_executed', 'target': TARGET, 'foreign_tables': TABLES, 'server': 'mssql_server', 'source_user_mappings': 0, 'sha256': hashlib.sha256(payload.encode()).hexdigest(), 'private_file': str(output)}))

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(json.dumps({'error_type': type(exc).__name__, 'details': str(exc) if isinstance(exc, RuntimeError) else 'suppressed'}))
        raise SystemExit(1)
