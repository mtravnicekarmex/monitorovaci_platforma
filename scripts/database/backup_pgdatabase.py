"""Online, full logical backup of PGDATABASE to both configured destinations.

The default action is read-only preflight. The scheduled task uses ``run``.
No backup is rotated or deleted by this program.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import msvcrt
import os
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text

from backup_gis_production import backup_arguments


ROOT = Path(__file__).resolve().parents[2]
CONFIRMATION = "RUN_PGDATABASE_BACKUP"
CHILD_DIRECTORY = "pgdatabase"


def _is_unc(path: Path) -> bool:
    return str(path).startswith("\\\\")


def _target_paths(env: RepositoryEnv) -> tuple[Path, Path]:
    parents = [Path(env[key]).expanduser().resolve(strict=False) for key in ("DBBACKUP1", "DBBACKUP2")]
    if any(not path.is_absolute() or path.is_relative_to(ROOT) for path in parents):
        raise RuntimeError("invalid_backup_parent")
    if parents[0] == parents[1] or parents[0].is_relative_to(parents[1]) or parents[1].is_relative_to(parents[0]):
        raise RuntimeError("backup_targets_not_distinct")
    return parents[0] / CHILD_DIRECTORY, parents[1] / CHILD_DIRECTORY


def _prepare_private_directory(path: Path) -> None:
    if not path.parent.is_dir() or path.parent.is_symlink() or path.parent.is_junction():
        raise RuntimeError("backup_parent_unavailable")
    if path.exists():
        if not path.is_dir() or path.is_symlink() or path.is_junction():
            raise RuntimeError("backup_private_directory_invalid")
        if _is_unc(path):
            _grant_unc_machine_access(path)
        _protected_directory(path)
        return
    path.mkdir()
    script = r"""
