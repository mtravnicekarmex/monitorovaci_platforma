"""Read-only runtime activation preflight; never applies synchronization or imports."""
from datetime import datetime, timezone
import argparse
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    engines = []
    try:
        out = args.output.resolve()
        if out.exists() or out.suffix != '.json' or not out.is_relative_to((ROOT / 'artifacts').resolve()):
            raise ValueError('new_artifact_required')
        from decouple import RepositoryEnv
        from sqlalchemy import URL, create_engine, text
        from moduly.mereni.vodomery.reference_runtime import fetch_source_keys, reference_enabled, validate_live_fk_contract
        from moduly.mereni.vodomery.reference_plan import plan_snapshot, checked_keys, key_hash
        spec = importlib.util.spec_from_file_location('migration_preflight', Path(__file__).with_name('migrate_vodomery_reference.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        env = RepositoryEnv(str(ROOT / '.env'))
        plan = json.loads((ROOT / 'artifacts/mereni/vodomery_reference_preflight_after_backup_20261012.json').read_text(encoding='utf-8'))
        if m.recovery_guard().connection_fingerprint(env) != plan['connection_fingerprint']:
            raise ValueError('wrong_connection')
        pg = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
            host=env['HOST'], port=int(env['PGPORT']), database=env['PGDATABASE']), echo=False, hide_parameters=True,
            connect_args={'connect_timeout': 5, 'options': '-c default_transaction_read_only=on -c statement_timeout=20000'})
        ms = create_engine(URL.create('mssql+pyodbc', username=env['USER'], password=env['PASSWORD'],
            host=env['HOST'], port=int(env['MSPORT']), database=env['MSDATABASE'],
            query={'driver': 'ODBC Driver 18 for SQL Server', 'Encrypt': 'no'}), echo=False, hide_parameters=True,
            connect_args={'timeout': 5})
        engines.extend((pg, ms))
        source = checked_keys(fetch_source_keys(ms))
        with pg.connect() as conn, conn.begin():
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            state = m.verify_reference(conn, plan)
            validate_live_fk_contract(conn)
            decision = plan_snapshot(state, source, read_complete=True, accepted_at=datetime.now(timezone.utc))
            same_source = key_hash(source) == plan['source_key_hash']
            passed = not reference_enabled() and same_source and decision.status == 'accepted'
            report = dict(mode='read_only_activation_preflight', captured_at=datetime.now(timezone.utc).isoformat(),
                passed=passed, activation_enabled=reference_enabled(), source_key_count=len(source),
                source_matches_migrated_reference=same_source, runtime_fk_contract_verified=True,
                decision=decision.summary(), database_changed=False, configuration_changed=False,
                scheduler_started=False)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2)
        print(json.dumps(report))
        return 0 if passed else 2
    except Exception:
        print(json.dumps(dict(error_code='activation_preflight_failed', database_changed=False, configuration_changed=False)))
        return 2
    finally:
        for engine in engines:
            engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
