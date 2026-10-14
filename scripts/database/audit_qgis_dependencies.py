"""Read-only qgis retirement audit; outputs metadata and aggregates only.

No application imports, runtime ensure functions, DDL, writes or process control.
Connection secrets and database function bodies never enter the report.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/mereni/qgis_dependency_audit_2026_10_12.json'


def qi(value):
    return '"' + value.replace('"', '""') + '"'


def ref(schema, name):
    return qi(schema) + '.' + qi(name)


QUERIES = {
    'relations': """SELECT c.oid,n.nspname AS schema,c.relname AS name,c.relkind AS kind,
        c.relrowsecurity AS rls,has_table_privilege(c.oid,'SELECT') AS readable
        FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='qgis' ORDER BY c.relkind,c.relname""",
    'columns': """SELECT n.nspname AS schema,c.relname AS table,a.attname AS name,
        format_type(a.atttypid,a.atttypmod) AS type,a.attnotnull AS not_null
        FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid
        JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname IN ('qgis','evidence') AND c.relkind IN ('r','p')
        AND a.attnum>0 AND NOT a.attisdropped ORDER BY n.nspname,c.relname,a.attnum""",
    'foreign_keys': """SELECT sn.nspname AS source_schema,s.relname AS source_table,
        tn.nspname AS target_schema,t.relname AS target_table,con.conname AS name,
        con.convalidated AS validated,con.confdeltype AS on_delete,
        ARRAY(SELECT a.attname FROM unnest(con.conkey) WITH ORDINALITY k(num,pos)
          JOIN pg_attribute a ON a.attrelid=s.oid AND a.attnum=k.num ORDER BY pos) AS source_columns,
        ARRAY(SELECT a.attname FROM unnest(con.confkey) WITH ORDINALITY k(num,pos)
          JOIN pg_attribute a ON a.attrelid=t.oid AND a.attnum=k.num ORDER BY pos) AS target_columns
        FROM pg_constraint con JOIN pg_class s ON s.oid=con.conrelid
        JOIN pg_namespace sn ON sn.oid=s.relnamespace JOIN pg_class t ON t.oid=con.confrelid
        JOIN pg_namespace tn ON tn.oid=t.relnamespace
        WHERE con.contype='f' AND (sn.nspname='qgis' OR tn.nspname='qgis')
        ORDER BY sn.nspname,s.relname,con.conname""",
    'incoming_catalog_dependencies': """SELECT DISTINCT d.deptype,
        dep.type AS object_type,dep.schema AS object_schema,dep.identity AS object_identity,
        referenced.type AS target_type,referenced.identity AS target_identity
        FROM pg_depend d
        CROSS JOIN LATERAL pg_identify_object(d.classid,d.objid,d.objsubid) dep
        CROSS JOIN LATERAL pg_identify_object(d.refclassid,d.refobjid,d.refobjsubid) referenced
        WHERE referenced.schema='qgis' AND dep.schema IS DISTINCT FROM 'qgis'
        ORDER BY dep.type,dep.identity,referenced.identity""",
    'view_dependencies': """SELECT DISTINCT sn.nspname AS source_schema,s.relname AS source_name,
        tn.nspname AS target_schema,t.relname AS target_name
        FROM pg_depend d JOIN pg_rewrite rw ON rw.oid=d.objid
        JOIN pg_class s ON s.oid=rw.ev_class JOIN pg_namespace sn ON sn.oid=s.relnamespace
        JOIN pg_class t ON t.oid=d.refobjid JOIN pg_namespace tn ON tn.oid=t.relnamespace
        WHERE d.classid='pg_rewrite'::regclass AND d.refclassid='pg_class'::regclass
        AND s.oid<>t.oid AND (sn.nspname='qgis' OR tn.nspname='qgis')
        ORDER BY sn.nspname,s.relname,tn.nspname,t.relname""",
    'trigger_function_dependencies': """SELECT n.nspname AS schema,c.relname AS table,
        t.tgname AS name,t.tgenabled AS enabled,pn.nspname AS function_schema,p.proname AS function_name
        FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
        JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_proc p ON p.oid=t.tgfoid
        JOIN pg_namespace pn ON pn.oid=p.pronamespace WHERE NOT t.tgisinternal
        AND (n.nspname='qgis' OR pn.nspname='qgis') ORDER BY n.nspname,c.relname,t.tgname""",
    'role_database_search_paths': """SELECT s.setdatabase=0 AS all_databases,
        s.setrole=0 AS all_roles,s.setdatabase=(SELECT oid FROM pg_database WHERE datname=current_database()) AS current_database,
        s.setrole=(SELECT oid FROM pg_roles WHERE rolname=current_user) AS current_role,
        setting FROM pg_db_role_setting s CROSS JOIN LATERAL unnest(s.setconfig) setting
        WHERE setting LIKE 'search_path=%' ORDER BY 1,2,3,4,5""",
    'map_sources': """SELECT source_schema,source_table,count(*) AS configurations,
        count(*) FILTER (WHERE is_active AND map_enabled) AS active_maps
        FROM dashboard."Map_Layers" GROUP BY source_schema,source_table ORDER BY 1,2""",
    'extensions': """SELECT e.extname,n.nspname AS schema FROM pg_extension e
        JOIN pg_namespace n ON n.oid=e.extnamespace ORDER BY 1""",
    'live_usage_counts': """SELECT count(*) FILTER (WHERE pid<>pg_backend_pid()) AS other_connections,
        count(*) FILTER (WHERE pid<>pg_backend_pid() AND query ~* '\\mqgis\\M') AS visible_queries_mentioning_qgis,
        count(*) FILTER (WHERE pid<>pg_backend_pid() AND query='<insufficient privilege>') AS unreadable_queries
        FROM pg_stat_activity WHERE datid=(SELECT oid FROM pg_database WHERE datname=current_database())""",
    'live_qgis_locks': """SELECT l.mode,l.granted,count(*) AS count FROM pg_locks l
        JOIN pg_class c ON c.oid=l.relation JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='qgis' AND l.pid<>pg_backend_pid()
        AND l.database=(SELECT oid FROM pg_database WHERE datname=current_database()) GROUP BY 1,2""",
}


def scan_source():
    findings=[]
    for folder in ('core','services','moduly','scripts','tests','app','local_monitoring_agents','monitoring_agent'):
        for path in (ROOT/folder).rglob('*'):
            if path.suffix.lower() not in ('.py','.sql','.ps1','.php','.json','.js','.ts','.tsx','.bat'):
                continue
            if any(part in ('__pycache__','node_modules','.venv') for part in path.parts):
                continue
            source=path.read_text(encoding='utf-8-sig',errors='replace')
            for number,line in enumerate(source.splitlines(),1):
                if re.search(r'\bqgis\b',line,re.I):
                    findings.append({'file':path.relative_to(ROOT).as_posix(),'line':number,
                        'qualified_reference':bool(re.search(r'\bqgis["\s]*\.',line,re.I)),
                        'schema_setting_candidate':bool(re.search(r'schema|search_path',line,re.I))})
    return findings


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=OUT)
    output=parser.parse_args().output.resolve()
    if output.suffix!='.json' or not output.is_relative_to((ROOT/'artifacts').resolve()):
        raise RuntimeError('output_must_be_json_under_artifacts')
    if output.exists():
        raise RuntimeError('output_already_exists')
    env=RepositoryEnv(str(ROOT/'.env'))
    result={'captured_at':datetime.now(timezone.utc).isoformat(),'mode':'read_only',
        'source_references':scan_source(),'steps':{},'errors':[],
        'limits':['Catalog and text analysis cannot prove absence of arbitrary dynamic SQL.',
                  'External QGIS projects and remote clients are outside repository scope.',
                  'Live query/lock observations are instantaneous; pooled session search_path is not observable here.']}
    engine=create_engine(URL.create('postgresql+psycopg2',username=env['USER'],password=env['PASSWORD'],
        host=env['HOST'],port=int(env['PGPORT']),database=env['PGDATABASE']),
        connect_args={'connect_timeout':5,'options':'-c default_transaction_read_only=on'},echo=False,hide_parameters=True)
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            conn.exec_driver_sql("SET LOCAL statement_timeout='20s'")
            conn.exec_driver_sql("SET LOCAL lock_timeout='2s'")
            if conn.exec_driver_sql('SELECT current_database()').scalar_one()!=env['PGDATABASE']:
                raise RuntimeError('wrong_database')
            result['effective_search_path']=conn.exec_driver_sql('SHOW search_path').scalar_one()
            for key,sql in QUERIES.items():
                with conn.begin_nested():
                    result['steps'][key]=[dict(row) for row in conn.execute(text(sql)).mappings()]
            functions=conn.exec_driver_sql("""SELECT n.nspname AS schema,p.proname AS name,
                pg_get_function_identity_arguments(p.oid) AS arguments,p.prosrc AS body,p.proconfig
                FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
                WHERE n.nspname NOT LIKE 'pg_%' AND n.nspname<>'information_schema' AND p.prokind IN ('f','p')""", execution_options={'no_parameters':True}).mappings()
            refs=[];function_count=0
            for row in functions:
                function_count+=1
                body=re.sub(r'--[^\n]*','',re.sub(r'/\*.*?\*/','',row['body'],flags=re.S))
                paths=[v for v in row['proconfig'] or [] if v.startswith('search_path=')]
                if row['schema']=='qgis' or re.search(r'\bqgis\b',body,re.I) or any('qgis' in v for v in paths):
                    refs.append({'schema':row['schema'],'name':row['name'],'arguments':row['arguments'],
                        'text_mentions_qgis':bool(re.search(r'\bqgis\b',body,re.I)),'search_paths':paths})
            result['steps']['function_text_references']=refs;result['functions_scanned']=function_count
            tables=[r for r in result['steps']['relations'] if r['kind'] in ('r','p')]
            inventory=[]
            for table in tables:
                name=table['name'];entry={'table':name,'rls':table['rls']}
                entry['rows']=conn.exec_driver_sql('SELECT count(*) FROM '+ref('qgis',name)).scalar_one()
                entry['resolved_schema']=conn.execute(text("SELECT n.nspname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.oid=to_regclass(:name)"),{'name':qi(name)}).scalar_one_or_none()
                cols={}
                for schema in ('qgis','evidence'):
                    cols[schema]=[tuple(r) for r in conn.execute(text("SELECT a.attname,format_type(a.atttypid,a.atttypmod) FROM pg_attribute a WHERE a.attrelid=to_regclass(:name) AND a.attnum>0 AND NOT a.attisdropped ORDER BY a.attnum"),{'name':ref(schema,name)}).all()]
                entry['evidence_counterpart_exists']=bool(cols['evidence'])
                if cols['evidence']:
                    entry['evidence_rows']=conn.exec_driver_sql('SELECT count(*) FROM '+ref('evidence',name)).scalar_one()
                    common=sorted(set(cols['qgis']) & set(cols['evidence']))
                    fields=[c for c,t in common if not t.startswith(('geometry','geography'))]
                    entry['common_nonspatial_columns']=fields
                    entry['qgis_only_columns']=sorted(set(c for c,t in cols['qgis'])-set(c for c,t in cols['evidence']))
                    entry['evidence_only_columns']=sorted(set(c for c,t in cols['evidence'])-set(c for c,t in cols['qgis']))
                    if fields:
                        signatures=[]
                        for schema in ('qgis','evidence'):
                            sql='SELECT row_to_json(r)::text FROM (SELECT '+','.join(qi(c) for c in fields)+' FROM '+ref(schema,name)+') r'
                            signatures.append(Counter(hashlib.sha256(row[0].encode()).hexdigest() for row in conn.exec_driver_sql(sql)))
                        entry['common_nonspatial_multiset_matches']=signatures[0]==signatures[1]
                inventory.append(entry)
            result['steps']['table_inventory']=inventory
            counts=[]
            for fk in result['steps']['foreign_keys']:
                if fk['source_schema']=='qgis' or fk['target_schema']!='qgis':continue
                cols=fk['source_columns'];where=' AND '.join(qi(c)+' IS NOT NULL' for c in cols)
                sql='SELECT count(*) AS rows,count(*) FILTER (WHERE '+where+') AS referencing_rows FROM '+ref(fk['source_schema'],fk['source_table'])
                row=conn.exec_driver_sql(sql).mappings().one()
                counts.append({'constraint':fk['name'],'source_table':fk['source_table'],**dict(row)})
            result['steps']['incoming_fk_counts']=counts
            conn.rollback()
    finally:engine.dispose()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8') as stream:json.dump(result,stream,ensure_ascii=False,indent=2,default=str)
    print(json.dumps({'stage':'audit_complete','artifact':output.relative_to(ROOT).as_posix(),
        'step_counts':{k:len(v) for k,v in result['steps'].items()},'errors':result['errors']}))


if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'stage':'failed','type':type(exc).__name__,
            'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed'}))
        raise SystemExit(1)