$ErrorActionPreference='Stop'
$dir=Get-Item -LiteralPath $env:PG_BACKUP_PRIVATE_DIR
if (-not $dir.PSIsContainer -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Invalid directory' }
$a=Get-Acl -LiteralPath $env:PG_BACKUP_PRIVATE_DIR
$a.SetAccessRuleProtection($true,$false)
$owner=(Get-Acl -LiteralPath $env:PG_BACKUP_PROJECT_ROOT).GetOwner([Security.Principal.SecurityIdentifier])
foreach ($sid in @($owner,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'),[Security.Principal.SecurityIdentifier]::new('S-1-5-32-544'))) {
    $rule=[Security.AccessControl.FileSystemAccessRule]::new(
        $sid,[Security.AccessControl.FileSystemRights]::FullControl,
        ([Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'),
        [Security.AccessControl.PropagationFlags]::None,
        [Security.AccessControl.AccessControlType]::Allow)
    $a.AddAccessRule($rule)
}
if ($env:PG_BACKUP_UNC -eq '1') {
    $cs=Get-CimInstance Win32_ComputerSystem
    if (-not $cs.PartOfDomain) { throw 'Domain machine account required' }
    $machine=[Security.Principal.NTAccount]::new($cs.Domain,($cs.Name+'$')).Translate([Security.Principal.SecurityIdentifier])
    $rule=[Security.AccessControl.FileSystemAccessRule]::new(
        $machine,[Security.AccessControl.FileSystemRights]::Modify,
        ([Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'),
        [Security.AccessControl.PropagationFlags]::None,
        [Security.AccessControl.AccessControlType]::Allow)
    $a.AddAccessRule($rule)
}
Set-Acl -LiteralPath $env:PG_BACKUP_PRIVATE_DIR -AclObject $a
"""
    check = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand",
         base64.b64encode(script.encode("utf-16le")).decode("ascii")],
        env=dict(os.environ, PG_BACKUP_PRIVATE_DIR=str(path), PG_BACKUP_PROJECT_ROOT=str(ROOT),
                 PG_BACKUP_UNC="1" if _is_unc(path) else "0"),
        capture_output=True, timeout=15,
    )
    if check.returncode:
        raise RuntimeError("backup_directory_acl_setup_failed")
    _protected_directory(path)


def _grant_unc_machine_access(path: Path) -> None:
    """Add only this workstation's domain computer to our private UNC child."""
    script = r"""
$ErrorActionPreference='Stop'
$a=Get-Acl -LiteralPath $env:PG_BACKUP_PRIVATE_DIR
if (-not $a.AreAccessRulesProtected) { throw 'Inherited backup ACL' }
$owner=(Get-Acl -LiteralPath $env:PG_BACKUP_PROJECT_ROOT).GetOwner([Security.Principal.SecurityIdentifier]).Value
$cs=Get-CimInstance Win32_ComputerSystem
if (-not $cs.PartOfDomain) { throw 'Domain machine account required' }
$machine=[Security.Principal.NTAccount]::new($cs.Domain,($cs.Name+'$')).Translate([Security.Principal.SecurityIdentifier])
$allowed=@($owner,'S-1-5-18','S-1-5-32-544',$machine.Value)
foreach ($item in $a.Access) {
    if ($item.AccessControlType -eq 'Allow' -and
        $item.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -notin $allowed) {
        throw 'Unexpected backup-directory access'
    }
}
$present=@($a.Access | Where-Object {
    $_.AccessControlType -eq 'Allow' -and
    $_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $machine.Value
}).Count -gt 0
if (-not $present) {
    $rule=[Security.AccessControl.FileSystemAccessRule]::new(
        $machine,[Security.AccessControl.FileSystemRights]::Modify,
        ([Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'),
        [Security.AccessControl.PropagationFlags]::None,
        [Security.AccessControl.AccessControlType]::Allow)
    $a.AddAccessRule($rule)
    Set-Acl -LiteralPath $env:PG_BACKUP_PRIVATE_DIR -AclObject $a
}
"""
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand",
         base64.b64encode(script.encode("utf-16le")).decode("ascii")],
        env=dict(os.environ, PG_BACKUP_PRIVATE_DIR=str(path), PG_BACKUP_PROJECT_ROOT=str(ROOT)),
        capture_output=True, timeout=15,
    )
    if result.returncode:
        raise RuntimeError("unc_machine_acl_setup_failed")


def _protected_directory(path: Path) -> None:
    # The scheduled task runs as SYSTEM; allow only SYSTEM, Administrators and
    # the project owner's SID. No ACL or path detail enters logs on failure.
    script = r"""
$ErrorActionPreference='Stop'
$dir=Get-Item -LiteralPath $env:PG_BACKUP_PRIVATE_DIR
$project=Get-Item -LiteralPath $env:PG_BACKUP_PROJECT_ROOT
if (-not $dir.PSIsContainer -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Invalid directory' }
$acl=Get-Acl -LiteralPath $dir.FullName
if (-not $acl.AreAccessRulesProtected) { throw 'Inherited backup ACL' }
$projectOwner=(Get-Acl -LiteralPath $project.FullName).GetOwner([Security.Principal.SecurityIdentifier]).Value
$allowed=@($projectOwner,'S-1-5-18','S-1-5-32-544')
if ($env:PG_BACKUP_UNC -eq '1') {
    $cs=Get-CimInstance Win32_ComputerSystem
    if (-not $cs.PartOfDomain) { throw 'Domain machine account required' }
    $machine=[Security.Principal.NTAccount]::new($cs.Domain,($cs.Name+'$')).Translate([Security.Principal.SecurityIdentifier]).Value
    $allowed+= $machine
}
$actual=@()
foreach ($rule in $acl.Access) {
    if ($rule.AccessControlType -eq 'Allow') {
        $sid=$rule.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value
        if ($sid -notin $allowed) { throw 'Unexpected backup-directory access' }
        $actual+= $sid
    }
}
if ($env:PG_BACKUP_UNC -eq '1' -and $machine -notin $actual) { throw 'Missing machine account access' }
Write-Output 'PRIVATE_ACL_OK'
"""
    child_env = dict(
        os.environ,
        PG_BACKUP_PRIVATE_DIR=str(path),
        PG_BACKUP_PROJECT_ROOT=str(ROOT),
        PG_BACKUP_UNC="1" if _is_unc(path) else "0",
    )
    check = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-EncodedCommand",
         base64.b64encode(script.encode("utf-16le")).decode("ascii")],
        env=child_env,
        capture_output=True,
        timeout=15,
    )
    if check.returncode or check.stdout.decode(errors="replace").strip() != "PRIVATE_ACL_OK":
        raise RuntimeError("private_backup_directory_acl_not_verified")


def _file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_manifest(path: Path, facts: dict) -> None:
    temporary = path.with_name(path.name + ".partial")
    if temporary.exists():
        raise RuntimeError("manifest_partial_exists")
    with temporary.open("x", encoding="utf-8") as stream:
        json.dump(facts, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    os.replace(temporary, path)


def _record_run_status(directory: Path, *, status: str, code: str) -> None:
    """Leave a sanitized result where an unattended SYSTEM run can be inspected."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    result = directory / f"run_status_{stamp}.json"
    with result.open("x", encoding="utf-8") as stream:
        json.dump({"status": status, "code": code, "captured_at_utc": stamp}, stream)
        stream.write("\n")


def _safe_error_code(error: Exception) -> str:
    code = str(error) if isinstance(error, RuntimeError) else "details_suppressed"
    return code if code and all(char.isascii() and (char.islower() or char.isdigit() or char == "_")
                                for char in code) else "details_suppressed"


def _check_secondary_write(path: Path) -> None:
    if not path.is_dir():
        raise RuntimeError("secondary_unavailable")
    _protected_directory(path)
    probe = path / f".write_probe_{uuid.uuid4().hex}"
    try:
        with probe.open("xb") as stream:
            stream.write(b"backup write precheck\n")
        if probe.read_bytes() != b"backup write precheck\n":
            raise RuntimeError("secondary_write_precheck_failed")
    except OSError as error:
        raise RuntimeError("secondary_write_precheck_failed") from error
    finally:
        if probe.exists():
            probe.unlink()


def _check_source(env: RepositoryEnv) -> None:
    engine = create_engine(
        URL.create(
            "postgresql+psycopg2",
            username=env["USER"],
            password=env["PASSWORD"],
            host=env["HOST"],
            port=int(env["PGPORT"]),
            database=env["PGDATABASE"],
        ),
        connect_args={
            "connect_timeout": 5,
            "options": "-c default_transaction_read_only=on",
        },
        echo=False,
        hide_parameters=True,
    )
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")
            connection.exec_driver_sql("SET LOCAL statement_timeout='10s'")
            if connection.exec_driver_sql("SELECT current_database()").scalar_one() != env["PGDATABASE"]:
                raise RuntimeError("wrong_database")
            unreadable = connection.execute(text("""
                SELECT count(*) FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE c.relkind IN ('r', 'p', 'm')
                  AND n.nspname NOT LIKE 'pg_%'
                  AND n.nspname <> 'information_schema'
                  AND NOT has_table_privilege(current_user, c.oid, 'SELECT')
            """)).scalar_one()
            if unreadable:
                raise RuntimeError("dump_role_cannot_read_all_local_tables")
            connection.rollback()
    finally:
        engine.dispose()


def _verify_clients(client_dir: Path) -> None:
    for name in ("pg_dump.exe", "pg_restore.exe"):
        executable = client_dir / name
        if not executable.is_file():
            raise RuntimeError("postgres_client_missing")
        result = subprocess.run([str(executable), "--version"], capture_output=True, timeout=10)
        if result.returncode or b"18.2" not in result.stdout:
            raise RuntimeError("unexpected_postgres_client_version")


def _locked_run(args: argparse.Namespace, env: RepositoryEnv) -> dict:
    lock_path = args.backup_dir / "backup.lock"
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
            _check_secondary_write(args.backup_dir2)
            return _create_backup(args, env)
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def _create_backup(args: argparse.Namespace, env: RepositoryEnv) -> dict:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    stem = f"{args.purpose}_{stamp}"
    archive = args.backup_dir / f"{stem}.dump"
    partial = args.backup_dir / f"{stem}.partial"
    manifest = args.backup_dir / f"{stem}.manifest.json"
    if any(path.exists() for path in (archive, partial, manifest)):
        raise RuntimeError("backup_name_collision")

    child_env = {key: value for key, value in os.environ.items() if not key.upper().startswith("PG")}
    child_env.update(
        PGHOST=env["HOST"],
        PGPORT=env["PGPORT"],
        PGUSER=env["USER"],
        PGPASSWORD=env["PASSWORD"],
        PGDATABASE=env["PGDATABASE"],
        PGCONNECT_TIMEOUT="10",
        PGAPPNAME="pgdatabase_logical_backup",
        PGOPTIONS="-c default_transaction_read_only=on",
    )
    try:
        dumped = subprocess.run(
            [str(args.client_dir / "pg_dump.exe"), *backup_arguments(partial)],
            env=child_env,
            capture_output=True,
            timeout=3600,
        )
        if dumped.returncode:
            raise RuntimeError("pg_dump_failed_details_suppressed")
        toc = subprocess.run(
            [str(args.client_dir / "pg_restore.exe"), "--list", str(partial)],
            capture_output=True,
            timeout=60,
        )
        if toc.returncode or b"TABLE DATA" not in toc.stdout:
            raise RuntimeError("archive_toc_invalid")
        decoded = subprocess.run(
            [str(args.client_dir / "pg_restore.exe"), "--file", os.devnull, str(partial)],
            capture_output=True,
            timeout=3600,
        )
        if decoded.returncode:
            raise RuntimeError("archive_full_decode_failed")
        facts = {
            "status": "primary_verified",
            "purpose": args.purpose,
            "database": env["PGDATABASE"],
            "captured_at_utc": stamp,
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "file": archive.name,
            "size_bytes": partial.stat().st_size,
            "sha256": _file_hash(partial),
            "archive_format": "custom",
            "full_decode_verified": True,
            "actual_restore_tested": False,
            "copies_verified": 1,
            "scope": "one PostgreSQL database; local schema and data; no cluster globals or foreign table data",
        }
        os.replace(partial, archive)
        _write_manifest(manifest, facts)
        if not args.backup_dir2.is_dir():
            raise RuntimeError("secondary_unavailable_primary_verified")
        _protected_directory(args.backup_dir2)
        second_archive = args.backup_dir2 / archive.name
        second_partial = args.backup_dir2 / (stem + ".partial")
        second_manifest = args.backup_dir2 / manifest.name
        if any(path.exists() for path in (second_archive, second_partial, second_manifest)):
            raise RuntimeError("secondary_backup_name_collision")
        try:
            try:
                shutil.copyfile(archive, second_partial)
            except OSError as error:
                raise RuntimeError("secondary_copy_io_failed") from error
            if _file_hash(second_partial) != facts["sha256"]:
                raise RuntimeError("secondary_backup_hash_mismatch")
            second_toc = subprocess.run(
                [str(args.client_dir / "pg_restore.exe"), "--list", str(second_partial)],
                capture_output=True, timeout=60,
            )
            if second_toc.returncode or b"TABLE DATA" not in second_toc.stdout:
                raise RuntimeError("secondary_archive_toc_invalid")
            os.replace(second_partial, second_archive)
            facts["status"] = "dual_verified"
            facts["copies_verified"] = 2
            _write_manifest(second_manifest, facts)
            _write_manifest(manifest, facts)
        finally:
            if second_partial.exists():
                second_partial.unlink()
        return {"status": facts["status"], "purpose": args.purpose, "size_bytes": facts["size_bytes"], "copies_verified": 2}
    finally:
        if partial.exists():
            partial.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="preflight", choices=("preflight", "prepare", "run"))
    parser.add_argument(
        "--purpose", choices=("weekly", "before_qgis", "before_evidence_type_change"),
        default="weekly",
    )
    parser.add_argument("--confirm")
    parser.add_argument("--client-dir", type=Path, required=True)
    args = parser.parse_args()
    args.client_dir = args.client_dir.resolve(strict=True)
    _verify_clients(args.client_dir)
    env = RepositoryEnv(str(ROOT / ".env"))
    args.backup_dir, args.backup_dir2 = _target_paths(env)
    if args.action == "prepare":
        _prepare_private_directory(args.backup_dir)
        if args.backup_dir2.parent.is_dir():
            _prepare_private_directory(args.backup_dir2)
        print(json.dumps({"status": "prepared", "primary_ready": True,
                          "secondary_ready": args.backup_dir2.is_dir(), "backup_taken": False}))
        return
    _protected_directory(args.backup_dir)
    _check_source(env)
    if args.action == "preflight":
        secondary_ready = args.backup_dir2.is_dir()
        if secondary_ready:
            _protected_directory(args.backup_dir2)
        print(json.dumps({"status": "ready" if secondary_ready else "secondary_unavailable",
                          "backup_taken": False, "secondary_ready": secondary_ready,
                          "scope": "PGDATABASE_local_objects"}))
        return
    if args.confirm != CONFIRMATION:
        raise RuntimeError("backup_confirmation_required")
    try:
        result = _locked_run(args, env)
    except Exception as error:
        code = _safe_error_code(error)
        try:
            _record_run_status(args.backup_dir, status="failed", code=code)
        except OSError:
            pass
        raise
    try:
        _record_run_status(args.backup_dir, status="dual_verified", code="ok")
    except OSError:
        pass
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        code = _safe_error_code(error)
        print(json.dumps({"status": "failed", "code": code, "error_type": type(error).__name__}))
        raise SystemExit(1)
