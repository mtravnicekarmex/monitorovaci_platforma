"""Prepare an empty final candidate and private admin bootstrap, without downtime."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from psycopg2 import sql
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[2]
TARGET = 'gis_recovery_final_20261009'

def main():
    cfg = RepositoryEnv(str(ROOT / '.env'))
    if TARGET in (cfg['PGDATABASE'], cfg['PGREPAIRDB']):
        raise RuntimeError('target_conflicts_with_source')
    private = Path(os.environ['LOCALAPPDATA']) / 'monitorovaci_platforma/recovery' / TARGET
    if not private.is_dir() or (private / 'manifest.json').exists():
        raise RuntimeError('protected_directory_missing_or_already_prepared')
    engine = create_engine(URL.create('postgresql+psycopg2', username=cfg['USER'], password=cfg['PASSWORD'], host=cfg['HOST'], port=int(cfg['PGPORT']), database=cfg['PGDATABASE']), connect_args={'connect_timeout': 5}, echo=False, hide_parameters=True)
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql('SET TRANSACTION READ ONLY')
            metadata = dict(conn.execute(text("SELECT current_database()=:expected AS identity_verified,current_schemas(false) AS search_path,pg_encoding_to_char(encoding) AS encoding,datcollate,datctype,datlocprovider,datlocale,daticurules,pg_get_userbyid(datdba) AS owner,datacl,datconnlimit FROM pg_database WHERE datname=current_database()"), {'expected': cfg['PGDATABASE']}).mappings().one())
            if not metadata['identity_verified']:
                raise RuntimeError('source_identity_mismatch')
            if conn.execute(text('SELECT EXISTS(SELECT 1 FROM pg_database WHERE datname=:target)'), {'target': TARGET}).scalar_one():
                raise RuntimeError('target_already_exists')
            schemas = [dict(r) for r in conn.exec_driver_sql("SELECT nspname AS name,pg_get_userbyid(nspowner) AS owner,nspacl FROM pg_namespace WHERE nspname IN ('mssql','postgis') ORDER BY nspname").mappings()]
            extensions = [dict(r) for r in conn.exec_driver_sql("SELECT extname,extversion,pg_get_userbyid(extowner) AS owner FROM pg_extension WHERE extname='postgis'").mappings()]
            conn.rollback()
            if len(schemas) != 2 or len(extensions) != 1 or extensions[0]['extversion'] != '3.6.1':
                raise RuntimeError('source_infrastructure_inventory_changed')
        provider = {'c': 'libc', 'i': 'icu', 'b': 'builtin'}[metadata['datlocprovider']]
        command = sql.SQL('CREATE DATABASE {} TEMPLATE template0 ENCODING {} LC_COLLATE {} LC_CTYPE {} LOCALE_PROVIDER {}').format(sql.Identifier(TARGET), sql.Literal(metadata['encoding']), sql.Literal(metadata['datcollate']), sql.Literal(metadata['datctype']), sql.Literal(provider))
        if provider == 'icu':
            command += sql.SQL(' ICU_LOCALE {}').format(sql.Literal(metadata['datlocale']))
            if metadata['daticurules']:
                command += sql.SQL(' ICU_RULES {}').format(sql.Literal(metadata['daticurules']))
        elif provider == 'builtin':
            command += sql.SQL(' BUILTIN_LOCALE {}').format(sql.Literal(metadata['datlocale']))
        with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as conn:
            driver = conn.connection.driver_connection
            cursor = driver.cursor()
            # Construct the complete bootstrap before creating the DB.
            statements = ["-- ADMIN: only the empty final candidate, not production.\nBEGIN;\nDO $$ BEGIN\n IF current_database()<>'gis_recovery_final_20261009' THEN RAISE EXCEPTION 'Wrong database'; END IF;\n IF EXISTS(SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('dashboard','dbo','evidence','monitoring','qgis','revize','web_search') AND c.relkind IN ('r','p','v','m','f')) THEN RAISE EXCEPTION 'Final candidate is not empty'; END IF;\nEND $$;\n"]
            for schema in schemas:
                statements.append(sql.SQL('CREATE SCHEMA IF NOT EXISTS {} AUTHORIZATION {};').format(sql.Identifier(schema['name']), sql.Identifier(schema['owner'])).as_string(driver))
                statements.append(sql.SQL('ALTER SCHEMA {} OWNER TO {};').format(sql.Identifier(schema['name']), sql.Identifier(schema['owner'])).as_string(driver))
            statements.extend([
                sql.SQL('SET LOCAL ROLE {};').format(sql.Identifier(extensions[0]['owner'])).as_string(driver),
                "CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA postgis VERSION '3.6.1';",
                'RESET ROLE;',
                "CREATE EXTENSION IF NOT EXISTS ogr_fdw WITH SCHEMA mssql VERSION '1.1';",
                "DO $$ BEGIN\n IF NOT EXISTS(SELECT 1 FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='postgis' AND e.extversion='3.6.1' AND n.nspname='postgis') OR NOT EXISTS(SELECT 1 FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='ogr_fdw' AND e.extversion='1.1' AND n.nspname='mssql') THEN RAISE EXCEPTION 'Unexpected extension version/schema'; END IF;\nEND $$;",
                'GRANT USAGE ON SCHEMA postgis TO PUBLIC;',
                'REVOKE CREATE ON SCHEMA postgis FROM PUBLIC;',
                sql.SQL('GRANT USAGE,CREATE ON SCHEMA mssql TO {};').format(sql.Identifier(cfg['USER'])).as_string(driver),
                sql.SQL('GRANT USAGE ON FOREIGN DATA WRAPPER ogr_fdw TO {};').format(sql.Identifier(cfg['USER'])).as_string(driver),
                sql.SQL('GRANT INSERT ON TABLE postgis.spatial_ref_sys TO {};').format(sql.Identifier(cfg['USER'])).as_string(driver),
                'COMMIT;',
            ])
            (private / 'bootstrap_final_extensions.sql').write_text('\n'.join(statements) + '\n', encoding='utf-8')
            (private / 'source_database_properties_preliminary.json').write_text(json.dumps({'database': metadata, 'schemas': schemas, 'extensions': extensions}, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
            cursor.execute(command)
            cursor.execute(sql.SQL('REVOKE CONNECT,TEMPORARY ON DATABASE {} FROM PUBLIC').format(sql.Identifier(TARGET)))
            cursor.execute(sql.SQL('ALTER DATABASE {} SET search_path TO {}').format(sql.Identifier(TARGET), sql.SQL(', ').join(sql.Identifier(s) for s in metadata['search_path'])))
        manifest = {'target': TARGET, 'state': 'empty_awaiting_admin_bootstrap', 'created_at': datetime.now(timezone.utc).isoformat(), 'final_snapshot_captured': False, 'source_writers_stopped': False, 'ownership_acl_policy': 'Full final dump must preserve original owner/ACL; preliminary metadata is not the frozen final snapshot', 'temporary_bootstrap_grants_pending_review': True}
        (private / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'stage': 'empty_final_candidate_created', 'target': TARGET, 'private_bootstrap': str(private / 'bootstrap_final_extensions.sql'), 'production_unchanged': True, 'writers_still_running': True}))
    finally:
        engine.dispose()

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(json.dumps({'error_type': type(exc).__name__, 'details': str(exc) if isinstance(exc, RuntimeError) else 'suppressed'}))
        raise SystemExit(1)
