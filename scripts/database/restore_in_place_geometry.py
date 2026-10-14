"""One-table geometry recovery; no process control or explicit database locks.

Default command verifies one table read-only. apply-table needs separately
approved stop evidence, a fresh backup manifest, a reviewed plan and confirmation.
Never import or invoke the rehearsal migration function.
"""

import argparse
import hashlib
import importlib.util
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[2]
APPROVED_TRIGGERS = {
    ('evidence', 'plynovodni_potrubi', 'trg_recompute_network_plyn_potrubi'),
    ('evidence', 'plynovodni_uzly', 'trg_recompute_network_plyn_uzly'),
    ('evidence', 'plynovodni_uzly', 'trg_recompute_plynova_zarizeni_from_uzly'),
    ('evidence', 'vodovodni_potrubi', 'trg_set_nodes'),
}


def load_helpers():
    spec = importlib.util.spec_from_file_location('batch_planner', Path(__file__).with_name('plan_in_place_gis_recovery.py'))
    planner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(planner)
    return planner, planner.read_helpers()


def check(condition, code):
    if not condition:
        raise RuntimeError(code)


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def recovery_primary_key(source_keys, target_keys, row_count):
    check(source_keys == target_keys and len(source_keys) <= 1, 'primary_key_changed')
    keys = source_keys[0] if source_keys else []
    check(bool(keys) or row_count == 0, 'nonempty_table_without_primary_key')
    return keys


def approved_inputs(args, env):
    check(args.confirm == 'RESTORE_GEOMETRY', 'explicit_confirmation_required')
    check(bool(args.plan and args.plan_sha256 and args.stop_evidence and args.backup_manifest), 'reviewed_plan_stop_and_backup_required')
    plan_path = Path(args.plan).resolve()
    check(file_hash(plan_path) == args.plan_sha256, 'reviewed_plan_hash_mismatch')
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    batches = sum(plan['batch_groups'].values(), [])
    matches = [b for b in batches if (b['schema'], b['table']) == (args.schema, args.table)]
    check(len(matches) == 1, 'table_not_in_reviewed_plan')
    stopped_at = validate_scheduler_stop(args.stop_evidence)
    verify_backup(args.backup_manifest, env, stopped_at)
    return matches[0]


def validate_scheduler_stop(path):
    evidence = json.loads(Path(path).read_text(encoding='utf-8'))
    check(evidence.get('operation') == 'scheduler_only_stop' and evidence.get('stopped') is True
          and evidence.get('restarted') is False, 'scheduler_stop_not_proven')
    check(Path(evidence['project_root']).resolve() == ROOT, 'stop_evidence_wrong_project')
    stopped_at = datetime.fromisoformat(evidence['completed_at'].replace('Z', '+00:00'))
    check(stopped_at.tzinfo is not None, 'stop_timestamp_timezone_required')
    age = (datetime.now(timezone.utc) - stopped_at).total_seconds()
    check(0 <= age <= 6 * 3600, 'stop_evidence_expired')
    # Live check: refuse stale evidence if the scheduler process has reappeared.
    import subprocess
    script = """$ErrorActionPreference='Stop';
    $p=@(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^pythonw?\\.exe$'});
    if(@($p | Where-Object {-not $_.CommandLine -or -not $_.ExecutablePath}).Count){throw 'Unreadable Python identity'};
    $p | Where-Object {$_.CommandLine -match '(?:^|[\\s\"\\/])main\\.py(?:[\\s\"]|$)'} | ForEach-Object {Write-Output 'SCHEDULER_PRESENT'}"""
    current = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script], capture_output=True, timeout=15)
    check(current.returncode == 0 and not current.stdout.strip(), 'scheduler_reappeared_or_identity_unreadable')
    return stopped_at


def connection_fingerprint(env):
    return hashlib.sha256(json.dumps([env[k] for k in ('HOST','PGPORT','PGDATABASE')]).encode()).hexdigest()


def verify_backup(path, env, stopped_at):
    manifest = json.loads(Path(path).read_text(encoding='utf-8'))
    check(manifest.get('database') == env['PGDATABASE'] and manifest.get('status') == 'verified', 'backup_wrong_database_or_unverified')
    check(manifest.get('connection_fingerprint') == connection_fingerprint(env), 'backup_wrong_connection')
    backup_at = datetime.fromisoformat(manifest['completed_at'].replace('Z', '+00:00'))
    check(backup_at.tzinfo is not None and stopped_at <= backup_at <= datetime.now(timezone.utc), 'backup_not_after_stop')
    dump = Path(manifest['dump_file']).resolve()
    check(dump.is_file() and dump.stat().st_size == manifest['size_bytes'], 'backup_file_or_size_mismatch')
    check(file_hash(dump) == manifest['sha256'], 'backup_checksum_mismatch')


