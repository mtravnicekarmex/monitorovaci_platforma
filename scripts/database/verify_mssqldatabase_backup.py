"""Independently check the latest dual-copy MSSQL backup and msdb record.

This is not RESTORE VERIFYONLY and does not prove a test restore.
"""

from __future__ import annotations

import json
from pathlib import Path

from decouple import RepositoryEnv

from backup_mssqldatabase import ROOT, _hash, _paths, _sql_engine


def main() -> None:
    env = RepositoryEnv(str(ROOT / ".env"))
    local, remote = _paths(env)
    manifests = sorted(local.glob("weekly_*.manifest.json"))
    if not manifests:
        raise RuntimeError("no_mssql_backup_manifest")
    local_manifest = manifests[-1]
    facts = json.loads(local_manifest.read_text(encoding="utf-8"))
    if facts.get("status") != "dual_hash_verified" or facts.get("copies_verified") != 2:
        raise RuntimeError("backup_manifest_not_dual_verified")
    filename = facts.get("file")
    if not isinstance(filename, str) or Path(filename).name != filename or not filename.endswith(".bak"):
        raise RuntimeError("invalid_backup_filename")
    other_manifest = remote / local_manifest.name
    if not other_manifest.is_file() or json.loads(other_manifest.read_text(encoding="utf-8")) != facts:
        raise RuntimeError("backup_manifests_differ")
    for directory in (local, remote):
        archive = directory / filename
        if not archive.is_file() or archive.stat().st_size != facts["size_bytes"]:
            raise RuntimeError("backup_size_mismatch")
        if _hash(archive) != facts["sha256"]:
            raise RuntimeError("backup_hash_mismatch")
    engine = _sql_engine(env)
    try:
        with engine.connect() as conn:
            row = conn.exec_driver_sql("""
                SELECT bs.database_name, bs.type, bs.is_copy_only,
                       bs.has_backup_checksums, bs.is_damaged,
                       bmf.device_type, bmf.physical_device_name
                FROM msdb.dbo.backupset bs
                JOIN msdb.dbo.backupmediafamily bmf ON bmf.media_set_id=bs.media_set_id
                WHERE bs.backup_set_id=?
            """, (facts["backup_set_id"],)).one()
            conn.rollback()
    finally:
        engine.dispose()
    if not (row[0] == env["MSDATABASE"] and row[1] == "D" and row[2] == 1
            and row[3] == 1 and row[4] == 0 and row[5] == 2
            and Path(row[6]) == remote / filename):
        raise RuntimeError("backup_catalog_mismatch")
    print(json.dumps({"status": "dual_copy_and_catalog_verified",
                      "backup_set_id": facts["backup_set_id"],
                      "copies_verified": 2, "sql_backup_checksum": True,
                      "size_bytes": facts["size_bytes"],
                      "restore_verifyonly_tested": False}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        code = str(error) if isinstance(error, RuntimeError) else "details_suppressed"
        if not code.isascii() or not code.replace("_", "").isalnum():
            code = "details_suppressed"
        print(json.dumps({"status": "failed", "code": code}))
        raise SystemExit(1)
