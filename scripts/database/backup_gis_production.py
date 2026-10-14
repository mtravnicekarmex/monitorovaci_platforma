"""Default read-only preflight; fresh private PGDATABASE backup after stop only.

No restore, process control, connection restrictions or client termination.
Owners/ACL/comments/sequences retained. Only USER/PASSWORD credentials used.
"""
import argparse
import base64
import importlib.util
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[2]


def recovery_helpers():
    spec = importlib.util.spec_from_file_location('recovery', Path(__file__).with_name('restore_in_place_geometry.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def backup_arguments(output):
    return ['--no-password','--format=custom','--compress=zstd:3',
            '--lock-wait-timeout=2s','--file',str(output)]


def protected_directory(path):
    script = """$ErrorActionPreference='Stop';
    $dir=Get-Item -LiteralPath $env:GIS_BACKUP_PRIVATE_DIR;
    if(-not $dir.PSIsContainer -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Invalid directory'};
    $acl=Get-Acl -LiteralPath $dir.FullName;
    if(-not $acl.AreAccessRulesProtected){throw 'Inherited private-directory ACL'};
    $allowed=@([Security.Principal.WindowsIdentity]::GetCurrent().User.Value,'S-1-5-18','S-1-5-32-544');
    foreach($rule in $acl.Access){
        if($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin $allowed){throw 'Unexpected directory access'}
    }; Write-Output 'PRIVATE_ACL_OK'"""
    result = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-EncodedCommand',
        base64.b64encode(script.encode('utf-16le')).decode('ascii')],
        env=dict(os.environ,GIS_BACKUP_PRIVATE_DIR=str(path)),capture_output=True,timeout=15)
    if result.returncode or result.stdout.decode(errors='replace').strip()!='PRIVATE_ACL_OK':
        raise RuntimeError('private_directory_acl_not_verified')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',nargs='?',default='preflight',choices=('preflight','backup'))
    parser.add_argument('--stop-evidence')
    parser.add_argument('--confirm')
    args=parser.parse_args()
    guard=recovery_helpers()
    env=RepositoryEnv(str(ROOT/'.env'))
    if args.action=='backup':
        guard.check(args.confirm=='BACKUP_PGDATABASE' and bool(args.stop_evidence),'backup_confirmation_and_stop_evidence_required')
        guard.validate_scheduler_stop(args.stop_evidence)
    directory=Path(os.environ['LOCALAPPDATA'])/'monitorovaci_platforma/recovery/gis_recovery_final_20261009'
    guard.check(not directory.resolve().is_relative_to(ROOT),'backup_directory_inside_repository')
    protected_directory(directory)
    clients=Path(os.environ['LOCALAPPDATA'])/'monitorovaci_platforma/tools/postgresql-18.2/client'
    for name in ('pg_dump.exe','pg_restore.exe'):
        guard.check((clients/name).is_file(),'portable_client_missing')
        version=subprocess.run([str(clients/name),'--version'],capture_output=True,timeout=10)
        guard.check(version.returncode==0 and b'18.2' in version.stdout,'unexpected_client_version')
    engine=create_engine(URL.create('postgresql+psycopg2',username=env['USER'],password=env['PASSWORD'],
        host=env['HOST'],port=int(env['PGPORT']),database=env['PGDATABASE']),
        connect_args={'connect_timeout':5,'options':'-c default_transaction_read_only=on'},echo=False,hide_parameters=True)
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql('SET TRANSACTION READ ONLY')
            conn.exec_driver_sql("SET LOCAL statement_timeout='10s'")
            guard.check(conn.exec_driver_sql('SELECT current_database()').scalar_one()==env['PGDATABASE'],'wrong_database')
            unread=conn.execute(text("SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE c.relkind IN ('r','p','m') AND n.nspname NOT LIKE 'pg_%' AND n.nspname<>'information_schema' AND NOT has_table_privilege(current_user,c.oid,'SELECT')")).scalar_one()
            guard.check(unread==0,'ordinary_role_cannot_read_all_dump_tables')
            conn.rollback()
    finally:
        engine.dispose()
    if args.action=='preflight':
        print(json.dumps({'stage':'backup_preflight_passed','database_read_only':True,
            'private_directory':str(directory),'owners_acl_sequences_retained':True,'backup_taken':False}))
        return
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')
    dump=directory/('production_before_gis_'+stamp+'.dump')
    manifest=dump.with_suffix('.manifest.json')
    guard.check(not dump.exists() and not manifest.exists(),'backup_files_already_exist')
    child={k:v for k,v in os.environ.items() if not k.upper().startswith('PG')}
    child.update(PGHOST=env['HOST'],PGPORT=env['PGPORT'],PGUSER=env['USER'],PGPASSWORD=env['PASSWORD'],
                 PGDATABASE=env['PGDATABASE'],PGCONNECT_TIMEOUT='10',PGAPPNAME='gis_readonly_backup',
                 PGOPTIONS='-c default_transaction_read_only=on')
    print(json.dumps({'stage':'dump_started','source_read_only':True}),flush=True)
    result=subprocess.run([str(clients/'pg_dump.exe'),*backup_arguments(dump)],env=child,capture_output=True,timeout=1800)
    guard.check(result.returncode==0,'dump_failed_details_suppressed')
    listing=subprocess.run([str(clients/'pg_restore.exe'),'--list',str(dump)],capture_output=True,timeout=30)
    guard.check(listing.returncode==0 and b'TABLE DATA' in listing.stdout,'dump_toc_invalid')
    # Decode every archive entry into the OS null sink, without any DB restore.
    verify=subprocess.run([str(clients/'pg_restore.exe'),'--file',os.devnull,str(dump)],capture_output=True,timeout=1800)
    guard.check(verify.returncode==0,'dump_full_decode_failed')
    guard.validate_scheduler_stop(args.stop_evidence)
    facts={'status':'verified','database':env['PGDATABASE'],'dump_file':str(dump),
           'connection_fingerprint':guard.connection_fingerprint(env),
           'size_bytes':dump.stat().st_size,'sha256':guard.file_hash(dump),
           'completed_at':datetime.now(timezone.utc).isoformat(),
           'owners_acl_comments_sequences_retained':True,'full_archive_decode_verified':True}
    with manifest.open('x',encoding='utf-8') as stream:
        json.dump(facts,stream,indent=2);stream.write('\n')
    print(json.dumps({'stage':'backup_verified','private_manifest':str(manifest),
                      'size_bytes':facts['size_bytes'],'sha256':facts['sha256']}))


if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(json.dumps({'stage':'failed','type':type(exc).__name__,
                          'code':str(exc) if isinstance(exc,RuntimeError) else 'details_suppressed'}))
        raise SystemExit(1)