def table_preflight(source, target, schema, table, planner, helpers):
    check(schema in ('evidence', 'qgis'), 'unsupported_schema')
    src = helpers.catalog(source)
    dst = helpers.catalog(target)
    col = [r for r in src['columns'] if (r['schema'], r['table']) == (schema, table) and r['type_name'] == 'geometry']
    check(len(col) == 1, 'expected_one_geometry_column')
    col = col[0]
    check(re.fullmatch(r'geometry\([A-Za-z0-9]+,\d+\)', col['type']) is not None
          and not col['not_null'] and not col['has_default'], 'unsupported_column_definition')
    for cat in (src, dst):
        check(any((r['schema'], r['name']) == (schema, table) and r['kind'] == 'r' and not r['rls'] for r in cat['relations']), 'missing_table_or_rls')
    def fields(cat):
        return {r['name']: tuple(r[k] for k in ('type', 'not_null', 'identity', 'generated', 'default_fingerprint'))
                for r in cat['columns'] if (r['schema'], r['table']) == (schema, table) and r['name'] != col['name']}
    check(fields(src) == fields(dst), 'nonspatial_schema_changed')
    def pk(cat):
        return [r['columns'] for r in cat['constraints'] if (r['schema'], r['table']) == (schema, table) and r['kind'] == 'p']
    before = helpers.nonspatial(target, schema, table, col['name'])
    check(before == helpers.nonspatial(source, schema, table, col['name']), 'nonspatial_data_conflict')
    keys = recovery_primary_key(pk(src), pk(dst), len(before))
    values = helpers.spatial(source, schema, table, col['name'], keys)
    stats = helpers.spatial_stats(source, schema, table, col['name'])
    trig_rows = [dict(r) for r in target.execute(text("""
        SELECT t.tgname AS name,t.tgenabled AS enabled,(t.tgtype::int & 16)<>0 AS on_update,
        ARRAY(SELECT a.attname FROM unnest(t.tgattr) WITH ORDINALITY k(num,pos)
              JOIN pg_attribute a ON a.attrelid=t.tgrelid AND a.attnum=k.num ORDER BY k.pos) AS update_columns,
        md5(pg_get_triggerdef(t.oid)) AS definition_fingerprint
        FROM pg_trigger t WHERE t.tgrelid=to_regclass(:table) AND NOT t.tgisinternal ORDER BY t.tgname
    """), {'table': helpers.ref(schema, table)}).mappings()]
    relevant = [r for r in trig_rows if planner.fires_on_geometry_update(r, col['name'])]
    check(all((schema, table, r['name']) in APPROVED_TRIGGERS for r in relevant), 'unapproved_geometry_update_trigger')
    existing = [r for r in dst['columns'] if (r['schema'], r['table'], r['name']) == (schema, table, col['name'])]
    if existing:
        check(len(existing) == 1 and all(existing[0][k] == col[k] for k in ('type','not_null','has_default')), 'existing_geometry_definition_conflict')
        check(helpers.spatial(target, schema, table, col['name'], keys) == values, 'existing_geometry_value_conflict')
    return {'column': col, 'pk': keys, 'values': values, 'before': before, 'stats': stats,
            'triggers': trig_rows, 'relevant_triggers': relevant, 'already_restored': bool(existing),
            'before_catalog': dst}


def restore_table(target, batch, helpers):
    """Caller owns the transaction. No commit or explicit LOCK is issued here."""
    check(not batch['already_restored'], 'already_restored_no_write_needed')
    col = batch['column']
    schema, table = col['schema'], col['table']
    qualified = helpers.ref(schema, table)
    target.exec_driver_sql('ALTER TABLE ' + qualified + ' ADD COLUMN ' + helpers.qi(col['name']) + ' postgis.' + col['type'])
    # ADD COLUMN has acquired its automatic table lock. Recheck trigger inventory
    # before disabling anything, catching concurrent trigger DDL since preflight.
    actual = [dict(r) for r in target.execute(text("""
        SELECT tgname AS name,tgenabled AS enabled,md5(pg_get_triggerdef(oid)) AS definition_fingerprint
        FROM pg_trigger WHERE tgrelid=to_regclass(:table) AND NOT tgisinternal ORDER BY tgname
    """), {'table': qualified}).mappings()]
    expected = [{k:r[k] for k in ('name','enabled','definition_fingerprint')} for r in batch['triggers']]
    check(actual == expected, 'trigger_inventory_changed')
    for trig in batch['relevant_triggers']:
        target.exec_driver_sql('ALTER TABLE ' + qualified + ' DISABLE TRIGGER ' + helpers.qi(trig['name']))
    if batch['values']:
        predicate = ' AND '.join(helpers.qi(name) + '=:k' + str(i) for i,name in enumerate(batch['pk']))
        statement = text('UPDATE ' + qualified + ' SET ' + helpers.qi(col['name']) + '=postgis.ST_GeomFromEWKB(:geom) WHERE ' + predicate)
        values = [{**{'k'+str(i):value for i,value in enumerate(row[:-1])},'geom':row[-1]} for row in batch['values']]
        check(target.execute(statement, values).rowcount == len(values), 'updated_row_count_mismatch')
    for trig in batch['relevant_triggers']:
        helpers.trigger_state(target, {'schema':schema, 'table':table, **trig})
    verify_table(target, batch, helpers)


