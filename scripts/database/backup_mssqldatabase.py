"""Back up the configured MSSQL database to both DBBACKUP destinations.

SQL Server writes a native COPY_ONLY backup with CHECKSUM to the UNC target;
this workstation copies the finished file to the local target and checks both
SHA-256 hashes. The default action is read-only preflight. No old backup is
rotated or deleted. RESTORE VERIFYONLY requires a separate privileged account.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import msvcrt
import os
import re
import shutil
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
CHILD = "mssqldatabase"
CONFIRM = "RUN_MSSQLDATABASE_BACKUP"


def _paths(env: RepositoryEnv) -> tuple[Path, Path]:
    local, remote = (Path(env[key]).expanduser().resolve(strict=False)
                     for key in ("DBBACKUP1", "DBBACKUP2"))
    if (not local.is_absolute() or not remote.is_absolute()
            or local.is_relative_to(ROOT) or remote.is_relative_to(ROOT)
            or local == remote or local.is_relative_to(remote) or remote.is_relative_to(local)
            or str(local).startswith("\\\\") or not str(remote).startswith("\\\\")):
        raise RuntimeError("invalid_backup_targets")
    return local / CHILD, remote / CHILD


def _sql_engine(env: RepositoryEnv):
    return create_engine(
        URL.create("mssql+pyodbc", username=env["USER"], password=env["PASSWORD"],
                   host=env["HOST"], port=int(env["MSPORT"]), database=env["MSDATABASE"],
                   query={"driver": "ODBC Driver 18 for SQL Server", "Encrypt": "no"}),
        connect_args={"timeout": 5}, hide_parameters=True,
    )


def _source(env: RepositoryEnv) -> dict:
    engine = _sql_engine(env)
    try:
        with engine.connect() as conn:
            conn.connection.driver_connection.timeout = 20
            row = conn.exec_driver_sql("""
                SELECT DB_NAME() AS database_name,
                       CONVERT(varchar(128), SERVERPROPERTY('MachineName')) AS machine,
                       HAS_PERMS_BY_NAME(DB_NAME(), 'DATABASE', 'BACKUP DATABASE') AS can_backup,
                       (SELECT COUNT(*) FROM sys.objects o JOIN sys.schemas s
                        ON s.schema_id=o.schema_id WHERE o.is_ms_shipped=0
                        AND o.type IN ('U','V','P','FN','IF','TF','TR')
                        AND s.name <> 'dbo') AS other_schema_objects
            """).mappings().one()
            try:
                services = conn.exec_driver_sql("""
                    SELECT service_account FROM sys.dm_server_services
                    WHERE servicename LIKE 'SQL Server (%'
                """).scalars().all()
            except Exception as error:
                raise RuntimeError("sql_service_identity_unavailable") from error
            conn.rollback()
    finally:
        engine.dispose()
    if row["database_name"] != env["MSDATABASE"]:
        raise RuntimeError("wrong_database")
    if row["can_backup"] != 1:
        raise RuntimeError("backup_permission_missing")
    if row["other_schema_objects"]:
        raise RuntimeError("unexpected_non_dbo_objects")
    if len(services) != 1 or not services[0].upper().startswith("NT SERVICE\\"):
        raise RuntimeError("unexpected_sql_service_identity")
    machine = row["machine"]
    if not machine or not re.fullmatch(r"[A-Za-z0-9-]{1,15}", machine):
        raise RuntimeError("invalid_sql_server_machine")
    if machine.casefold() == os.environ.get("COMPUTERNAME", "").casefold():
        raise RuntimeError("sql_server_not_remote")
    return {"server_machine": machine}


_ACL_SCRIPT = r"""
$ErrorActionPreference='Stop'
$dirPath=$env:MSSQL_BACKUP_DIR
$rootPath=$env:MSSQL_BACKUP_PROJECT_ROOT
$sqlMachine=$env:MSSQL_BACKUP_SERVER_MACHINE
$isUnc=$env:MSSQL_BACKUP_IS_UNC -eq '1'
$mode=$env:MSSQL_BACKUP_ACL_MODE
$dir=Get-Item -LiteralPath $dirPath
if (-not $dir.PSIsContainer -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'invalid_directory' }
$owner=(Get-Acl -LiteralPath $rootPath).GetOwner([Security.Principal.SecurityIdentifier])
$sids=@($owner,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'),[Security.Principal.SecurityIdentifier]::new('S-1-5-32-544'))
if ($isUnc) {
    $cs=Get-CimInstance Win32_ComputerSystem
    if (-not $cs.PartOfDomain) { throw 'domain_required' }
    $sids+= [Security.Principal.NTAccount]::new($cs.Domain,($cs.Name+'$')).Translate([Security.Principal.SecurityIdentifier])
    $sids+= [Security.Principal.NTAccount]::new($cs.Domain,($sqlMachine+'$')).Translate([Security.Principal.SecurityIdentifier])
}
if ($mode -eq 'prepare') {
    $acl=Get-Acl -LiteralPath $dirPath
    $acl.SetAccessRuleProtection($true,$false)
    foreach ($sid in $sids) {
        $rule=[Security.AccessControl.FileSystemAccessRule]::new(
            $sid,[Security.AccessControl.FileSystemRights]::Modify,
            ([Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'),
            [Security.AccessControl.PropagationFlags]::None,
            [Security.AccessControl.AccessControlType]::Allow)
        $acl.AddAccessRule($rule)
    }
    Set-Acl -LiteralPath $dirPath -AclObject $acl
}
$actual=Get-Acl -LiteralPath $dirPath
if (-not $actual.AreAccessRulesProtected) { throw 'inherited_acl' }
$allowed=@($sids | ForEach-Object { $_.Value })
$present=@()
foreach ($rule in $actual.Access) {
    if ($rule.AccessControlType -eq 'Allow') {
        $sid=$rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        if ($sid -notin $allowed) { throw 'unexpected_allow_rule' }
        $present+= $sid
    }
}
foreach ($sid in $allowed) {
    if ($sid -notin $present) { throw 'missing_allow_rule' }
}
'ACL_OK'
"""


def _acl(path: Path, machine: str, *, prepare: bool) -> None:
    run = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand",
         base64.b64encode(_ACL_SCRIPT.encode("utf-16le")).decode("ascii")],
        env=dict(os.environ, MSSQL_BACKUP_DIR=str(path),
                 MSSQL_BACKUP_PROJECT_ROOT=str(ROOT),
                 MSSQL_BACKUP_SERVER_MACHINE=machine,
                 MSSQL_BACKUP_IS_UNC="1" if str(path).startswith("\\\\") else "0",
                 MSSQL_BACKUP_ACL_MODE="prepare" if prepare else "check"),
        capture_output=True, timeout=20,
    )
    if run.returncode or run.stdout.decode(errors="replace").strip() != "ACL_OK":
        raise RuntimeError("backup_directory_acl_failed")


def _prepare(path: Path, machine: str) -> None:
    if not path.parent.is_dir() or path.parent.is_symlink() or path.parent.is_junction():
        raise RuntimeError("backup_parent_unavailable")
    if path.exists():
        if not path.is_dir() or path.is_symlink() or path.is_junction():
            raise RuntimeError("backup_private_directory_invalid")
        _acl(path, machine, prepare=False)  # Never modify an existing directory.
    else:
        path.mkdir()
        _acl(path, machine, prepare=True)


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_finished_backup(path: Path) -> tuple[int, str]:
    """Allow a brief SMB visibility delay after SQL Server closes the backup."""
    last_error: Exception | None = None
    for attempt in range(6):
        try:
            if not path.is_file():
                raise FileNotFoundError("server_backup_file_not_visible")
            size = path.stat().st_size
            if size <= 0:
                raise RuntimeError("server_backup_file_empty")
            return size, _hash(path)
        except (OSError, RuntimeError) as error:
            last_error = error
            if attempt < 5:
                time.sleep(1)
    assert last_error is not None
    raise last_error


def _write_json(path: Path, facts: dict) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(facts, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def _write_failure_status(path: Path, phase: str, error: Exception) -> None:
    """Leave a bounded, path-free diagnostic for an unattended SYSTEM run."""
    code = str(error) if isinstance(error, RuntimeError) else "details_suppressed"
    if not re.fullmatch(r"[a-z0-9_]+", code):
        code = "details_suppressed"
    try:
        _write_json(path, {
            "status": "failed", "phase": phase, "code": code,
            "error_type": type(error).__name__,
            "errno": getattr(error, "errno", None),
            "winerror": getattr(error, "winerror", None),
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        })
    except OSError:
        pass


def _write_probe(path: Path) -> None:
    probe = path / (".write_probe_" + uuid.uuid4().hex)
    try:
        with probe.open("xb") as stream:
            stream.write(b"mssql backup preflight\n")
        if probe.read_bytes() != b"mssql backup preflight\n":
            raise RuntimeError("backup_target_write_failed")
    except OSError as error:
        raise RuntimeError("backup_target_write_failed") from error
    finally:
        if probe.exists():
            probe.unlink()


def _backup_to_unc(env: RepositoryEnv, path: Path) -> dict:
    engine = _sql_engine(env)
    try:
        raw = engine.raw_connection()
        try:
            raw.driver_connection.autocommit = True
            raw.driver_connection.timeout = 3600
            cursor = raw.cursor()
            cursor.execute("SELECT DB_NAME()")
            if cursor.fetchone()[0] != env["MSDATABASE"]:
                raise RuntimeError("wrong_database")
            db_literal = "[" + env["MSDATABASE"].replace("]", "]]" ) + "]"
            cursor.execute(
                f"DECLARE @target nvarchar(4000) = ?; "
                f"BACKUP DATABASE {db_literal} TO DISK = @target "
                "WITH COPY_ONLY, CHECKSUM, COMPRESSION, INIT, STATS = 10;",
                str(path),
            )
            while cursor.nextset():
                pass
            cursor.execute("""
                SELECT TOP (1) bs.backup_set_id, bs.backup_finish_date,
                       bs.is_copy_only, bs.has_backup_checksums, bs.is_damaged,
                       bmf.device_type, bs.position
                FROM msdb.dbo.backupset bs
                JOIN msdb.dbo.backupmediafamily bmf ON bmf.media_set_id=bs.media_set_id
                WHERE bs.database_name=? AND bs.type='D' AND bmf.physical_device_name=?
                ORDER BY bs.backup_finish_date DESC
            """, env["MSDATABASE"], str(path))
            row = cursor.fetchone()
            if (row is None or row[2] != 1 or row[3] != 1 or row[4] != 0
                    or row[5] != 2 or row[6] != 1):
                raise RuntimeError("backup_catalog_verification_failed")
            return {"backup_set_id": row[0], "backup_finished": row[1].isoformat()}
        finally:
            raw.close()
    finally:
        engine.dispose()


def _run(env: RepositoryEnv, local: Path, remote: Path, machine: str) -> dict:
    _acl(local, machine, prepare=False)
    _acl(remote, machine, prepare=False)
    _write_probe(local)
    _write_probe(remote)
    lock_path = local / "backup.lock"
    with lock_path.open("a+b") as lock:
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise RuntimeError("backup_already_running") from exc
        try:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
            stem = f"weekly_{stamp}_{uuid.uuid4().hex[:8]}"
            status_path = local / (stem + ".status.json")
            remote_archive = remote / (stem + ".bak")
            local_partial = local / (stem + ".partial")
            local_archive = local / remote_archive.name
            local_manifest = local / (stem + ".manifest.json")
            remote_manifest = remote / local_manifest.name
            phase = "name_collision_check"
            try:
                if any(path.exists() for path in (remote_archive, local_partial, local_archive,
                                                   local_manifest, remote_manifest, status_path)):
                    raise RuntimeError("backup_name_collision")
                phase = "sql_backup"
                sql = _backup_to_unc(env, remote_archive)
                phase = "remote_file_read"
                source_size, source_hash = _read_finished_backup(remote_archive)
                phase = "local_copy"
                shutil.copyfile(remote_archive, local_partial)
                phase = "local_hash"
                if _hash(local_partial) != source_hash or local_partial.stat().st_size != source_size:
                    raise RuntimeError("backup_copy_hash_mismatch")
                os.replace(local_partial, local_archive)
                facts = {
                    "status": "dual_hash_verified", "database": env["MSDATABASE"],
                    "scope": "full SQL Server database; all dbo objects and data; no server-level logins or jobs",
                    "captured_at_utc": stamp, "backup_finished_server_time": sql["backup_finished"],
                    "backup_set_id": sql["backup_set_id"], "file": remote_archive.name,
                    "size_bytes": source_size, "sha256": source_hash,
                    "sql_backup_checksum": True, "copy_only": True, "copies_verified": 2,
                    "restore_verifyonly_tested": False, "actual_restore_tested": False,
                }
                phase = "remote_manifest"
                _write_json(remote_manifest, facts)
                phase = "local_manifest"
                _write_json(local_manifest, facts)
                return {"status": facts["status"], "copies_verified": 2,
                        "size_bytes": facts["size_bytes"],
                        "backup_set_id": facts["backup_set_id"],
                        "restore_verifyonly_tested": False}
            except Exception as error:
                _write_failure_status(status_path, phase, error)
                raise
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="preflight", choices=("preflight", "prepare", "run"))
    parser.add_argument("--confirm")
    args = parser.parse_args()
    env = RepositoryEnv(str(ROOT / ".env"))
    local, remote = _paths(env)
    source = _source(env)
    if args.action == "prepare":
        _prepare(local, source["server_machine"])
        _prepare(remote, source["server_machine"])
        print(json.dumps({"status": "prepared", "local_ready": True, "remote_ready": True,
                          "backup_taken": False}))
        return
    if args.action == "run" and args.confirm != CONFIRM:
        raise RuntimeError("backup_confirmation_required")
    if not local.is_dir() or not remote.is_dir():
        raise RuntimeError("backup_private_directory_missing")
    _acl(local, source["server_machine"], prepare=False)
    _acl(remote, source["server_machine"], prepare=False)
    if args.action == "preflight":
        print(json.dumps({"status": "ready", "backup_taken": False,
                          "scope": "full_mssqldatabase_dbo", "copies_planned": 2,
                          "restore_verifyonly_available": False}))
        return
    print(json.dumps(_run(env, local, remote, source["server_machine"])), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        code = str(error) if isinstance(error, RuntimeError) else "details_suppressed"
        if not re.fullmatch(r"[a-z0-9_]+", code):
            code = "details_suppressed"
        print(json.dumps({"status": "failed", "code": code,
                          "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1)
