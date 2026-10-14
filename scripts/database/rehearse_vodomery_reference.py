"""Explicitly gated synthetic PostgreSQL proof; all test DDL/DML rolls back.

Target is the existing isolated GIS rehearsal database, never PGDATABASE.
No source/foreign reads, process control, application imports or delivery.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from moduly.mereni.vodomery.reference_plan import FK_TABLES, migration_candidates

TARGET = 'gis_rehearsal_20261008'
SCHEMA = 'vodomery_reference_test_20261012'
CONCURRENCY_SCHEMA = 'vodomery_reference_concurrency_20261012'


def check_confirmation(value):
    if value != 'REHEARSE_VODOMERY_REFERENCE':
        raise RuntimeError('explicit_rehearsal_confirmation_required')


def stage_body(name):
    sql = migration_candidates()[name]
    # Only after explicit rehearsal gates: discard the closed review guard and
    # transaction wrapper. Caller owns one rollback-only transaction.
    body = sql.split("SET LOCAL lock_timeout='2s';", 1)[1].rsplit('COMMIT;', 1)[0]
    return body.replace('evidence.', f'"{SCHEMA}".').replace(
        'monitoring.', f'"{SCHEMA}".').replace('qgis.', f'"{SCHEMA}".')


def run_proof(engine):
    from dataclasses import replace
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError
    from moduly.mereni.vodomery.reference_plan import (
        ReferenceError, RemovalApproval, key_hash, plan_snapshot, state_hash,
    )
    from moduly.mereni.vodomery.reference_store import (
        apply_decision, initialize_state, load_state, record_failed_attempt,
    )

    passed = []
    with engine.connect() as conn:
        tx = conn.begin()
        try:
            conn.execute(text("SET LOCAL lock_timeout='2s'"))
            conn.execute(text("SET LOCAL statement_timeout='20s'"))
            if conn.execute(text('SELECT current_database()')).scalar_one() != TARGET:
                raise RuntimeError('unexpected_target_database')
            if conn.execute(text('SELECT to_regnamespace(:schema)'), {'schema': SCHEMA}).scalar():
                raise RuntimeError('test_schema_already_exists')
            conn.exec_driver_sql(f'CREATE SCHEMA "{SCHEMA}"')
            conn.exec_driver_sql(stage_body('01_create.sql'), execution_options={'no_parameters': True})
            prefix = f'"{SCHEMA}".'
            conn.exec_driver_sql(f'CREATE TABLE {prefix}"vodoměry" (identifikace varchar(250) PRIMARY KEY)')
            conn.exec_driver_sql(f"INSERT INTO {prefix}\"vodoměry\" VALUES ('TEST_A'),('TEST_B')")
            now = datetime.now(timezone.utc)
            initialize_state(conn, at=now, schema=SCHEMA)
            initial = load_state(conn, schema=SCHEMA)
            decision = plan_snapshot(initial, ['TEST_A', 'TEST_B'], read_complete=True,
                                     accepted_at=now, initial_baseline_hash=key_hash(['TEST_A', 'TEST_B']))
            current = apply_decision(conn, decision, schema=SCHEMA)
            first_seen = {r.identifikace: r.first_seen_at for r in current.references}
            passed.append('initial_snapshot_and_atomic_metadata')
            repeated = plan_snapshot(current, ['TEST_A', 'TEST_B'], read_complete=True,
                                     accepted_at=now + timedelta(seconds=1))
            current = apply_decision(conn, repeated, schema=SCHEMA)
            if first_seen != {r.identifikace: r.first_seen_at for r in current.references}:
                raise RuntimeError('first_seen_changed')
            passed.append('repeat_preserves_first_seen')
            missing = plan_snapshot(current, ['TEST_A'], read_complete=True,
                                    accepted_at=now + timedelta(seconds=2))
            before = state_hash(current)
            record_failed_attempt(conn, missing, at=now + timedelta(seconds=2), schema=SCHEMA)
            if state_hash(load_state(conn, schema=SCHEMA)) != before:
                raise RuntimeError('rejection_modified_reference')
            passed.append('rejected_removal_preserves_success_state')
            confirmed = plan_snapshot(current, ['TEST_A'], read_complete=True,
                                      accepted_at=now + timedelta(seconds=3),
                                      approval=RemovalApproval(current.revision, missing.snapshot_hash,
                                                               missing.removed_hash))
            current = apply_decision(conn, confirmed, schema=SCHEMA)
            if len(current.references) != 2 or next(r for r in current.references
                                                   if r.identifikace == 'TEST_B').source_present:
                raise RuntimeError('historical_key_not_retained')
            passed.append('approved_absence_retains_key')
            returned = plan_snapshot(current, ['TEST_A', 'TEST_B'], read_complete=True,
                                     accepted_at=now + timedelta(seconds=4))
            current = apply_decision(conn, returned, schema=SCHEMA)
            if first_seen != {r.identifikace: r.first_seen_at for r in current.references}:
                raise RuntimeError('returned_key_first_seen_changed')
            passed.append('return_reuses_historical_reference')
            stale = returned
            try:
                apply_decision(conn, stale, schema=SCHEMA)
            except ReferenceError as exc:
                if str(exc) != 'revision_conflict':
                    raise
            else:
                raise RuntimeError('stale_revision_not_rejected')
            passed.append('stale_revision_rejected_in_database')
            unavailable = plan_snapshot(current, None, read_complete=False,
                                        accepted_at=now + timedelta(seconds=5))
            record_failed_attempt(conn, unavailable, at=now + timedelta(seconds=5), schema=SCHEMA)
            if state_hash(load_state(conn, schema=SCHEMA)) != state_hash(current):
                raise RuntimeError('outage_modified_reference')
            passed.append('outage_preserves_accepted_state')
            next_decision = plan_snapshot(current, ['TEST_A', 'TEST_B', 'TEST_C'], read_complete=True,
                                          accepted_at=now + timedelta(seconds=6))
            # Corrupt a proposed immutable creation time: postwrite verification
            # must roll back the already-updated metadata and newly inserted key.
            changed = tuple(replace(r, first_seen_at=r.first_seen_at + timedelta(microseconds=1))
                            if r.identifikace == 'TEST_A' else r for r in next_decision.proposed.references)
            invalid = replace(next_decision, proposed=replace(next_decision.proposed, references=changed))
            try:
                apply_decision(conn, invalid, schema=SCHEMA)
            except ReferenceError as exc:
                if str(exc) != 'reference_postwrite_mismatch':
                    raise
            else:
                raise RuntimeError('postwrite_mismatch_not_rejected')
            if state_hash(load_state(conn, schema=SCHEMA)) != state_hash(current):
                raise RuntimeError('failed_apply_not_atomic')
            passed.append('failed_apply_rolls_back_keys_and_metadata')
            for table, _, old, update, delete in FK_TABLES:
                nullable = '' if table == 'vodomery_alert_rules' else 'NOT NULL'
                conn.exec_driver_sql(f'CREATE TABLE {prefix}"{table}" (identifikace varchar(250) {nullable}, '
                                     f'CONSTRAINT "{old}" FOREIGN KEY (identifikace) '
                                     f'REFERENCES {prefix}"vodoměry" (identifikace) '
                                     f'ON UPDATE {update} ON DELETE {delete})')
                conn.exec_driver_sql(f"INSERT INTO {prefix}\"{table}\" VALUES ('TEST_A')")
            for stage in ('02_add_fk.sql', '03_validate_fk.sql', '04_remove_legacy_fk.sql'):
                conn.exec_driver_sql(stage_body(stage), execution_options={'no_parameters': True})
            definitions = conn.execute(text("""SELECT c.confdeltype,c.confupdtype,c.convalidated,c.condeferrable
                FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid
                JOIN pg_namespace n ON n.oid=t.relnamespace
                WHERE n.nspname=:schema AND c.contype='f'"""), {'schema': SCHEMA}).all()
            if len(definitions) != 5 or any(tuple(row) != ('r', 'r', True, False) for row in definitions):
                raise RuntimeError('fk_definition_mismatch')
            passed.append('five_validated_restrict_fks')

            def reject(statement, label):
                savepoint = conn.begin_nested()
                try:
                    conn.exec_driver_sql(statement)
                except IntegrityError:
                    savepoint.rollback()
                    passed.append(label)
                else:
                    savepoint.rollback()
                    raise RuntimeError('expected_integrity_rejection_missing')

            for table, *_ in FK_TABLES:
                reject(f"INSERT INTO {prefix}\"{table}\" VALUES ('UNKNOWN')", 'unknown_key_' + table)
            reject(f"DELETE FROM {prefix}vodomery_identifikace WHERE identifikace='TEST_A'", 'restrict_delete')
            reject(f"UPDATE {prefix}vodomery_identifikace SET identifikace='RENAMED' "
                   "WHERE identifikace='TEST_A'", 'restrict_update')
            reject(f"INSERT INTO {prefix}vodomery_identifikace VALUES ('TEST_C',now(),NULL,true)",
                   'presence_requires_last_seen')
            for suffix in (' ', '\t', '\u00a0', '\u2003'):
                savepoint = conn.begin_nested()
                try:
                    conn.execute(text(f'INSERT INTO {prefix}vodomery_identifikace VALUES (:key,now(),now(),true)'),
                                 {'key': 'BAD' + suffix})
                except IntegrityError:
                    savepoint.rollback()
                else:
                    savepoint.rollback()
                    raise RuntimeError('whitespace_check_failed')
            passed.append('sql_whitespace_rejected')
            conn.exec_driver_sql(f"UPDATE {prefix}vodomery_identifikace SET source_present=false "
                                 "WHERE identifikace='TEST_A'")
            for table, *_ in FK_TABLES:
                conn.exec_driver_sql(f"INSERT INTO {prefix}\"{table}\" VALUES ('TEST_A')")
            passed.append('historical_backfill_with_absent_source')
            conn.exec_driver_sql(f'INSERT INTO {prefix}vodomery_alert_rules VALUES (NULL)')
            passed.append('nullable_global_rule')
            conn.exec_driver_sql(stage_body('06_rollback_after_switch.sql'), execution_options={'no_parameters': True})
            count = conn.execute(text("""SELECT count(*) FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid
                JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname=:schema AND c.contype='f'
                AND c.convalidated AND c.conname NOT LIKE 'fk_vodomery_%'"""), {'schema': SCHEMA}).scalar_one()
            if count != 5:
                raise RuntimeError('legacy_restore_failed')
            passed.append('legacy_fk_restore_before_new_fk_removal')
        finally:
            tx.rollback()
        # Separate read-only verification that transactional DDL left no schema.
        with conn.begin():
            conn.execute(text('SET TRANSACTION READ ONLY'))
            if conn.execute(text('SELECT to_regnamespace(:schema)'), {'schema': SCHEMA}).scalar():
                raise RuntimeError('rollback_cleanup_failed')
    return {'mode': 'isolated_rehearsal', 'passed_checks': passed,
            'test_transaction_rolled_back': True, 'production_changed': False}


def run_concurrency_proof(engine):
    """Separate authorization required: setup must commit for two-client visibility.

    Creates only a new fixed schema; drops only its two tables and schema,
    without CASCADE. Existing schema is refused, never reused or removed.
    """
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime, timedelta, timezone
    from threading import Event
    from sqlalchemy import text
    from moduly.mereni.vodomery.reference_plan import ReferenceError, key_hash, plan_snapshot
    from moduly.mereni.vodomery.reference_store import apply_decision, initialize_state, load_state

    schema = CONCURRENCY_SCHEMA
    owned = False
    attempted_cas = Event()
    result = None
    try:
        with engine.begin() as conn:
            conn.execute(text("SET LOCAL statement_timeout='5s'"))
            conn.execute(text("SET LOCAL lock_timeout='2s'"))
            if conn.execute(text('SELECT current_database()')).scalar_one() != TARGET:
                raise RuntimeError('unexpected_target_database')
            if conn.execute(text('SELECT to_regnamespace(:schema)'), {'schema': schema}).scalar():
                raise RuntimeError('test_schema_already_exists')
            conn.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
            body = stage_body('01_create.sql').replace(f'"{SCHEMA}".', f'"{schema}".')
            conn.exec_driver_sql(body, execution_options={'no_parameters': True})
            now = datetime.now(timezone.utc)
            initialize_state(conn, at=now, schema=schema)
            initial = load_state(conn, schema=schema)
            first = plan_snapshot(initial, ['TEST_A', 'TEST_B'], read_complete=True,
                                  accepted_at=now, initial_baseline_hash=key_hash(['TEST_A', 'TEST_B']))
            baseline = apply_decision(conn, first, schema=schema)
        owned = True  # Only after successful commit of our new schema.
        winner = plan_snapshot(baseline, ['TEST_A', 'TEST_B', 'TEST_C'], read_complete=True,
                               accepted_at=now + timedelta(seconds=1))
        loser = plan_snapshot(baseline, ['TEST_A', 'TEST_B', 'TEST_D'], read_complete=True,
                              accepted_at=now + timedelta(seconds=2))

        class ObservedConnection:
            def __init__(self, connection):
                self.connection = connection

            def __getattr__(self, name):
                return getattr(self.connection, name)

            def execute(self, statement, *args, **kwargs):
                if str(statement).lstrip().startswith('UPDATE') and 'RETURNING revision' in str(statement):
                    attempted_cas.set()  # After load_state, before the contested row update.
                return self.connection.execute(statement, *args, **kwargs)

        def second_client():
            with engine.begin() as conn:
                conn.execute(text("SET LOCAL statement_timeout='5s'"))
                conn.execute(text("SET LOCAL lock_timeout='2s'"))
                try:
                    apply_decision(ObservedConnection(conn), loser, schema=schema)
                except ReferenceError as exc:
                    return str(exc)
                return 'unexpected_stale_commit'

        with engine.connect() as conn:
            tx = conn.begin()
            try:
                conn.execute(text("SET LOCAL statement_timeout='5s'"))
                conn.execute(text("SET LOCAL lock_timeout='2s'"))
                apply_decision(conn, winner, schema=schema)  # Holds ordinary sync-row write lock.
                with ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(second_client)
                    if not attempted_cas.wait(timeout=3):
                        tx.rollback()
                        raise RuntimeError('second_client_did_not_reach_revision_update')
                    tx.commit()
                    if future.result(timeout=10) != 'revision_conflict':
                        raise RuntimeError('concurrent_stale_write_not_rejected')
            finally:
                if tx.is_active:
                    tx.rollback()
        with engine.begin() as conn:
            conn.execute(text('SET TRANSACTION READ ONLY'))
            final = load_state(conn, schema=schema)
            if final.revision != baseline.revision + 1 or {r.identifikace for r in final.references} != {
                    'TEST_A', 'TEST_B', 'TEST_C'}:
                raise RuntimeError('concurrent_result_mismatch')
        result = {'mode': 'isolated_concurrency_rehearsal', 'two_clients': True,
                  'stale_writer_rejected': True, 'winner_revision_verified': True,
                  'production_changed': False}
    finally:
        if owned:
            with engine.begin() as conn:
                conn.execute(text("SET LOCAL lock_timeout='2s'"))
                conn.execute(text("SET LOCAL statement_timeout='5s'"))
                conn.exec_driver_sql(f'DROP TABLE "{schema}".vodomery_identifikace')
                conn.exec_driver_sql(f'DROP TABLE "{schema}".vodomery_identifikace_sync')
                conn.exec_driver_sql(f'DROP SCHEMA "{schema}"')
            with engine.begin() as conn:
                conn.execute(text('SET TRANSACTION READ ONLY'))
                if conn.execute(text('SELECT to_regnamespace(:schema)'), {'schema': schema}).scalar():
                    raise RuntimeError('concurrency_cleanup_failed')
    result['test_schema_removed'] = True
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm')
    parser.add_argument('--concurrency', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    engine = None
    try:
        if args.concurrency:
            if args.confirm != 'REHEARSE_VODOMERY_REFERENCE_CONCURRENCY':
                raise RuntimeError('explicit_concurrency_confirmation_required')
        else:
            check_confirmation(args.confirm)  # Before .env, imports or connection.
        out = args.output.resolve()
        if out.suffix != '.json' or not out.is_relative_to((ROOT / 'artifacts').resolve()) or out.exists():
            raise RuntimeError('new_artifact_path_required')
        from decouple import RepositoryEnv
        from sqlalchemy import URL, create_engine
        env = RepositoryEnv(str(ROOT / '.env'))
        if TARGET in (env['PGDATABASE'], env['PGREPAIRDB']):
            raise RuntimeError('target_conflicts_with_source')
        url = URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
                         host=env['HOST'], port=int(env['PGPORT']), database=TARGET)
        engine = create_engine(url, echo=False, hide_parameters=True, connect_args={'connect_timeout': 5})
        result = run_concurrency_proof(engine) if args.concurrency else run_proof(engine)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
        print(json.dumps(result))
        return 0
    except Exception:
        # DB exceptions can carry SQL, parameters, host and operational identity.
        print(json.dumps({'mode': 'isolated_rehearsal', 'status': 'refused_or_failed',
                          'error_code': 'rehearsal_not_completed', 'production_changed': False}))
        return 2
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
