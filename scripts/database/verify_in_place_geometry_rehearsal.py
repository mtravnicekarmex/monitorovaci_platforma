"""Integration proof on synthetic temporary objects in fixed rehearsal DB only.

All test DDL/data is rolled back. Existing rehearsal objects are read only;
production and PGREPAIRDB are never connected to by this test.
"""
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine

ROOT = Path(__file__).resolve().parents[2]
TARGET = 'gis_rehearsal_20261008'


def canonical_catalog(cat):
    return {key: sorted(rows, key=lambda row: json.dumps(row, sort_keys=True, default=str))
            for key, rows in cat.items()}


def main():
    env = RepositoryEnv(str(ROOT / '.env'))
    if TARGET in (env['PGDATABASE'], env['PGREPAIRDB']):
        raise RuntimeError('test_target_conflicts_with_source_or_production')
    spec = importlib.util.spec_from_file_location('restore', Path(__file__).with_name('restore_in_place_geometry.py'))
    recovery = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recovery)
    _, helpers = recovery.load_helpers()
    engine = create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'],
        host=env['HOST'], port=int(env['PGPORT']), database=TARGET),
        connect_args={'connect_timeout':5}, hide_parameters=True, echo=False)
    result = {'target':TARGET, 'production_unchanged':True, 'temporary_objects_only':True}
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
            recovery.check(conn.exec_driver_sql('SELECT current_database()').scalar_one()==TARGET, 'wrong_test_database')
            conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout='15s'")
            conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
            original = canonical_catalog(helpers.catalog(conn))
            conn.exec_driver_sql('CREATE TEMP TABLE gis_batch_probe(id integer PRIMARY KEY, marker text NOT NULL)')
            conn.exec_driver_sql("INSERT INTO pg_temp.gis_batch_probe VALUES (1,'original'),(2,'original')")
            conn.exec_driver_sql("CREATE FUNCTION pg_temp.gis_batch_probe_trigger() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN NEW.marker:='UNWANTED_TRIGGER_WRITE'; RETURN NEW; END $$")
            conn.exec_driver_sql('CREATE TRIGGER trg_set_nodes BEFORE UPDATE ON pg_temp.gis_batch_probe FOR EACH ROW EXECUTE FUNCTION pg_temp.gis_batch_probe_trigger()')
            triggers = [dict(row) for row in conn.exec_driver_sql("SELECT tgname AS name,tgenabled AS enabled,md5(pg_get_triggerdef(oid)) AS definition_fingerprint FROM pg_trigger WHERE tgrelid='pg_temp.gis_batch_probe'::regclass AND NOT tgisinternal ORDER BY tgname").mappings()]
            values = [(i, bytes(conn.exec_driver_sql("SELECT postgis.ST_AsEWKB(postgis.ST_GeomFromText('POINT("+str(i)+' '+str(i)+")',3857))").scalar_one())) for i in (1,2)]
            batch = {'column':{'schema':'pg_temp','table':'gis_batch_probe','name':'geom','type':'geometry(Point,3857)'},
                'pk':['id'], 'values':values, 'before':helpers.nonspatial(conn,'pg_temp','gis_batch_probe','geom'),
                'stats':{'rows':2,'nonnull':2,'empty':0,'invalid':0},
                'triggers':triggers, 'relevant_triggers':triggers, 'already_restored':False,
                'before_catalog':helpers.catalog(conn)}

            def check_baseline():
                recovery.check(not conn.exec_driver_sql("SELECT EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid='pg_temp.gis_batch_probe'::regclass AND attname='geom' AND NOT attisdropped)").scalar_one(), 'rollback_column_remaining')
                recovery.check(conn.exec_driver_sql("SELECT tgenabled FROM pg_trigger WHERE tgrelid='pg_temp.gis_batch_probe'::regclass AND tgname='trg_set_nodes'").scalar_one()=='O', 'rollback_trigger_disabled')
                recovery.check(helpers.nonspatial(conn,'pg_temp','gis_batch_probe','geom')==batch['before'], 'rollback_data_changed')

            savepoint = conn.begin_nested()
            recovery.restore_table(conn, batch, helpers)
            recovery.check(conn.exec_driver_sql("SELECT tgenabled FROM pg_trigger WHERE tgrelid='pg_temp.gis_batch_probe'::regclass AND tgname='trg_set_nodes'").scalar_one()=='O', 'trigger_not_restored_before_commit')
            result['restored_ewkb_nonspatial_and_trigger_state_verified'] = True
            savepoint.rollback()
            check_baseline()
            result['successful_batch_rollback_verified'] = True

            class FailBeforeEnable:
                def __getattr__(self, name):
                    return getattr(conn, name)

                def exec_driver_sql(self, statement, *args, **kwargs):
                    if ' ENABLE TRIGGER ' in statement:
                        conn.exec_driver_sql('SELECT 1/0')
                    return conn.exec_driver_sql(statement, *args, **kwargs)

            savepoint = conn.begin_nested()
            try:
                recovery.restore_table(FailBeforeEnable(), batch, helpers)
            except Exception as exc:
                recovery.check(getattr(getattr(exc,'orig',None),'pgcode',None)=='22012', 'unexpected_injected_failure')
                savepoint.rollback()
            else:
                raise RuntimeError('failure_not_injected')
            check_baseline()
            result['failure_after_update_restores_column_data_and_trigger_state'] = True
            recovery.check(canonical_catalog(helpers.catalog(conn))==original, 'existing_catalog_changed_inside_test')
            conn.rollback()
            conn.exec_driver_sql('SET TRANSACTION READ ONLY')
            # Rollback also resets SET LOCAL; use identical deparser resolution
            # before comparing fingerprints, avoiding a search_path false alarm.
            conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
            recovery.check(conn.exec_driver_sql("SELECT to_regclass('pg_temp.gis_batch_probe') IS NULL").scalar_one(), 'temporary_table_survived_outer_rollback')
            recovery.check(canonical_catalog(helpers.catalog(conn))==original, 'existing_catalog_changed_after_test')
            conn.rollback()
            result['existing_rehearsal_catalog_unchanged'] = True
            result['outer_rollback_removed_temporary_objects'] = True
        result['checked_at'] = datetime.now(timezone.utc).isoformat()
        output = ROOT / 'artifacts/mereni' / ('gis_in_place_temporary_integration_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'.json')
        with output.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
        print(json.dumps({**result, 'artifact':str(output.relative_to(ROOT))}))
    finally:
        engine.dispose()


if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        print(json.dumps({'stage':'failed','type':type(exc).__name__,
                          'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed',
                          'sqlstate':getattr(getattr(exc,'orig',None),'pgcode',None)}))
        raise SystemExit(1)
