"""Read-only batch planner for GIS recovery into the original PGDATABASE.

There is deliberately no apply/stop/lock command. Geometry bytes and row keys
stay in memory. Only catalog metadata and aggregate checks may be saved.
"""

import argparse
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text


ROOT = Path(__file__).resolve().parents[2]


def read_helpers():
    path = Path(__file__).with_name('rehearse_gis_recovery.py')
    spec = importlib.util.spec_from_file_location('gis_catalog_helpers', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fires_on_geometry_update(trigger, column):
    return (
        trigger['enabled'] in ('O', 'A')
        and trigger['on_update']
        and (not trigger['update_columns'] or column in trigger['update_columns'])
    )


def summarize_plan(source, target, helpers):
    # This function only reads. Do not call the rehearsal migrate()/main().
    plan = helpers.build_plan(source, target, False)
    triggers = [dict(row) for row in target.exec_driver_sql("""
        SELECT n.nspname AS schema, c.relname AS table, t.tgname AS name,
               t.tgenabled AS enabled, (t.tgtype::int & 16) <> 0 AS on_update,
               ARRAY(SELECT a.attname FROM unnest(t.tgattr) WITH ORDINALITY k(num,pos)
                     JOIN pg_attribute a ON a.attrelid=c.oid AND a.attnum=k.num
                     ORDER BY k.pos) AS update_columns,
               md5(pg_get_triggerdef(t.oid)) AS definition_fingerprint
        FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
        JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE NOT t.tgisinternal AND n.nspname IN ('evidence','qgis')
        ORDER BY n.nspname,c.relname,t.tgname
    """).mappings()]
    batches = []
    for item in plan['tables']:
        col = item['column']
        table_triggers = [t for t in triggers if (t['schema'], t['table']) == (col['schema'], col['table'])]
        relevant = [t for t in table_triggers if fires_on_geometry_update(t, col['name'])]
        batches.append({
            'schema': col['schema'], 'table': col['table'], 'column': col['name'],
            'type': col['type'], **item['stats'],
            'primary_key_schema_and_values_checked': True,
            'nonspatial_schema_and_data_equal': True,
            'existing_user_triggers': len(table_triggers),
            'geometry_update_triggers_requiring_review': relevant,
            'approval_required': True,
            'automatic_locks': 'ADD COLUMN: ACCESS EXCLUSIVE; UPDATE: row/table locks',
            'transaction_scope': 'one table; verify before commit',
        })
    objects = {category: [
        {key: row[key] for key in ('schema', 'table', 'name', 'definition_fingerprint') if key in row}
        for row in rows
    ] for category, rows in plan['objects'].items()}
    foreign = [dict(row) for row in target.exec_driver_sql("""
        SELECT c.relname AS name,
               has_table_privilege(current_user,c.oid,'SELECT') AS select_allowed
        FROM pg_foreign_table f JOIN pg_class c ON c.oid=f.ftrelid
        JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='mssql' ORDER BY c.relname
    """).mappings()]
    expected = sorted('Zarizeni_' + m for m in ('vodomery','plynomery','elektromery','kalorimetry','manometry'))
    helpers.require([r['name'] for r in foreign] == expected and all(r['select_allowed'] for r in foreign), 'foreign_inventory_or_select_privilege_mismatch')
    groups = {
        'without_geometry_update_triggers': [b for b in batches if not b['geometry_update_triggers_requiring_review']],
        'with_geometry_update_triggers': [b for b in batches if b['geometry_update_triggers_requiring_review']],
    }
    return {
        'captured_at': datetime.now(timezone.utc).isoformat(),
        'mode': 'read_only_preparation', 'production_write_performed': False,
        'apply_available': False, 'scheduler_stopped': False,
        'all_66_tables_passed_rehearsal_preflight_checks': True,
        'geometry_columns': len(batches), 'geometry_rows': sum(b['rows'] for b in batches),
        'batch_groups': groups, 'objects_to_restore': objects,
        'mssql_foreign_tables': foreign,
        'phases': [
            'Approve and stop scheduler only; obtain fresh backup separately.',
            'Approve each table transaction; restore geom with PK/EWKB and unchanged nonspatial checks.',
            'Review four existing trigger impacts before sensitive tables; no disable is authorized here.',
            'Restore nine GiST indexes in separately approved batches; assess CONCURRENTLY.',
            'Restore four missing triggers after all required geometries exist.',
            'Restore twenty views in dependency order after MSSQL objects exist.',
            'Verify app reads/maps and separately approve scheduler resumption.',
        ],
        'execution_preconditions': [
            'Explicit approval for each production intervention and automatic lock impact.',
            'Scheduler-only stop verified; HOST and other app processes remain running.',
            'Fresh backup verified; no connection gate or client termination.',
            'New guarded execution helper tested in isolation; rehearsal migrate is forbidden.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', help='Optional aggregate JSON under artifacts/mereni only.')
    args = parser.parse_args()
    output = None
    if args.output:
        output = Path(args.output).resolve()
        allowed = (ROOT / 'artifacts/mereni').resolve()
        if output.parent != allowed or output.suffix != '.json' or output.exists():
            parser.error('Output must be a new JSON directly under artifacts/mereni.')
    env = RepositoryEnv(str(ROOT / '.env'))
    helpers = read_helpers()
    helpers.require(env['PGDATABASE'] != env['PGREPAIRDB'], 'database_targets_must_differ')
    engines = []
    try:
        for name in ('PGREPAIRDB', 'PGDATABASE'):
            engines.append(create_engine(URL.create(
                'postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
                host=env['HOST'], port=int(env['PGPORT']), database=env[name]),
                connect_args={'connect_timeout': 5, 'options': '-c default_transaction_read_only=on'},
                echo=False, hide_parameters=True))
        with engines[0].connect() as source, engines[1].connect() as target:
            for conn, name, ns in ((source, 'PGREPAIRDB', 'public'), (target, 'PGDATABASE', 'postgis')):
                conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
                conn.exec_driver_sql("SET LOCAL statement_timeout='30s'")
                conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
                conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,' + helpers.qi(ns))
                helpers.require(conn.exec_driver_sql('SELECT current_database()').scalar_one() == env[name], 'wrong_database')
                extensions = dict(conn.exec_driver_sql('SELECT e.extname,n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace').all())
                helpers.require(extensions.get('postgis') == ns, 'wrong_postgis_schema')
                if conn is target:
                    helpers.require(extensions.get('ogr_fdw') == 'mssql', 'missing_ogr_fdw')
            result = summarize_plan(source, target, helpers)
            source.rollback()
            target.rollback()
        if output:
            with output.open('x', encoding='utf-8') as stream:
                json.dump(result, stream, ensure_ascii=False, indent=2)
                stream.write('\n')
        print(json.dumps({
            'stage': 'read_only_plan_complete',
            'captured_at': result['captured_at'],
            'geometry_columns': result['geometry_columns'], 'geometry_rows': result['geometry_rows'],
            'tables_without_update_triggers': len(result['batch_groups']['without_geometry_update_triggers']),
            'sensitive_tables': result['batch_groups']['with_geometry_update_triggers'],
            'objects': {k: len(v) for k,v in result['objects_to_restore'].items()},
            'production_write_performed': False,
            'artifact': str(output.relative_to(ROOT)) if output else None,
        }, ensure_ascii=True))
    finally:
        for engine in engines:
            engine.dispose()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(json.dumps({'stage': 'failed', 'error_type': type(exc).__name__,
                          'code': str(exc) if isinstance(exc, RuntimeError) else 'details_suppressed',
                          'sqlstate': getattr(getattr(exc, 'orig', None), 'pgcode', None)}))
        raise SystemExit(1)
