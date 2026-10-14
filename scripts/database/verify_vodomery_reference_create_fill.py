"""Independent read-only postflight for the approved create-fill batch."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    engine = None
    try:
        out = args.output.resolve()
        if out.suffix != '.json' or out.exists() or not out.is_relative_to((ROOT / 'artifacts').resolve()):
            raise RuntimeError('new_artifact_required')
        plan = json.loads(args.plan.read_text(encoding='utf-8'))
        spec = importlib.util.spec_from_file_location('migration_postflight', Path(__file__).with_name('migrate_vodomery_reference.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        from decouple import RepositoryEnv
        from sqlalchemy import URL, create_engine, text
        from moduly.mereni.vodomery.reference_runtime import reference_enabled
        env = RepositoryEnv(str(ROOT / '.env'))
        if plan['connection_fingerprint'] != m.recovery_guard().connection_fingerprint(env):
            raise RuntimeError('wrong_connection')
        engine = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
            host=env['HOST'], port=int(env['PGPORT']), database=env['PGDATABASE']), echo=False, hide_parameters=True,
            connect_args={'connect_timeout': 5, 'options': '-c default_transaction_read_only=on -c statement_timeout=20000'})
        with engine.connect() as conn, conn.begin():
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            state = m.verify_reference(conn, plan)
            sync_count = conn.execute(text('SELECT count(*) FROM evidence.vodomery_identifikace_sync')).scalar_one()
            columns = [dict(r) for r in conn.execute(text('''SELECT a.attname,
                format_type(a.atttypid,a.atttypmod) AS type,a.attnotnull
                FROM pg_attribute a WHERE a.attrelid='evidence.vodomery_identifikace'::regclass
                AND a.attnum>0 AND NOT a.attisdropped ORDER BY a.attnum''')).mappings()]
            expected_columns = [dict(attname='identifikace', type='character varying(250)', attnotnull=True),
                                dict(attname='first_seen_at', type='timestamp with time zone', attnotnull=True),
                                dict(attname='last_seen_at', type='timestamp with time zone', attnotnull=False),
                                dict(attname='source_present', type='boolean', attnotnull=True)]
            grants = dict(conn.execute(text('''SELECT
                has_table_privilege('evidence.vodomery_identifikace','SELECT') AS reference_select,
                has_table_privilege('evidence.vodomery_identifikace','INSERT') AS reference_insert,
                has_table_privilege('evidence.vodomery_identifikace','REFERENCES') AS reference_references,
                has_column_privilege('evidence.vodomery_identifikace','last_seen_at','UPDATE') AS update_last_seen,
                has_column_privilege('evidence.vodomery_identifikace','source_present','UPDATE') AS update_presence,
                has_table_privilege('evidence.vodomery_identifikace_sync','SELECT') AS state_select,
                has_table_privilege('evidence.vodomery_identifikace_sync','INSERT') AS state_insert,
                has_table_privilege('evidence.vodomery_identifikace_sync','UPDATE') AS state_update,
                NOT EXISTS (SELECT 1 FROM pg_class c,
                    LATERAL aclexplode(COALESCE(c.relacl,acldefault('r',c.relowner))) acl
                    WHERE c.oid IN ('evidence.vodomery_identifikace'::regclass,
                                   'evidence.vodomery_identifikace_sync'::regclass)
                    AND acl.grantee=0) AS public_table_access_revoked''')).mappings().one())
            consumers = []
            for table, new, old, update, delete in m.FK_TABLES:
                fks = m.constraints(conn, table)
                baseline = next(r for r in plan['tables'] if r['table'] == table)
                count = m.row_count(conn, table)
                consumers.append(dict(table=table, rows=count, rows_unchanged=count == baseline['rows'],
                                      old_fk_intact=m.old_fk(fks.get(old), update, delete) and
                                      fks[old]['definition'] == baseline['old_definition'], new_fk_absent=new not in fks))
            passed = (state.revision == 1 and sync_count == 1 and columns == expected_columns and
                      all(grants.values()) and not reference_enabled() and all(
                          r['rows_unchanged'] and r['old_fk_intact'] and r['new_fk_absent'] for r in consumers))
            report = dict(mode='read_only_create_fill_postflight', captured_at=datetime.now(timezone.utc).isoformat(),
                          passed=passed, reference_key_count=len(state.references), sync_rows=sync_count,
                          revision=state.revision, all_keys_source_present=True, exact_key_hash_verified=True,
                          original_owner_verified=True, columns_match=columns == expected_columns,
                          effective_grants=grants, consumers=consumers, activation_enabled=reference_enabled(),
                          database_changed=False)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2)
        print(json.dumps(report))
        return 0 if passed else 2
    except Exception as exc:
        print(json.dumps({'mode': 'read_only_create_fill_postflight',
                          'error_code': str(exc) if type(exc) is RuntimeError else 'verification_failed',
                          'database_changed': False}))
        return 2
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
