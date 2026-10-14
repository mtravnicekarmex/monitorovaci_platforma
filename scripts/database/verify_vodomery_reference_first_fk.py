"""Read-only postflight for explicit sets of added and validated reference FKs."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--final', action='store_true')
    parser.add_argument('--added-table', action='append', choices=[
        'Mereni_vodomery_vse', 'vodomery_anomaly_profiles', 'vodomery_anomaly_events',
        'vodomery_expected_zero', 'vodomery_alert_rules'])
    parser.add_argument('--validated-table', action='append', choices=[
        'Mereni_vodomery_vse', 'vodomery_anomaly_profiles', 'vodomery_anomaly_events',
        'vodomery_expected_zero', 'vodomery_alert_rules'])
    parser.add_argument('--removed-old-table', action='append', choices=[
        'Mereni_vodomery_vse', 'vodomery_anomaly_profiles', 'vodomery_anomaly_events',
        'vodomery_expected_zero', 'vodomery_alert_rules'])
    args = parser.parse_args()
    added_tables = set(args.added_table or ['Mereni_vodomery_vse'])
    validated_tables = set(args.validated_table or [])
    removed_old_tables = set(args.removed_old_table or [])
    engine = None
    try:
        if not validated_tables.issubset(added_tables):
            raise RuntimeError('validated_tables_must_be_added')
        if removed_old_tables and len(validated_tables) != 5:
            raise RuntimeError('all_new_fks_must_be_validated_before_removal')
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
            consumers = []
            for table, new, old, update, delete in m.FK_TABLES:
                fks = m.constraints(conn, table)
                baseline = next(r for r in plan['tables'] if r['table'] == table)
                row = fks.get(new)
                expected_new = (m.reference_fk(row) and row['convalidated'] == (table in validated_tables)) if table in added_tables else row is None
                consumers.append(dict(table=table, rows=m.row_count(conn, table),
                    old_fk_intact=m.old_fk(fks.get(old), update, delete) and fks[old]['definition'] == baseline['old_definition'],
                    new_fk_matches_expected=expected_new, new_fk=row))
                consumers[-1]['rows_unchanged'] = consumers[-1]['rows'] == baseline['rows']
                consumers[-1]['old_fk_matches_expected'] = old not in fks if table in removed_old_tables else consumers[-1]['old_fk_intact']
                consumers[-1]['old_fk_present'] = old in fks
            sync_rows = conn.execute(text('SELECT count(*) FROM evidence.vodomery_identifikace_sync')).scalar_one()
            legacy_rows = conn.execute(text('SELECT count(*) FROM qgis."vodoměry"')).scalar_one()
            final_checks = {}
            map_source_count = None
            evidence_view_count = None
            if args.final:
                if len(removed_old_tables) != 5:
                    raise RuntimeError('final_requires_all_old_fks_removed')
                for item in consumers:
                    relation = 'monitoring.' + m.qi(item['table'])
                    item['orphan_count'] = conn.execute(text('SELECT count(*) FROM ' + relation +
                        ' c WHERE c.identifikace IS NOT NULL AND NOT EXISTS '
                        '(SELECT 1 FROM evidence.vodomery_identifikace r WHERE r.identifikace=c.identifikace)')).scalar_one()
                    column = dict(conn.execute(text('''SELECT format_type(a.atttypid,a.atttypmod) AS type,
                        a.attnotnull, a.attcollation=(SELECT oid FROM pg_collation WHERE collname='default') AS default_collation
                        FROM pg_attribute a WHERE a.attrelid=to_regclass(:relation) AND a.attname='identifikace'
                        AND NOT a.attisdropped'''), {'relation': relation}).mappings().one())
                    baseline = next(r for r in plan['tables'] if r['table'] == item['table'])
                    item['column_contract_unchanged'] = column == baseline['column']
                final_checks['consumer_integrity'] = all(r['orphan_count'] == 0 and r['column_contract_unchanged'] for r in consumers)
                final_checks['legacy_row_count_unchanged'] = legacy_rows == plan['old_key_count']
                final_checks['no_fk_targets_qgis_water_registry'] = conn.execute(text('''SELECT NOT EXISTS (
                    SELECT 1 FROM pg_constraint WHERE contype='f' AND confrelid='qgis."vodoměry"'::regclass)''')).scalar_one()
                final_checks['effective_grants_and_public_revoke'] = conn.execute(text('''SELECT
                    has_table_privilege('evidence.vodomery_identifikace','SELECT')
                    AND has_table_privilege('evidence.vodomery_identifikace','INSERT')
                    AND has_table_privilege('evidence.vodomery_identifikace','REFERENCES')
                    AND has_column_privilege('evidence.vodomery_identifikace','last_seen_at','UPDATE')
                    AND has_column_privilege('evidence.vodomery_identifikace','source_present','UPDATE')
                    AND has_table_privilege('evidence.vodomery_identifikace_sync','SELECT')
                    AND has_table_privilege('evidence.vodomery_identifikace_sync','INSERT')
                    AND has_table_privilege('evidence.vodomery_identifikace_sync','UPDATE')
                    AND NOT EXISTS (SELECT 1 FROM pg_class c,
                        LATERAL aclexplode(COALESCE(c.relacl,acldefault('r',c.relowner))) acl
                        WHERE c.oid IN ('evidence.vodomery_identifikace'::regclass,
                                       'evidence.vodomery_identifikace_sync'::regclass) AND acl.grantee=0)''')).scalar_one()
                views = conn.execute(text("SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='evidence' AND c.relkind='v'")).scalars().all()
                for view in views:
                    conn.exec_driver_sql('SELECT * FROM evidence.' + m.qi(view) + ' LIMIT 0')
                final_checks['evidence_views_readable'] = bool(views)
                evidence_view_count = len(views)
                final_checks['water_view_readable'] = conn.execute(text('SELECT count(*) FROM evidence."v_VODOMĚRY"')).scalar_one() == plan['source_key_count']
                sources = conn.execute(text('SELECT DISTINCT source_schema,source_table FROM dashboard."Map_Layers"')).all()
                for schema, table in sources:
                    conn.exec_driver_sql('SELECT * FROM ' + m.qi(schema) + '.' + m.qi(table) + ' LIMIT 0')
                map_source_count = len(sources)
                final_checks['configured_map_sources_readable'] = map_source_count == 29
                columns = conn.execute(text('''SELECT a.attname,format_type(a.atttypid,a.atttypmod),a.attnotnull
                    FROM pg_attribute a WHERE a.attrelid='evidence.vodomery_identifikace'::regclass
                    AND a.attnum>0 AND NOT a.attisdropped ORDER BY a.attnum''')).all()
                final_checks['reference_columns_match'] = [tuple(r) for r in columns] == [
                    ('identifikace','character varying(250)',True),
                    ('first_seen_at','timestamp with time zone',True),
                    ('last_seen_at','timestamp with time zone',False),('source_present','boolean',True)]
            passed = state.revision == 1 and sync_rows == 1 and not reference_enabled() and all(
                r['old_fk_matches_expected'] and r['new_fk_matches_expected'] and r['rows_unchanged'] for r in consumers)
            passed = passed and all(final_checks.values())
            report = dict(mode='read_only_first_fk_postflight', captured_at=datetime.now(timezone.utc).isoformat(),
                passed=passed, reference_key_count=len(state.references), revision=state.revision, sync_rows=sync_rows,
                exact_reference_verified=True, expected_added_tables=sorted(added_tables),
                expected_validated_tables=sorted(validated_tables),
                expected_removed_old_tables=sorted(removed_old_tables), legacy_registry_rows=legacy_rows,
                final_checks=final_checks,
                map_source_count=map_source_count, evidence_view_count=evidence_view_count,
                consumers=consumers, activation_enabled=reference_enabled(), database_changed=False)
        with out.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
        print(json.dumps(report, ensure_ascii=False))
        return 0 if passed else 2
    except Exception:
        print(json.dumps(dict(mode='read_only_first_fk_postflight', error_code='verification_failed', database_changed=False)))
        return 2
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
