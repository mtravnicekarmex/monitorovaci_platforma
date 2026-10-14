"""Read-only proof of first scheduled water import after reference activation."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start-proof', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    engine = None
    try:
        out = args.output.resolve()
        if out.exists() or out.suffix != '.json' or not out.is_relative_to((ROOT / 'artifacts').resolve()):
            raise ValueError('new_artifact_required')
        start = json.loads(args.start_proof.read_text(encoding='utf-8'))
        if start.get('operation') != 'scheduler_only_start' or start.get('status') != 'verified':
            raise ValueError('verified_start_required')
        started_at = datetime.fromisoformat(start['captured_at'].replace('Z', '+00:00'))
        from decouple import RepositoryEnv
        from sqlalchemy import URL, create_engine, text
        from moduly.mereni.vodomery.reference_runtime import reference_enabled, validate_live_fk_contract
        spec = importlib.util.spec_from_file_location('migration_live_check', Path(__file__).with_name('migrate_vodomery_reference.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        env = RepositoryEnv(str(ROOT / '.env'))
        plan = json.loads((ROOT / 'artifacts/mereni/vodomery_reference_preflight_after_backup_20261012.json').read_text(encoding='utf-8'))
        if m.recovery_guard().connection_fingerprint(env) != plan['connection_fingerprint']:
            raise ValueError('wrong_connection')
        engine = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
            host=env['HOST'], port=int(env['PGPORT']), database=env['PGDATABASE']), echo=False, hide_parameters=True,
            connect_args={'connect_timeout': 5, 'options': '-c default_transaction_read_only=on -c statement_timeout=20000'})
        metrics = json.loads((ROOT / 'core/scheduler/logs/scheduler_metrics.json').read_text(encoding='utf-8'))
        job = metrics['jobs']['vodomery_db_import']
        quarter = metrics['jobs']['quarter_hour_job']
        def is_new(value):
            if not value:
                return False
            observed = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if observed.tzinfo is None:
                observed = observed.replace(tzinfo=ZoneInfo('Europe/Prague'))
            return observed.astimezone(timezone.utc) > started_at.astimezone(timezone.utc)
        with engine.connect() as conn, conn.begin():
            conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            state = m.verify_reference(conn, plan)
            validate_live_fk_contract(conn)
            sync = dict(conn.execute(text('''SELECT revision,last_success_at,status,last_error_code,
                accepted_key_count FROM evidence.vodomery_identifikace_sync''')).mappings().one())
            count = m.row_count(conn, 'Mereni_vodomery_vse')
        checks = dict(activation_enabled=reference_enabled(), reference_synced_after_start=
            sync['revision'] >= 2 and sync['status'] == 'accepted' and sync['last_error_code'] is None
            and sync['last_success_at'] is not None and sync['last_success_at'] > started_at,
            exact_reference_keys=len(state.references) == plan['source_key_count'],
            validated_fk_contract=True, measurement_count_not_lower=count >= plan['tables'][0]['rows'],
            water_import_succeeded=job.get('last_status') == 'success' and is_new(job.get('last_completed')),
            quarter_job_succeeded=quarter.get('last_status') == 'success' and is_new(quarter.get('last_completed')))
        report = dict(mode='read_only_live_cycle', captured_at=datetime.now(timezone.utc).isoformat(),
            passed=all(checks.values()), checks=checks, reference_revision=sync['revision'],
            accepted_key_count=sync['accepted_key_count'], measurement_rows=count,
            water_import_last_status=job.get('last_status'), quarter_job_last_status=quarter.get('last_status'),
            database_changed=False, configuration_changed=False)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2)
        print(json.dumps(report))
        return 0 if report['passed'] else 2
    except Exception:
        print(json.dumps(dict(mode='read_only_live_cycle', error_code='live_cycle_check_failed', database_changed=False)))
        return 2
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
