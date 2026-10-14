"""Read-only full source comparison and aggregate privilege baseline; no runtime ensures."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    engines = []
    try:
        out = args.output.resolve()
        if out.suffix != '.json' or out.exists() or not out.is_relative_to((ROOT / 'artifacts').resolve()):
            raise ValueError('new_artifact_required')
        from decouple import RepositoryEnv
        from sqlalchemy import URL, create_engine, text
        from moduly.mereni.vodomery.reference_plan import checked_keys
        from moduly.mereni.vodomery.reference_plan import FK_TABLES
        from moduly.mereni.vodomery.reference_runtime import fetch_source_keys, reference_enabled
        env = RepositoryEnv(str(ROOT / '.env'))
        pg = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
                                     host=env['HOST'], port=int(env['PGPORT']), database=env['PGDATABASE']),
                           echo=False, hide_parameters=True, connect_args={'connect_timeout': 5,
                           'options': '-c default_transaction_read_only=on -c statement_timeout=20000 -c lock_timeout=2000'})
        ms = create_engine(URL.create('mssql+pyodbc', username=env['USER'], password=env['PASSWORD'],
                                     host=env['HOST'], port=int(env['MSPORT']), database=env['MSDATABASE'],
                                     query={'driver': 'ODBC Driver 18 for SQL Server', 'Encrypt': 'no'}),
                           echo=False, hide_parameters=True, connect_args={'timeout': 5})
        engines.extend((pg, ms))
        direct_raw = fetch_source_keys(ms)
        direct = checked_keys(direct_raw)
        with pg.connect() as conn, conn.begin():
            conn.execute(text('SET TRANSACTION READ ONLY'))
            foreign_raw = tuple(conn.execute(text('SELECT identifikace FROM mssql."Zarizeni_vodomery"')).scalars().all())
            foreign = checked_keys(foreign_raw)
            privilege = dict(conn.execute(text('''SELECT
                has_schema_privilege('evidence','USAGE') AS evidence_usage,
                has_schema_privilege('evidence','CREATE') AS evidence_create,
                has_schema_privilege('monitoring','USAGE') AS monitoring_usage,
                has_table_privilege('mssql."Zarizeni_vodomery"','SELECT') AS foreign_source_select,
                (SELECT rolsuper FROM pg_roles WHERE rolname=current_user) AS current_role_superuser,
                to_regclass('evidence.vodomery_identifikace') IS NOT NULL AS reference_exists,
                to_regclass('evidence.vodomery_identifikace_sync') IS NOT NULL AS sync_state_exists
                ''' )).mappings().one())
            consumers = {}
            for table, *_ in FK_TABLES:
                qualified = 'monitoring."' + table + '"'
                consumers[table] = dict(conn.execute(text('''SELECT
                    has_table_privilege(:relation,'SELECT') AS select_allowed,
                    has_table_privilege(:relation,'INSERT') AS insert_allowed,
                    has_table_privilege(:relation,'UPDATE') AS update_allowed,
                    has_table_privilege(:relation,'DELETE') AS delete_allowed,
                    (SELECT pg_has_role(c.relowner,'USAGE') FROM pg_class c
                     WHERE c.oid=to_regclass(:relation)) AS owner_role_available'''),
                    {'relation': qualified}).mappings().one())
        result = dict(mode='read_only', captured_at=datetime.now(timezone.utc).isoformat(),
                      direct_source_count=len(direct_raw), foreign_source_count=len(foreign_raw),
                      source_quality_valid=True, source_sets_equal=set(direct) == set(foreign),
                      direct_only_count=len(set(direct) - set(foreign)),
                      foreign_only_count=len(set(foreign) - set(direct)),
                      reference_enabled=reference_enabled(), privileges=privilege,
                      consumer_privileges=consumers,
                      target_table_grants_review_pending=not privilege['reference_exists'],
                      database_changed=False)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
        print(json.dumps(result))
        return 0 if result['source_sets_equal'] else 2
    except Exception:
        print(json.dumps(dict(mode='read_only', error_code='integration_audit_failed', database_changed=False)))
        return 2
    finally:
        for engine in engines:
            engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
