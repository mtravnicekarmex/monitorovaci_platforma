"""Read-only production preflight by default; separately gated one-operation apply.

No application imports, runtime ensure, process control, activation or DROP CASCADE.
Credentials/keys stay in memory; reports contain metadata and aggregates only.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import text
from moduly.mereni.vodomery.reference_plan import FK_TABLES, State, checked_keys, key_hash, migration_candidates, plan_snapshot
from moduly.mereni.vodomery.reference_store import initialize_state, apply_decision, load_state

CONFIRMATIONS = {'create-fill': 'CREATE_FILL_VODOMERY_REFERENCE', 'add-fk': 'ADD_VODOMERY_REFERENCE_FK',
                 'validate-fk': 'VALIDATE_VODOMERY_REFERENCE_FK', 'drop-old-fk': 'DROP_OLD_VODOMERY_FK',
                 'restore-old-fk': 'RESTORE_OLD_VODOMERY_FK', 'remove-new-fk': 'REMOVE_NEW_VODOMERY_FK'}


def require(condition, code):
    if not condition:
        raise RuntimeError(code)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def qi(value):
    return '"' + value.replace('"', '""') + '"'


def recovery_guard():
    path = Path(__file__).with_name('restore_in_place_geometry.py')
    spec = importlib.util.spec_from_file_location('reference_recovery_guard', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reviewed_plan(args):
    # First gate, before .env, connection or file reads.
    require(args.confirm == CONFIRMATIONS.get(args.action) and args.action in CONFIRMATIONS,
            'explicit_operation_confirmation_required')
    require(all((args.plan, args.plan_sha256, args.stop_evidence, args.backup_manifest)),
            'plan_stop_and_backup_required')
    require(sha(args.plan) == args.plan_sha256, 'reviewed_plan_hash_mismatch')
    plan = json.loads(Path(args.plan).read_text(encoding='utf-8'))
    require(plan.get('operation') == 'vodomery_reference_preflight' and plan.get('apply_ready'),
            'preflight_not_ready')
    require(plan['runner_sha256'] == sha(__file__), 'runner_changed')
    if args.action != 'create-fill':
        require(args.table in {row[0] for row in FK_TABLES}, 'unreviewed_table')
    else:
        require(args.table is None, 'create_fill_has_no_consumer_table')
    return plan


def candidate_verified(plan):
    path = ROOT / 'artifacts/mereni/vodomery_reference_integration_candidate_manifest_20261012.json'
    require(sha(path) == plan['candidate_manifest_sha256'], 'candidate_manifest_changed')
    manifest = json.loads(path.read_text(encoding='utf-8'))
    for entry in manifest['files']:
        target = (ROOT / entry['path']).resolve()
        require(target.is_relative_to(ROOT) and sha(target) == entry['sha256'], 'candidate_source_changed')


def constraints(conn, table):
    return {row['conname']: dict(row) for row in conn.execute(text('''SELECT c.conname,
        pg_get_constraintdef(c.oid) AS definition,c.convalidated,c.condeferrable,
        c.confdeltype,c.confupdtype,n.nspname AS target_schema,t.relname AS target_table,
        ARRAY(SELECT a.attname FROM unnest(c.conkey) WITH ORDINALITY k(num,pos)
              JOIN pg_attribute a ON a.attrelid=c.conrelid AND a.attnum=k.num ORDER BY k.pos) AS columns
        FROM pg_constraint c JOIN pg_class t ON t.oid=c.confrelid
        JOIN pg_namespace n ON n.oid=t.relnamespace
        WHERE c.conrelid=to_regclass(:relation) AND c.contype='f' ORDER BY c.conname'''),
        {'relation': 'monitoring.' + qi(table)}).mappings()}


def reference_fk(row):
    return row is not None and (row['target_schema'], row['target_table'], row['columns'],
                               row['confdeltype'], row['confupdtype'], row['condeferrable']) == (
        'evidence', 'vodomery_identifikace', ['identifikace'], 'r', 'r', False)


def old_fk(row, update, delete):
    codes = {'CASCADE': 'c', 'RESTRICT': 'r', 'NO ACTION': 'a'}
    return row is not None and (row['target_schema'], row['target_table'], row['columns'],
                               row['confdeltype'], row['confupdtype'], row['condeferrable'],
                               row['convalidated']) == (
        'qgis', 'vodoměry', ['identifikace'], codes[delete], codes[update], False, True)


def row_count(conn, table):
    return conn.execute(text('SELECT count(*) FROM monitoring.' + qi(table))).scalar_one()


def preflight(conn, env):
    keys = checked_keys(conn.execute(text('SELECT identifikace FROM mssql."Zarizeni_vodomery"')).scalars().all())
    old_keys = checked_keys(conn.execute(text('SELECT identifikace FROM qgis."vodoměry"')).scalars().all())
    owner = dict(conn.execute(text('''SELECT c.relowner AS owner_oid,
        pg_has_role(c.relowner,'USAGE') AS owner_role_available,
        has_schema_privilege(c.relowner,'evidence','CREATE') AS owner_can_create_in_evidence,
        c.relowner=(SELECT oid FROM pg_roles WHERE rolname=current_user) AS owner_matches_runtime
        FROM pg_class c WHERE c.oid='qgis."vodoměry"'::regclass''')).mappings().one())
    targets_absent = conn.execute(text("SELECT to_regclass('evidence.vodomery_identifikace') IS NULL "
                                        "AND to_regclass('evidence.vodomery_identifikace_sync') IS NULL")).scalar_one()
    rows = []
    for table, new, old, update, delete in FK_TABLES:
        fks = constraints(conn, table)
        values = set(conn.execute(text('SELECT DISTINCT identifikace FROM monitoring.' + qi(table) +
                                      ' WHERE identifikace IS NOT NULL')).scalars().all())
        col = dict(conn.execute(text('''SELECT format_type(a.atttypid,a.atttypmod) AS type,a.attnotnull,
            a.attcollation=(SELECT oid FROM pg_collation WHERE collname='default') AS default_collation
            FROM pg_attribute a WHERE a.attrelid=to_regclass(:relation) AND a.attname='identifikace'
            AND NOT a.attisdropped'''), {'relation': 'monitoring.' + qi(table)}).mappings().one())
        rows.append(dict(table=table, new_constraint=new, old_constraint=old,
                         rows=row_count(conn, table), identifier_count=len(values),
                         missing_source_count=len(values - set(keys)), old_fk_valid=old_fk(fks.get(old), update, delete),
                         new_fk_absent=new not in fks, old_definition=fks.get(old, {}).get('definition'),
                         column=col))
    from moduly.mereni.vodomery.reference_runtime import reference_enabled
    guard = recovery_guard()
    manifest = ROOT / 'artifacts/mereni/vodomery_reference_integration_candidate_manifest_20261012.json'
    result = dict(operation='vodomery_reference_preflight', captured_at=datetime.now(timezone.utc).isoformat(),
                  connection_fingerprint=guard.connection_fingerprint(env), runner_sha256=sha(__file__),
                  candidate_manifest_sha256=sha(manifest), source_key_count=len(keys), source_key_hash=key_hash(keys),
                  old_key_count=len(old_keys), old_key_hash=key_hash(old_keys),
                  old_keys_missing_source_count=len(set(old_keys) - set(keys)),
                  targets_absent=targets_absent, ownership=owner, tables=rows,
                  activation_enabled=reference_enabled(), lock_timeout_seconds=2,
                  statement_timeout_seconds=20, database_changed=False)
    result['apply_ready'] = (targets_absent and owner['owner_role_available'] and
        owner['owner_can_create_in_evidence'] and not result['activation_enabled'] and
        result['old_keys_missing_source_count'] == 0 and all(
            r['old_fk_valid'] and r['new_fk_absent'] and r['missing_source_count'] == 0 and
            r['column']['type'] == 'character varying(250)' and r['column']['default_collation'] and
            r['column']['attnotnull'] == (r['table'] != 'vodomery_alert_rules') for r in rows))
    candidate_verified(result)
    return result


def verify_reference(conn, plan):
    state = load_state(conn)
    require(state.revision >= 1 and len(state.references) == plan['source_key_count'], 'reference_content_changed')
    require(all(r.source_present for r in state.references) and
            key_hash(r.identifikace for r in state.references) == plan['source_key_hash'], 'reference_keys_changed')
    owners = conn.execute(text('''SELECT relowner FROM pg_class WHERE oid IN (
        'evidence.vodomery_identifikace'::regclass,'evidence.vodomery_identifikace_sync'::regclass)''')).scalars().all()
    require(len(owners) == 2 and all(o == plan['ownership']['owner_oid'] for o in owners), 'reference_owner_changed')
    return state


def apply_one(conn, env, args, plan):
    require(conn.execute(text('SELECT current_database()')).scalar_one() == env['PGDATABASE'], 'wrong_database')
    from moduly.mereni.vodomery.reference_runtime import reference_enabled
    require(not reference_enabled(), 'activation_must_remain_disabled')
    conn.execute(text("SET LOCAL lock_timeout='2s'"))
    conn.execute(text("SET LOCAL statement_timeout='20s'"))
    if args.action == 'create-fill':
        current = preflight(conn, env)
        require(current['apply_ready'] and current['source_key_hash'] == plan['source_key_hash'] and
                current['old_key_hash'] == plan['old_key_hash'] and
                current['ownership'] == plan['ownership'], 'fresh_preflight_changed')
        keys = checked_keys(conn.execute(text('SELECT identifikace FROM mssql."Zarizeni_vodomery"')).scalars().all())
        require(key_hash(keys) == plan['source_key_hash'], 'source_changed_before_fill')
        ddl = migration_candidates()['01_create.sql'].split("SET LOCAL lock_timeout='2s';", 1)[1].rsplit('COMMIT;', 1)[0]
        conn.exec_driver_sql(ddl, execution_options={'no_parameters': True})
        now = datetime.now(timezone.utc)
        initialize_state(conn, at=now)
        decision = plan_snapshot(State(), keys, read_complete=True, accepted_at=now,
                                 initial_baseline_hash=plan['source_key_hash'])
        apply_decision(conn, decision)
        role = conn.execute(text('SELECT rolname FROM pg_roles WHERE oid=:owner'),
                            {'owner': plan['ownership']['owner_oid']}).scalar_one()
        # New objects only. No new roles, no mutation of existing schemas/ACL.
        for relation in ('evidence.vodomery_identifikace', 'evidence.vodomery_identifikace_sync'):
            conn.exec_driver_sql(f'ALTER TABLE {relation} OWNER TO {qi(role)}')
            conn.exec_driver_sql(f'REVOKE ALL ON TABLE {relation} FROM PUBLIC')
        runtime_role = conn.execute(text('SELECT current_user')).scalar_one()
        conn.exec_driver_sql('GRANT SELECT,INSERT,REFERENCES ON evidence.vodomery_identifikace TO ' + qi(runtime_role))
        conn.exec_driver_sql('GRANT UPDATE(last_seen_at,source_present) ON evidence.vodomery_identifikace TO ' + qi(runtime_role))
        conn.exec_driver_sql('GRANT SELECT,INSERT,UPDATE ON evidence.vodomery_identifikace_sync TO ' + qi(runtime_role))
        verify_reference(conn, plan)
        return dict(action=args.action, inserted_keys=len(keys), existing_consumer_data_changed=False)
    table, new, old, update, delete = next(r for r in FK_TABLES if r[0] == args.table)
    verify_reference(conn, plan)
    fks = constraints(conn, table)
    baseline = next(r for r in plan['tables'] if r['table'] == table)
    relation = 'monitoring.' + qi(table)
    before = row_count(conn, table)
    if args.action == 'add-fk':
        require(old_fk(fks.get(old), update, delete) and new not in fks and
                fks[old]['definition'] == baseline['old_definition'], 'old_fk_changed_or_new_exists')
        conn.exec_driver_sql(f'ALTER TABLE {relation} ADD CONSTRAINT {qi(new)} FOREIGN KEY (identifikace) '
                             'REFERENCES evidence.vodomery_identifikace (identifikace) '
                             'ON DELETE RESTRICT ON UPDATE RESTRICT NOT DEFERRABLE NOT VALID')
        require(reference_fk(constraints(conn, table).get(new)), 'new_fk_verification_failed')
    elif args.action == 'validate-fk':
        require(reference_fk(fks.get(new)) and old_fk(fks.get(old), update, delete), 'parallel_fks_required')
        conn.exec_driver_sql(f'ALTER TABLE {relation} VALIDATE CONSTRAINT {qi(new)}')
        require(constraints(conn, table)[new]['convalidated'], 'validation_not_proven')
    elif args.action == 'drop-old-fk':
        require(reference_fk(fks.get(new)) and fks[new]['convalidated'] and old_fk(fks.get(old), update, delete)
                and fks[old]['definition'] == baseline['old_definition'], 'validated_new_and_exact_old_required')
        # Do not remove even one legacy FK until all five new targets are valid.
        for other, name, *_ in FK_TABLES:
            row = constraints(conn, other).get(name)
            require(reference_fk(row) and row['convalidated'], 'all_five_new_fks_must_be_valid')
        conn.exec_driver_sql(f'ALTER TABLE {relation} DROP CONSTRAINT {qi(old)}')
        require(old not in constraints(conn, table), 'old_fk_not_removed')
    elif args.action == 'restore-old-fk':
        require(old not in fks and reference_fk(fks.get(new)) and fks[new]['convalidated'],
                'validated_new_and_absent_old_required')
        conn.exec_driver_sql(f'ALTER TABLE {relation} ADD CONSTRAINT {qi(old)} '
                             'FOREIGN KEY (identifikace) REFERENCES qgis."vodoměry" (identifikace) '
                             f'ON UPDATE {update} ON DELETE {delete} NOT DEFERRABLE NOT VALID')
        conn.exec_driver_sql(f'ALTER TABLE {relation} VALIDATE CONSTRAINT {qi(old)}')
        require(old_fk(constraints(conn, table).get(old), update, delete), 'old_restore_not_proven')
    else:
        require(reference_fk(fks.get(new)), 'new_fk_required')
        for other, _, old_name, old_update, old_delete in FK_TABLES:
            require(old_fk(constraints(conn, other).get(old_name), old_update, old_delete),
                    'all_five_old_fks_must_be_valid')
        conn.exec_driver_sql(f'ALTER TABLE {relation} DROP CONSTRAINT {qi(new)}')
        require(new not in constraints(conn, table), 'new_fk_not_removed')
    after = row_count(conn, table)
    require(before == after, 'consumer_row_count_changed')
    return dict(action=args.action, table=table, before_rows=before, after_rows=after,
                existing_consumer_data_changed=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['preflight', *CONFIRMATIONS])
    parser.add_argument('--output', type=Path, required=True)
    for name in ('confirm', 'plan', 'plan-sha256', 'stop-evidence', 'backup-manifest', 'table'):
        parser.add_argument('--' + name)
    args = parser.parse_args(argv)
    engine = None
    journal = None
    commit_state = 'not_started'
    try:
        plan = reviewed_plan(args) if args.action != 'preflight' else None
        out = args.output.resolve()
        require(out.suffix == '.json' and out.is_relative_to((ROOT / 'artifacts').resolve()) and not out.exists(),
                'new_artifact_required')
        if plan:
            candidate_verified(plan)
        from decouple import RepositoryEnv
        from sqlalchemy import URL, create_engine
        env = RepositoryEnv(str(ROOT / '.env'))
        guard = recovery_guard()
        if plan:
            require(plan['connection_fingerprint'] == guard.connection_fingerprint(env), 'connection_changed')
            stopped_at = guard.validate_scheduler_stop(args.stop_evidence)
            guard.verify_backup(args.backup_manifest, env, stopped_at)
            backup = json.loads(Path(args.backup_manifest).read_text(encoding='utf-8'))
            require(backup.get('full_archive_decode_verified') is True and
                    backup.get('owners_acl_comments_sequences_retained') is True, 'full_verified_backup_required')
            out.parent.mkdir(parents=True, exist_ok=True)
            journal = out.open('x+', encoding='utf-8')
            json.dump(dict(action=args.action, table=args.table, status='prepared', commit_state=commit_state), journal)
            journal.flush()
        engine = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
            host=env['HOST'], port=int(env['PGPORT']), database=env['PGDATABASE']), echo=False, hide_parameters=True,
            connect_args={'connect_timeout': 5, 'options': '-c timezone=UTC -c statement_timeout=20000 -c lock_timeout=2000' +
                          (' -c default_transaction_read_only=on' if not plan else '')})
        with engine.connect() as conn, conn.begin():
            if plan:
                commit_state = 'in_progress'
                result = apply_one(conn, env, args, plan)
                guard.validate_scheduler_stop(args.stop_evidence)
            else:
                conn.execute(text('SET TRANSACTION READ ONLY'))
                result = preflight(conn, env)
        if plan:
            commit_state = 'committed'
            result.update(committed=True, captured_at=datetime.now(timezone.utc).isoformat(),
                          activation_changed=False, scheduler_restarted=False)
        out.parent.mkdir(parents=True, exist_ok=True)
        if journal:
            journal.seek(0)
            json.dump(result, journal, ensure_ascii=True, indent=2)
            journal.truncate()
            journal.flush()
        else:
            with out.open('x', encoding='utf-8') as stream:
                json.dump(result, stream, ensure_ascii=True, indent=2)
        print(json.dumps(result, ensure_ascii=True))
        return 0
    except Exception as exc:
        print(json.dumps(dict(status='refused_or_failed',
                              error_code=str(exc) if type(exc) is RuntimeError else 'details_suppressed',
                              commit_state=commit_state)))
        return 2
    finally:
        if engine is not None:
            engine.dispose()
        if journal is not None:
            journal.close()


if __name__ == '__main__':
    raise SystemExit(main())
