"""Read-only preflight or separately approved restoration of one GIS object.

Regular indexes are small and restored in individual short transactions, retaining
read access. No explicit locks, connection policy changes or process control.
Geometry phase must be complete before any object apply. No DROP/overwrite path.
"""
import argparse
import importlib.util
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text

ROOT=Path(__file__).resolve().parents[2]
KEYS={'indexes':('schema','table','name'),'triggers':('schema','table','name'),'views':('schema','name')}


def helpers():
    spec=importlib.util.spec_from_file_location('recovery',Path(__file__).with_name('restore_in_place_geometry.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module,module.load_helpers()[1]


def checked_identity(kind,row):
    return tuple(row[k] for k in KEYS[kind])


def inventory(source,target,plan,guard,read):
    src=read.catalog(source);dst=read.catalog(target);objects={};states={}
    for kind,keys in KEYS.items():
        source_rows={checked_identity(kind,r):r for r in src[kind]}
        target_rows={checked_identity(kind,r):r for r in dst[kind]}
        expected=plan['objects_to_restore'][kind]
        guard.check(len(expected)=={'indexes':9,'triggers':4,'views':20}[kind],'object_inventory_changed')
        objects[kind]=[];states[kind]=[]
        for reviewed in expected:
            identity=checked_identity(kind,reviewed)
            row=source_rows.get(identity)
            guard.check(row is not None and row['definition_fingerprint']==reviewed['definition_fingerprint'],'source_object_changed')
            existing=target_rows.get(identity)
            guard.check(existing is None or existing==row,'existing_object_conflict')
            objects[kind].append(row)
            states[kind].append({**{k:row[k] for k in keys},'already_restored':existing is not None})
    spatial=[c for c in src['columns'] if c['type_name']=='geometry' and c['schema'] in ('evidence','qgis')
             and any(r['schema']==c['schema'] and r['name']==c['table'] and r['kind']=='r' for r in src['relations'])]
    guard.check(len(spatial)==66,'geometry_inventory_changed')
    target_cols={(c['schema'],c['table'],c['name']):c for c in dst['columns']}
    missing=[c for c in spatial if (c['schema'],c['table'],c['name']) not in target_cols]
    for c in spatial:
        actual=target_cols.get((c['schema'],c['table'],c['name']))
        if actual:
            guard.check(all(actual[k]==c[k] for k in ('type','not_null','has_default')),'geometry_definition_conflict')
    return src,dst,objects,states,spatial,missing


def ordered_views(objects,src,guard):
    pending={(r['schema'],r['name']):r for r in objects['views']};ordered=[]
    while pending:
        ready=[key for key in pending if not any((r['schema'],r['name'])==key and
            (r['target_schema'],r['target_name']) in pending for r in src['view_dependencies'])]
        guard.check(bool(ready),'view_dependency_cycle')
        for key in sorted(ready):ordered.append(pending.pop(key))
    return ordered


def definition(source,kind,row,guard,read):
    if kind=='indexes':
        value=source.execute(text('SELECT pg_get_indexdef(to_regclass(:name))'),{'name':read.ref(row['schema'],row['name'])}).scalar_one()
        guard.check(row['method']=='gist' and row['valid'] and not row['unique'],'unsupported_index')
    elif kind=='triggers':
        value=source.execute(text('SELECT pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid=to_regclass(:table) AND tgname=:name'),
            {'table':read.ref(row['schema'],row['table']),'name':row['name']}).scalar_one()
    else:
        opts=source.execute(text('SELECT reloptions FROM pg_class WHERE oid=to_regclass(:name)'),{'name':read.ref(row['schema'],row['name'])}).scalar_one()
        guard.check(not opts,'view_options_require_review')
        value=source.execute(text('SELECT pg_get_viewdef(to_regclass(:name))'),{'name':read.ref(row['schema'],row['name'])}).scalar_one()
        value='CREATE VIEW '+read.ref(row['schema'],row['name'])+' AS '+value
    guard.check(not re.search(r'\bpublic\s*\.',value,re.I),'explicit_public_dependency_requires_review')
    return value


def view_acl(conn,row,read):
    return [tuple(r) for r in conn.execute(text("""
        SELECT CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE pg_get_userbyid(a.grantee) END,
               a.privilege_type,a.is_grantable
        FROM pg_class c CROSS JOIN LATERAL aclexplode(COALESCE(c.relacl,acldefault('r',c.relowner))) a
        WHERE c.oid=to_regclass(:name) ORDER BY 1,2,3
    """),{'name':read.ref(row['schema'],row['name'])}).all()]


def restore_object(source,target,kind,row,guard,read):
    ddl=definition(source,kind,row,guard,read)
    source_acl=view_acl(source,row,read) if kind=='views' else None
    if kind=='views':
        owner_ok=source.execute(text('SELECT pg_get_userbyid(relowner)=current_user FROM pg_class WHERE oid=to_regclass(:name)'),
            {'name':read.ref(row['schema'],row['name'])}).scalar_one()
        guard.check(owner_ok,'view_owner_requires_separate_privileged_review')
    target.exec_driver_sql(ddl,execution_options={'no_parameters':True})
    if kind=='triggers':read.trigger_state(target,row)
    if kind=='views':
        qualified=read.ref(row['schema'],row['name'])
        for grantee in sorted({r[0] for r in view_acl(target,row,read)}):
            target.exec_driver_sql('REVOKE ALL ON TABLE '+qualified+' FROM '+('PUBLIC' if grantee=='PUBLIC' else read.qi(grantee)))
        for grantee,privilege,grantable in source_acl:
            guard.check(privilege in ('SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER','MAINTAIN'),'unsupported_view_privilege')
            target.exec_driver_sql('GRANT '+privilege+' ON TABLE '+qualified+' TO '+('PUBLIC' if grantee=='PUBLIC' else read.qi(grantee))+
                (' WITH GRANT OPTION' if grantable else ''))
        guard.check(view_acl(target,row,read)==source_acl,'view_acl_mismatch')
    actual=[r for r in read.catalog(target)[kind] if checked_identity(kind,r)==checked_identity(kind,row)]
    guard.check(actual==[row],'restored_object_definition_mismatch')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',nargs='?',default='preflight',choices=('preflight','apply-object'))
    parser.add_argument('--kind',choices=tuple(KEYS));parser.add_argument('--schema');parser.add_argument('--name');parser.add_argument('--table')
    parser.add_argument('--plan',default=str(ROOT/'artifacts/mereni/gis_in_place_batches_2026_10_09.json'))
    parser.add_argument('--plan-sha256');parser.add_argument('--stop-evidence');parser.add_argument('--backup-manifest');parser.add_argument('--confirm')
    args=parser.parse_args();guard,read=helpers();env=RepositoryEnv(str(ROOT/'.env'))
    guard.check(env['PGDATABASE']!=env['PGREPAIRDB'],'source_target_conflict')
    if args.action=='apply-object':
        guard.check(args.confirm=='RESTORE_GIS_OBJECT' and args.kind and args.schema and args.name,'explicit_object_confirmation_required')
        guard.check(bool(args.plan_sha256 and args.stop_evidence and args.backup_manifest),'reviewed_plan_stop_and_backup_required')
        guard.check(guard.file_hash(Path(args.plan))==args.plan_sha256,'reviewed_plan_hash_mismatch')
        stopped_at=guard.validate_scheduler_stop(args.stop_evidence);guard.verify_backup(args.backup_manifest,env,stopped_at)
    plan=json.loads(Path(args.plan).read_text(encoding='utf-8'));engines=[];committed=False
    try:
        for key in ('PGREPAIRDB','PGDATABASE'):
            readonly=key=='PGREPAIRDB' or args.action=='preflight'
            engines.append(create_engine(URL.create('postgresql+psycopg2',username=env['USER'],password=env['PASSWORD'],
                host=env['HOST'],port=int(env['PGPORT']),database=env[key]),connect_args={'connect_timeout':5,
                'options':'-c default_transaction_read_only='+('on' if readonly else 'off')},echo=False,hide_parameters=True))
        with engines[0].connect() as source,engines[1].connect() as target:
            for c,key,ns in ((source,'PGREPAIRDB','public'),(target,'PGDATABASE','postgis')):
                c.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'+(' READ ONLY' if key=='PGREPAIRDB' or args.action=='preflight' else ' READ WRITE'))
                c.exec_driver_sql("SET LOCAL lock_timeout='2s'");c.exec_driver_sql("SET LOCAL statement_timeout='30s'")
                c.exec_driver_sql('SET LOCAL search_path=pg_catalog,'+ns)
                guard.check(c.exec_driver_sql('SELECT current_database()').scalar_one()==env[key],'wrong_database')
                guard.check(c.exec_driver_sql("SELECT n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='postgis'").scalar_one()==ns,'wrong_postgis_schema')
            src,dst,objects,states,spatial,missing=inventory(source,target,plan,guard,read)
            ordered=ordered_views(objects,src,guard)
            # Also deparse every definition now, before an outage starts.
            for kind,rows in objects.items():
                for row in rows:definition(source,kind,row,guard,read)
            if args.action=='apply-object':
                guard.check(not missing,'geometry_phase_incomplete')
                pks={(r['schema'],r['table']):r['columns'] for r in src['constraints'] if r['kind']=='p'}
                for col in spatial:
                    ident=(col['schema'],col['table']);keys=pks.get(ident,[])
                    guard.check(read.spatial(source,*ident,col['name'],keys)==read.spatial(target,*ident,col['name'],keys),'geometry_phase_value_conflict')
                matches=[r for r in objects[args.kind] if r['schema']==args.schema and r['name']==args.name
                         and (args.kind=='views' or r['table']==args.table)]
                guard.check(len(matches)==1,'unreviewed_object')
                row=matches[0]
                if args.kind=='views':
                    dependencies=[r for r in src['view_dependencies'] if (r['schema'],r['name'])==(row['schema'],row['name'])]
                    for dep in dependencies:
                        guard.check(target.execute(text('SELECT to_regclass(:name) IS NOT NULL'),{'name':read.ref(dep['target_schema'],dep['target_name'])}).scalar_one(),'view_dependency_missing')
                existing=[r for r in dst[args.kind] if checked_identity(args.kind,r)==checked_identity(args.kind,row)]
                if not existing:
                    restore_object(source,target,args.kind,row,guard,read)
                    target.commit();committed=True
                    target.exec_driver_sql('SET TRANSACTION READ ONLY');target.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
                    actual=[r for r in read.catalog(target)[args.kind] if checked_identity(args.kind,r)==checked_identity(args.kind,row)]
                    guard.check(actual==[row],'post_commit_definition_mismatch')
                    if args.kind=='views':guard.check(view_acl(target,row,read)==view_acl(source,row,read),'post_commit_acl_mismatch')
                src,dst,objects,states,spatial,missing=inventory(source,target,plan,guard,read)
            target.rollback();source.rollback()
            print(json.dumps({'stage':'object_preflight_passed' if args.action=='preflight' else 'object_verified',
                'remaining':{k:sum(not r['already_restored'] for r in v) for k,v in states.items()},
                'missing_geometry_columns':len(missing),'view_order':[{'schema':r['schema'],'name':r['name']} for r in ordered],
                'committed':committed,'checked_at':datetime.now(timezone.utc).isoformat()},ensure_ascii=True))
    except Exception as exc:
        print(json.dumps({'stage':'failed','type':type(exc).__name__,'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed',
            'sqlstate':getattr(getattr(exc,'orig',None),'pgcode',None),'committed':committed}))
        raise SystemExit(1)
    finally:
        for e in engines:e.dispose()


if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'stage':'refused_before_write','type':type(exc).__name__,
                          'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed','committed':False}))
        raise SystemExit(1)
