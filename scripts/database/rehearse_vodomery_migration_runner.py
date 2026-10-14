"""Test real production-runner phase logic only inside the approved rollback schema.

No production connection or source reads. Namespace proxy maps every migration
SQL relation to synthetic objects in gis_rehearsal_20261008.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path


def sibling(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def remap_sql(sql, schema):
    prefix = '"' + schema + '".'
    value = str(sql).replace("'mssql.Zarizeni_vodomery'", "'__source_identity__'")
    for original in ('evidence', 'monitoring', 'qgis', 'mssql'):
        value = value.replace('"' + original + '".', prefix).replace(original + '.', prefix)
    return value.replace("'__source_identity__'", "'mssql.Zarizeni_vodomery'")


def run_proof(engine):
    from argparse import Namespace
    from sqlalchemy import text

    m = sibling('migrate_vodomery_reference')
    h = sibling('rehearse_vodomery_reference')
    schema = h.SCHEMA
    prefix = '"' + schema + '".'

    def remap(sql):
        return remap_sql(sql, schema)

    class MappedResult:
        def __init__(self, result):
            self.result = result

        def mappings(self):
            rows = self.result.mappings().all()
            normalized = []
            for row in rows:
                row = dict(row)
                if row.get('target_schema') == schema:
                    row['target_schema'] = 'qgis' if row['target_table'] == 'vodoměry' else 'evidence'
                normalized.append(row)
            return normalized

    class MappedConnection:
        def __init__(self, conn):
            self.conn = conn

        def __getattr__(self, name):
            return getattr(self.conn, name)

        def execute(self, statement, parameters=None):
            if parameters is not None:
                if isinstance(parameters, dict):
                    parameters = {k: remap(v) if k == 'relation' else v for k, v in parameters.items()}
                result = self.conn.execute(text(remap(statement)), parameters)
            else:
                result = self.conn.execute(text(remap(statement)))
            if 'AS target_schema' in str(statement):
                return MappedResult(result)
            return result

        def exec_driver_sql(self, statement, **kwargs):
            return self.conn.exec_driver_sql(remap(statement), **kwargs)

    passed = []
    with engine.connect() as conn:
        tx = conn.begin()
        try:
            conn.execute(text("SET LOCAL statement_timeout='20s'"))
            conn.execute(text("SET LOCAL lock_timeout='2s'"))
            if conn.execute(text('SELECT current_database()')).scalar_one() != h.TARGET:
                raise RuntimeError('unexpected_rehearsal_target')
            if conn.execute(text('SELECT to_regnamespace(:schema)'), {'schema': schema}).scalar():
                raise RuntimeError('test_schema_already_exists')
            conn.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
            for table in ('vodoměry', 'Zarizeni_vodomery'):
                conn.exec_driver_sql(f'CREATE TABLE {prefix}{m.qi(table)} (identifikace varchar(250) PRIMARY KEY)')
                conn.exec_driver_sql(f"INSERT INTO {prefix}{m.qi(table)} VALUES ('TEST_A'),('TEST_B')")
            for table, _, old, update, delete in m.FK_TABLES:
                nullable = '' if table == 'vodomery_alert_rules' else 'NOT NULL'
                conn.exec_driver_sql(f'CREATE TABLE {prefix}{m.qi(table)} (identifikace varchar(250) {nullable}, '
                    f'CONSTRAINT {m.qi(old)} FOREIGN KEY (identifikace) '
                    f'REFERENCES {prefix}"vodoměry" (identifikace) ON UPDATE {update} ON DELETE {delete})')
                conn.exec_driver_sql(f"INSERT INTO {prefix}{m.qi(table)} VALUES ('TEST_A')")
            wrapped = MappedConnection(conn)
            env = dict(PGDATABASE=h.TARGET, HOST='isolated_rehearsal', PGPORT='0')
            plan = m.preflight(wrapped, env)
            if not plan['apply_ready']:
                raise RuntimeError('synthetic_preflight_failed')
            passed.append('production_runner_preflight')
            m.apply_one(wrapped, env, Namespace(action='create-fill'), plan)
            passed.append('create_fill_owner_and_grants')
            for action in ('add-fk', 'validate-fk', 'drop-old-fk', 'restore-old-fk', 'remove-new-fk'):
                for table, *_ in m.FK_TABLES:
                    m.apply_one(wrapped, env, Namespace(action=action, table=table), plan)
                passed.append('five_tables_' + action)
            for table, _, old, update, delete in m.FK_TABLES:
                rows = m.row_count(wrapped, table)
                fks = m.constraints(wrapped, table)
                if rows != 1 or not m.old_fk(fks.get(old), update, delete):
                    raise RuntimeError('roundtrip_changed_synthetic_consumer')
            passed.append('original_fk_and_data_roundtrip')
        finally:
            tx.rollback()
        with conn.begin():
            conn.execute(text('SET TRANSACTION READ ONLY'))
            if conn.execute(text('SELECT to_regnamespace(:schema)'), {'schema': schema}).scalar():
                raise RuntimeError('rollback_cleanup_failed')
    return dict(mode='isolated_production_runner_rehearsal', passed_checks=passed,
                test_transaction_rolled_back=True, production_changed=False)


if __name__ == '__main__':
    harness = sibling('rehearse_vodomery_reference')
    harness.run_proof = run_proof
    raise SystemExit(harness.main())
