"""SQL integration proof for object restoration in rollback-only scratch schema.

Fixed rehearsal DB only; existing data/objects untouched. Synthetic prototypes
are adapted to new object names, using real PostgreSQL definitions and ACLs.
"""
import hashlib
import importlib.util
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine

ROOT=Path(__file__).resolve().parents[2]
TARGET='gis_rehearsal_20261008'


class ScalarResult:
    def __init__(self,value):self.value=value
    def scalar_one(self):return self.value


def main():
    env=RepositoryEnv(str(ROOT/'.env'))
    if TARGET in (env['PGDATABASE'],env['PGREPAIRDB']):raise RuntimeError('test_target_conflict')
    spec=importlib.util.spec_from_file_location('objects',Path(__file__).with_name('restore_in_place_gis_objects.py'))
    objects=importlib.util.module_from_spec(spec);spec.loader.exec_module(objects)
    guard,read=objects.helpers()
    schema='gis_object_probe_'+str(os.getpid())
    read.SCHEMAS.add(schema)
    engine=create_engine(URL.create('postgresql+psycopg2',username=env['USER'],password=env['PASSWORD'],
        host=env['HOST'],port=int(env['PGPORT']),database=TARGET),connect_args={'connect_timeout':5},echo=False,hide_parameters=True)
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ')
            guard.check(conn.exec_driver_sql('SELECT current_database()').scalar_one()==TARGET,'wrong_test_database')
            conn.exec_driver_sql("SET LOCAL lock_timeout='2s'");conn.exec_driver_sql("SET LOCAL statement_timeout='15s'")
            conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
            from sqlalchemy import text
            guard.check(conn.execute(text('SELECT to_regnamespace(:name) IS NULL'),{'name':schema}).scalar_one(),'scratch_schema_exists')
            canonical=lambda cat:{k:sorted(v,key=lambda r:json.dumps(r,sort_keys=True,default=str)) for k,v in cat.items()}
            original=canonical(read.catalog(conn))
            conn.exec_driver_sql('CREATE SCHEMA '+read.qi(schema))
            base=read.ref(schema,'base')
            conn.exec_driver_sql('CREATE TABLE '+base+'(id integer PRIMARY KEY, marker text, geom postgis.geometry(Point,3857))')
            conn.exec_driver_sql("INSERT INTO "+base+" VALUES (1,'original',postgis.ST_GeomFromText('POINT(0 0)',3857))")
            conn.exec_driver_sql('CREATE INDEX ix_template ON '+base+' USING gist(geom)')
            conn.exec_driver_sql('CREATE FUNCTION '+read.ref(schema,'probe_trigger')+"() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$")
            conn.exec_driver_sql('CREATE TRIGGER tg_template BEFORE UPDATE OF marker ON '+base+' FOR EACH ROW EXECUTE FUNCTION '+read.ref(schema,'probe_trigger')+'()')
            conn.exec_driver_sql('CREATE VIEW '+read.ref(schema,'v_template')+' AS SELECT id,marker FROM '+base)
            conn.exec_driver_sql('GRANT SELECT ON TABLE '+read.ref(schema,'v_template')+' TO PUBLIC')
            initial=read.catalog(conn)
            before=read.nonspatial(conn,schema,'base','geom')

            class PrototypeSource:
                def execute(self,statement,params):
                    mapped=dict(params)
                    for field in ('name','table'):
                        if field in mapped:
                            for old,new in (('ix_restored','ix_template'),('v_restored','v_template')):
                                mapped[field]=mapped[field].replace(old,new)
                    if mapped.get('name')=='tg_restored':mapped['name']='tg_template'
                    result=conn.execute(statement,mapped)
                    if 'pg_get_indexdef' in str(statement):
                        return ScalarResult(result.scalar_one().replace('ix_template','ix_restored',1))
                    if 'pg_get_triggerdef' in str(statement):
                        return ScalarResult(result.scalar_one().replace('tg_template','tg_restored',1))
                    return result

            source=PrototypeSource();checked=[]
            for kind,prototype,new_name in (('indexes','ix_template','ix_restored'),('triggers','tg_template','tg_restored'),('views','v_template','v_restored')):
                row=dict(next(r for r in initial[kind] if r['schema']==schema and r['name']==prototype))
                row['name']=new_name
                if kind in ('indexes','triggers'):
                    ddl=objects.definition(source,kind,row,guard,read)
                    row['definition_fingerprint']=hashlib.md5(ddl.encode()).hexdigest()
                objects.restore_object(source,conn,kind,row,guard,read)
                checked.append(kind)
            guard.check(read.nonspatial(conn,schema,'base','geom')==before,'synthetic_rows_changed')
            guard.check(conn.exec_driver_sql('SELECT count(*) FROM '+read.ref(schema,'v_restored')).scalar_one()==1,'view_read_failed')
            conn.rollback()
            conn.exec_driver_sql('SET TRANSACTION READ ONLY');conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
            guard.check(conn.execute(text('SELECT to_regnamespace(:name) IS NULL'),{'name':schema}).scalar_one(),'scratch_schema_survived_rollback')
            guard.check(canonical(read.catalog(conn))==original,'existing_rehearsal_catalog_changed')
            conn.rollback()
        result={'target':TARGET,'production_unchanged':True,'existing_rehearsal_objects_unchanged':True,
                'new_synthetic_objects_only':True,'restored_and_verified':checked,'view_acl_verified':True,
                'synthetic_rows_unchanged':True,'outer_rollback_removed_scratch_schema':True,
                'checked_at':datetime.now(timezone.utc).isoformat()}
        output=ROOT/'artifacts/mereni'/('gis_in_place_objects_integration_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'.json')
        with output.open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2);stream.write('\n')
        print(json.dumps({**result,'artifact':str(output.relative_to(ROOT))}))
    finally:engine.dispose()


if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'stage':'failed','type':type(exc).__name__,
            'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed',
            'sqlstate':getattr(getattr(exc,'orig',None),'pgcode',None)}))
        raise SystemExit(1)