def verify_table(target, batch, helpers):
    col = batch['column']
    identity = (col['schema'], col['table'])
    check(helpers.nonspatial(target, *identity, col['name']) == batch['before'], 'nonspatial_values_modified')
    check(helpers.spatial(target, *identity, col['name'], batch['pk']) == batch['values'], 'geometry_or_key_mismatch')
    check(helpers.spatial_stats(target, *identity, col['name']) == batch['stats'], 'geometry_stats_mismatch')
    cat = helpers.catalog(target)
    columns = [r for r in cat['columns'] if (r['schema'],r['table'],r['name']) == identity+(col['name'],)]
    # Temporary integration objects are intentionally outside the app catalog;
    # their actual values/typmod are exercised by the SQL operations above.
    if identity[0] in ('evidence','qgis'):
        check(len(columns)==1 and all(columns[0][k]==col[k] for k in ('type','not_null','has_default')), 'restored_column_definition_mismatch')
    for category in ('constraints','indexes','triggers','sequence_owners'):
        check(cat[category] == batch['before_catalog'][category], 'existing_catalog_changed:'+category)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='preflight', choices=('preflight','apply-table'))
    parser.add_argument('--schema', required=True)
    parser.add_argument('--table', required=True)
    parser.add_argument('--confirm')
    parser.add_argument('--plan')
    parser.add_argument('--plan-sha256')
    parser.add_argument('--stop-evidence')
    parser.add_argument('--backup-manifest')
    args = parser.parse_args()
    env = RepositoryEnv(str(ROOT / '.env'))
    check(env['PGDATABASE'] != env['PGREPAIRDB'], 'source_target_conflict')
    approved = approved_inputs(args, env) if args.action == 'apply-table' else None
    planner, helpers = load_helpers()
    engines = []
    committed = False
    try:
        for key in ('PGREPAIRDB','PGDATABASE'):
            readonly = key == 'PGREPAIRDB' or args.action == 'preflight'
            engines.append(create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
                host=env['HOST'], port=int(env['PGPORT']), database=env[key]),
                connect_args={'connect_timeout':5,'options':'-c default_transaction_read_only='+('on' if readonly else 'off')},
                echo=False,hide_parameters=True))
        with engines[0].connect() as source, engines[1].connect() as target:
            for conn,key,ns in ((source,'PGREPAIRDB','public'),(target,'PGDATABASE','postgis')):
                conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'+(' READ ONLY' if key=='PGREPAIRDB' or args.action=='preflight' else ' READ WRITE'))
                conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
                conn.exec_driver_sql("SET LOCAL statement_timeout='30s'")
                conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,'+helpers.qi(ns))
                check(conn.exec_driver_sql('SELECT current_database()').scalar_one()==env[key], 'wrong_database')
                check(conn.exec_driver_sql('SELECT current_setting(\'session_replication_role\')').scalar_one()=='origin','unsupported_replication_role')
                check(conn.exec_driver_sql('SELECT n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname=\'postgis\'').scalar_one()==ns,'wrong_postgis_schema')
            batch = table_preflight(source,target,args.schema,args.table,planner,helpers)
            if approved:
                actual = [(r['name'],r['enabled'],r['definition_fingerprint']) for r in batch['relevant_triggers']]
                expected = [(r['name'],r['enabled'],r['definition_fingerprint']) for r in approved['geometry_update_triggers_requiring_review']]
                check(actual==expected and batch['stats']['rows']==approved['rows'] and batch['column']['type']==approved['type'], 'reviewed_batch_changed')
            if args.action=='apply-table' and not batch['already_restored']:
                restore_table(target,batch,helpers)
                target.commit()
                committed=True
                # Verify from a new transaction after commit; disclose commit even
                # if post-commit validation fails. Never promise rollback then.
                target.exec_driver_sql('SET TRANSACTION READ ONLY')
                target.exec_driver_sql("SET LOCAL statement_timeout='30s'")
                target.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
                verify_table(target,batch,helpers)
            target.rollback();source.rollback()
            result={'stage':'table_verified','action':args.action,'schema':args.schema,'table':args.table,
                    'rows':batch['stats']['rows'],'already_restored':batch['already_restored'],
                    'triggers_to_disable':[r['name'] for r in batch['relevant_triggers']],
                    'committed':committed,'checked_at':datetime.now(timezone.utc).isoformat()}
            print(json.dumps(result,ensure_ascii=True))
    except Exception as exc:
        print(json.dumps({'stage':'failed','error_type':type(exc).__name__,
                          'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed',
                          'sqlstate':getattr(getattr(exc,'orig',None),'pgcode',None),'committed':committed}))
        raise SystemExit(1)
    finally:
        for engine in engines:engine.dispose()


if __name__=='__main__':
    try:main()
    except RuntimeError as exc:
        print(json.dumps({'stage':'refused_before_database_access','code':str(exc),'committed':False}))
        raise SystemExit(1)
