"""Prepare a protected live dump and an isolated rehearsal DB; never change sources."""
import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from psycopg2 import sql
from sqlalchemy import URL, create_engine, text

ROOT=Path(__file__).resolve().parents[2]
TARGET='gis_rehearsal_20261008'
env=RepositoryEnv(str(ROOT/'.env'))

def report(stage, **fields):
 print(json.dumps({'stage':stage,**fields}),flush=True)

def url(database):
 return URL.create('postgresql+psycopg2',username=env['USER'],password=env['PASSWORD'],host=env['HOST'],port=int(env['PGPORT']),database=database)

def native_environment(database):
 child={k:v for k,v in os.environ.items() if not k.upper().startswith('PG')}
 child.update(PGHOST=env['HOST'],PGPORT=env['PGPORT'],PGUSER=env['USER'],PGPASSWORD=env['PASSWORD'],PGDATABASE=database,PGCONNECT_TIMEOUT='10')
 return child

def native(executable,args,database,timeout):
 completed=subprocess.run([str(executable),*args],env=native_environment(database),capture_output=True,timeout=timeout)
 if completed.returncode:
  # Do not expose native stderr: it can contain DB identity or operational values.
  raise RuntimeError('native_command_failed:'+executable.name+':'+str(completed.returncode))
 return completed.stdout

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('action',choices=('prepare','restore'))
 parser.add_argument('--client-dir',type=Path,required=True)
 parser.add_argument('--private-dir',type=Path,required=True)
 args=parser.parse_args()
 if TARGET in (env['PGDATABASE'],env['PGREPAIRDB']):
  raise RuntimeError('target_conflicts_with_source')
 for name in ('pg_dump.exe','pg_restore.exe'):
  path=args.client_dir/name
  if not path.is_file(): raise RuntimeError('client_tool_missing')
  if b'18.2' not in native(path,['--version'],env['PGDATABASE'],10):
   raise RuntimeError('unexpected_client_version')
 if not args.private_dir.is_dir(): raise RuntimeError('protected_directory_missing')
 # Data must be external to the repository; caller sets Windows ACL before this script.
 if args.private_dir.resolve().is_relative_to(ROOT):
  raise RuntimeError('private_data_directory_inside_repository')
 manifest=args.private_dir/'manifest.json'
 archive=args.private_dir/'current.dump'
 engine=create_engine(url(env['PGDATABASE']),connect_args={'connect_timeout':5},echo=False)
 try:
  with engine.connect() as conn:
   conn.exec_driver_sql('SET TRANSACTION READ ONLY')
   source=dict(conn.execute(text("SELECT current_database()=:expected AS expected_database,current_setting('search_path') AS search_path,current_schemas(false) AS resolved_search_path,pg_encoding_to_char(encoding) AS encoding,datcollate,datctype,datlocprovider,datlocale,daticurules FROM pg_database WHERE datname=current_database()"),{'expected':env['PGDATABASE']}).mappings().one())
   exists=conn.execute(text('SELECT EXISTS(SELECT 1 FROM pg_database WHERE datname=:target)'),{'target':TARGET}).scalar_one()
   conn.rollback()
  if not source['expected_database']: raise RuntimeError('source_identity_mismatch')
  if args.action=='prepare':
   if exists or archive.exists() or manifest.exists():
    raise RuntimeError('existing_target_or_dump_requires_inspection')
   report('dump_started',format='custom',source_read_only=True)
   native(args.client_dir/'pg_dump.exe',['--format=custom','--compress=zstd:3','--lock-wait-timeout=5s','--no-owner','--no-acl','--no-comments','--file',str(archive)],env['PGDATABASE'],1800)
   content=native(args.client_dir/'pg_restore.exe',['--list',str(archive)],env['PGDATABASE'],30)
   # Preserve private TOC, filtering only extension/schema supplied by admin bootstrap.
   lines=content.decode('utf-8').splitlines()
   kept=[];omitted=0
   for line in lines:
    if not line.startswith(';') and (' SCHEMA - postgis ' in line or ' EXTENSION - postgis ' in line):
     omitted+=1
    else: kept.append(line)
   if omitted!=2: raise RuntimeError('unexpected_postgis_toc_entries')
   (args.private_dir/'restore.list').write_text('\n'.join(kept)+'\n',encoding='utf-8')
   digest=hashlib.sha256()
   with archive.open('rb') as stream:
    for block in iter(lambda:stream.read(1024*1024),b''): digest.update(block)
   report('dump_verified',bytes=archive.stat().st_size,sha256=digest.hexdigest(),toc_entries=len([l for l in lines if l and not l.startswith(';')]))
   provider={'c':'libc','i':'icu','b':'builtin'}[source['datlocprovider']]
   command=sql.SQL('CREATE DATABASE {} TEMPLATE template0 ENCODING {} LC_COLLATE {} LC_CTYPE {} LOCALE_PROVIDER {}').format(sql.Identifier(TARGET),sql.Literal(source['encoding']),sql.Literal(source['datcollate']),sql.Literal(source['datctype']),sql.Literal(provider))
   if provider=='icu':
    command+=sql.SQL(' ICU_LOCALE {}').format(sql.Literal(source['datlocale']))
    if source['daticurules']:
     command+=sql.SQL(' ICU_RULES {}').format(sql.Literal(source['daticurules']))
   elif provider=='builtin':
    command+=sql.SQL(' BUILTIN_LOCALE {}').format(sql.Literal(source['datlocale']))
   with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as conn:
    conn.connection.driver_connection.cursor().execute(command)
    conn.connection.driver_connection.cursor().execute(sql.SQL('REVOKE CONNECT,TEMPORARY ON DATABASE {} FROM PUBLIC').format(sql.Identifier(TARGET)))
    conn.connection.driver_connection.cursor().execute(sql.SQL('ALTER DATABASE {} SET search_path TO {}').format(sql.Identifier(TARGET),sql.SQL(', ').join(sql.Identifier(name) for name in source['resolved_search_path'])))
   facts={'created_at':datetime.now(timezone.utc).isoformat(),'target':TARGET,'dump_sha256':digest.hexdigest(),'dump_bytes':archive.stat().st_size,'state':'awaiting_admin_postgis_bootstrap','ownership_acl_policy':'restored objects owned by rehearsal role; source ACL omitted'}
   manifest.write_text(json.dumps(facts,indent=2)+'\n',encoding='utf-8')
   report('target_created',target=TARGET,public_connect=False,restore_pending=True)
  else:
   if not exists or not manifest.is_file(): raise RuntimeError('prepared_target_missing')
   facts=json.loads(manifest.read_text(encoding='utf-8'))
   if facts.get('target')!=TARGET or facts.get('state')!='awaiting_admin_postgis_bootstrap':
    raise RuntimeError('unexpected_manifest_state')
   digest=hashlib.sha256()
   with archive.open('rb') as stream:
    for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
   if digest.hexdigest()!=facts['dump_sha256']: raise RuntimeError('dump_fingerprint_mismatch')
   target_engine=create_engine(url(TARGET),connect_args={'connect_timeout':5},echo=False)
   try:
    with target_engine.connect() as conn:
     conn.exec_driver_sql('SET TRANSACTION READ ONLY')
     extension=dict(conn.execute(text("SELECT n.nspname AS schema,e.extversion AS version FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace WHERE e.extname='postgis'")).mappings().one())
     app_objects=conn.execute(text("SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('dashboard','dbo','evidence','monitoring','mssql','qgis','revize','web_search') AND c.relkind IN ('r','p','v','m','f')")).scalar_one()
     usage=conn.execute(text("SELECT has_schema_privilege('postgis','USAGE')")).scalar_one()
     conn.rollback()
    if extension!={'schema':'postgis','version':'3.6.1'} or app_objects or not usage:
     raise RuntimeError('target_bootstrap_or_empty_state_mismatch')
    # Also covers a previously prepared target made before search_path copying was added.
    with target_engine.connect().execution_options(isolation_level='AUTOCOMMIT') as conn:
     conn.connection.driver_connection.cursor().execute(sql.SQL('ALTER DATABASE {} SET search_path TO {}').format(sql.Identifier(TARGET),sql.SQL(', ').join(sql.Identifier(name) for name in source['resolved_search_path'])))
    report('restore_started',target=TARGET)
    native(args.client_dir/'pg_restore.exe',['--exit-on-error','--single-transaction','--no-owner','--no-acl','--use-list',str(args.private_dir/'restore.list'),'--dbname',TARGET,str(archive)],TARGET,1800)
    with target_engine.connect() as conn:
     conn.exec_driver_sql('SET TRANSACTION READ ONLY')
     counts=[dict(r) for r in conn.execute(text("SELECT n.nspname AS schema,count(*) AS relations FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('dashboard','dbo','evidence','monitoring','mssql','qgis','revize','web_search') AND c.relkind IN ('r','p','v','m','f') GROUP BY n.nspname ORDER BY n.nspname")).mappings()]
     conn.rollback()
    facts.update(state='restored_pending_full_verification',restored_at=datetime.now(timezone.utc).isoformat(),relations=counts)
    manifest.write_text(json.dumps(facts,indent=2)+'\n',encoding='utf-8')
    report('restore_completed',target=TARGET,relations=counts,full_verification_pending=True)
   finally:target_engine.dispose()
 finally:engine.dispose()

if __name__=='__main__':
 try:main()
 except Exception as exc:
  report('failed',error_type=type(exc).__name__,code=str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed')
  raise SystemExit(1)
