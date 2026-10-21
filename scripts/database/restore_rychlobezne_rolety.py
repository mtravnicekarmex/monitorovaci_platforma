"""Restore only evidence."RYCHLOBĚŽNÉ ROLETY" from the latest verified PG backup.

Default preflight uses a transaction-local staging table and rolls back.
Apply checks the same facts again, locks only the target table during the final
copy, verifies exact staged rows, and commits once. No other permanent object
is changed. Output contains counts and hashes, never table row contents.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import psycopg2
from decouple import RepositoryEnv
from psycopg2 import sql


ROOT = Path(__file__).resolve().parents[2]
TARGET = 'evidence."RYCHLOBĚŽNÉ ROLETY"'
OTHER = 'evidence."POŽÁRNÍ ROLETY"'
CONFIRM = "RESTORE_RYCHLOBEZNE_ROLETY_FROM_LATEST_BACKUP"
TOC_ENTRY = re.compile(r"^\d+; .* TABLE DATA evidence RYCHLOBĚŽNÉ ROLETY \S+\s*$")
COPY_HEADER = re.compile(r'^COPY evidence\."RYCHLOBĚŽNÉ ROLETY" \(([^\r\n]*)\) FROM stdin;\r?\n', re.MULTILINE)


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def configured_backup_dirs(env: RepositoryEnv) -> tuple[Path, Path]:
    roots = [Path(env[name]).expanduser().resolve(strict=True) / "pgdatabase"
             for name in ("DBBACKUP1", "DBBACKUP2")]
    if roots[0] == roots[1] or not all(root.is_dir() for root in roots):
        raise RuntimeError("backup_locations_not_distinct_or_missing")
    return roots[0], roots[1]


def latest_archive(env: RepositoryEnv) -> tuple[Path, dict]:
    primary, secondary = configured_backup_dirs(env)
    candidates = []
    for path in primary.glob("*.manifest.json"):
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest.get("status") == "dual_verified" and manifest.get("copies_verified") == 2:
            candidates.append((manifest["captured_at_utc"], path, manifest))
    if not candidates:
        raise RuntimeError("no_dual_verified_backup")
    _, first_manifest_path, first = max(candidates, key=lambda item: item[0])
    second_manifest_path = secondary / first_manifest_path.name
    if not second_manifest_path.is_file():
        raise RuntimeError("secondary_manifest_missing")
    second = json.loads(second_manifest_path.read_text(encoding="utf-8"))
    if first != second or first.get("database") != env["PGDATABASE"]:
        raise RuntimeError("backup_manifests_disagree")
    name = first.get("file")
    if not isinstance(name, str) or Path(name).name != name or not name.endswith(".dump"):
        raise RuntimeError("invalid_archive_name")
    expected_size = first.get("size_bytes")
    expected_hash = first.get("sha256")
    if not isinstance(expected_size, int) or not re.fullmatch(r"[0-9a-f]{64}", str(expected_hash)):
        raise RuntimeError("invalid_backup_manifest")
    for root in (primary, secondary):
        archive = root / name
        if not archive.is_file() or archive.stat().st_size != expected_size:
            raise RuntimeError("backup_archive_missing_or_size_mismatch")
        if file_hash(archive) != expected_hash:
            raise RuntimeError("backup_archive_hash_mismatch")
    return primary / name, first


def extract_table_copy(archive: Path) -> tuple[list[str], bytes, int]:
    pg_restore = Path(os.environ["LOCALAPPDATA"]) / "monitorovaci_platforma/tools/postgresql-18.2/client/pg_restore.exe"
    if not pg_restore.is_file():
        raise RuntimeError("pg_restore_client_missing")
    version = subprocess.run([str(pg_restore), "--version"], capture_output=True, timeout=10)
    if version.returncode or b"18.2" not in version.stdout:
        raise RuntimeError("pg_restore_client_version_mismatch")
    child_env = dict(os.environ, PGCLIENTENCODING="UTF8")
    toc = subprocess.run([str(pg_restore), "--list", str(archive)], capture_output=True,
                         timeout=60, env=child_env)
    if toc.returncode:
        raise RuntimeError("archive_toc_unreadable")
    matches = [line for line in toc.stdout.decode("utf-8").splitlines() if TOC_ENTRY.fullmatch(line)]
    if len(matches) != 1:
        raise RuntimeError("target_table_data_entry_not_unique")
    with tempfile.TemporaryDirectory(prefix="pg_table_restore_") as temp_dir:
        selection = Path(temp_dir) / "selection.list"
        selection.write_text(matches[0] + "\n", encoding="utf-8")
        restored = subprocess.run([str(pg_restore), "--use-list", str(selection),
                                   "--file", "-", str(archive)], capture_output=True,
                                  timeout=120, env=child_env)
    if restored.returncode:
        raise RuntimeError("target_table_extract_failed")
    output = restored.stdout.decode("utf-8")
    headers = list(COPY_HEADER.finditer(output))
    if len(headers) != 1:
        raise RuntimeError("target_copy_header_unexpected")
    header = headers[0]
    tail = output[header.end():]
    marker = re.search(r"(?m)^\\\.\r?\n", tail)
    if marker is None or re.search(r"(?m)^COPY ", tail[marker.end():]):
        raise RuntimeError("target_copy_terminator_unexpected")
    payload = tail[:marker.start()].encode("utf-8")
    columns = [part.strip().strip('"') for part in header.group(1).split(",")]
    if len(columns) != len(set(columns)) or "fid" not in columns:
        raise RuntimeError("target_copy_columns_invalid")
    row_count = len(payload.splitlines())
    if row_count == 0:
        raise RuntimeError("backup_target_data_empty")
    return columns, payload, row_count


def validate_and_restore(env: RepositoryEnv, columns: list[str], payload: bytes,
                         archive_rows: int, *, apply: bool,
                         expected_row_sha256: str | None = None) -> dict:
    conn = psycopg2.connect(host=env["HOST"], port=env["PGPORT"], dbname=env["PGDATABASE"],
                            user=env["USER"], password=env["PASSWORD"], connect_timeout=5,
                            application_name="restore_rychlobezne_rolety")
    conn.autocommit = False
    stage = sql.Identifier("restore_rychlobezne_rolety_stage")
    names = sql.SQL(", ").join(map(sql.Identifier, columns))
    target = sql.SQL(TARGET)
    try:
        with conn.cursor() as cur:
            cur.execute("SET LOCAL lock_timeout = '5s'")
            cur.execute("SET LOCAL statement_timeout = '120s'")
            cur.execute("SELECT current_database()")
            if cur.fetchone()[0] != env["PGDATABASE"]:
                raise RuntimeError("wrong_database")
            cur.execute("SELECT %s::regclass::oid, %s::regclass::oid", (TARGET, OTHER))
            target_oid, other_oid = cur.fetchone()
            if target_oid == other_oid:
                raise RuntimeError("target_identity_collides_with_other_table")
            cur.execute("SELECT relkind FROM pg_class WHERE oid=%s::regclass", (TARGET,))
            if cur.fetchone()[0] != "r":
                raise RuntimeError("target_not_ordinary_table")
            cur.execute("SELECT attname, attgenerated, attnotnull FROM pg_attribute WHERE attrelid=%s::regclass "
                        "AND attnum>0 AND NOT attisdropped ORDER BY attnum", (TARGET,))
            current_columns = cur.fetchall()
            expected_copy = [name for name, generated, _ in current_columns if not generated]
            if columns != [name for name in expected_copy if name in columns]:
                raise RuntimeError("backup_live_columns_differ")
            missing = [(name, required) for name, generated, required in current_columns
                       if not generated and name not in columns]
            if any(required for _, required in missing):
                raise RuntimeError("new_live_column_requires_value")
            cur.execute("SELECT COUNT(*) FROM " + TARGET)
            before_count = cur.fetchone()[0]
            if before_count != 0:
                raise RuntimeError("target_not_empty")
            cur.execute("CREATE TEMP TABLE {} (LIKE {} INCLUDING ALL) ON COMMIT DROP".format(
                stage.as_string(cur), target.as_string(cur)))
            cur.copy_expert(sql.SQL("COPY pg_temp.{} ({}) FROM STDIN").format(stage, names).as_string(cur),
                            io.BytesIO(payload))
            cur.execute("SELECT COUNT(*), COUNT(DISTINCT fid), COUNT(fid) FROM pg_temp.{}".format(
                stage.as_string(cur)))
            stage_count, distinct_fid, nonnull_fid = cur.fetchone()
            if stage_count != archive_rows or stage_count != distinct_fid or stage_count != nonnull_fid:
                raise RuntimeError("staged_rows_or_keys_invalid")
            cur.execute("SELECT COUNT(*) FROM pg_constraint WHERE contype='f' AND confrelid=%s::regclass",
                        (TARGET,))
            inbound_fk_count = cur.fetchone()[0]
            staged_output = io.BytesIO()
            cur.copy_expert("COPY (SELECT * FROM pg_temp.{} ORDER BY fid) TO STDOUT".format(
                stage.as_string(cur)), staged_output)
            staged_hash = hashlib.sha256(staged_output.getvalue()).hexdigest()
            if expected_row_sha256 and staged_hash != expected_row_sha256:
                raise RuntimeError("approved_rows_changed")
            postcommit_verified = False
            if apply:
                cur.execute("LOCK TABLE " + TARGET + " IN SHARE ROW EXCLUSIVE MODE")
                cur.execute("SELECT COUNT(*) FROM " + TARGET)
                if cur.fetchone()[0] != 0:
                    raise RuntimeError("target_changed_before_write")
                cur.execute(sql.SQL("INSERT INTO {} ({}) SELECT {} FROM pg_temp.{}").format(
                    target, names, names, stage))
                if cur.rowcount != stage_count:
                    raise RuntimeError("inserted_row_count_mismatch")
                target_output = io.BytesIO()
                cur.copy_expert("COPY (SELECT * FROM " + TARGET + " ORDER BY fid) TO STDOUT", target_output)
                if hashlib.sha256(target_output.getvalue()).hexdigest() != staged_hash:
                    raise RuntimeError("restored_rows_differ_from_stage")
                conn.commit()
                cur.execute("SELECT COUNT(*) FROM " + TARGET)
                final_count = cur.fetchone()[0]
                final_output = io.BytesIO()
                cur.copy_expert("COPY (SELECT * FROM " + TARGET + " ORDER BY fid) TO STDOUT", final_output)
                postcommit_verified = (final_count == stage_count and
                                       hashlib.sha256(final_output.getvalue()).hexdigest() == staged_hash)
                conn.rollback()
                if not postcommit_verified:
                    raise RuntimeError("postcommit_verification_failed")
            else:
                conn.rollback()
            return {"target": TARGET, "target_oid": target_oid, "other_table_oid": other_oid,
                    "backup_rows": archive_rows, "live_rows_before": before_count,
                    "new_nullable_columns": [name for name, _ in missing],
                    "staged_rows": stage_count, "inbound_fk_count": inbound_fk_count,
                    "staged_row_sha256": staged_hash, "committed": apply,
                    "postcommit_verified": postcommit_verified}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    parser.add_argument("--expect-backup-sha256")
    parser.add_argument("--expect-row-sha256")
    args = parser.parse_args()
    if args.apply and args.confirm != CONFIRM:
        raise RuntimeError("apply_confirmation_missing")
    env = RepositoryEnv(str(ROOT / ".env"))
    archive, manifest = latest_archive(env)
    if args.expect_backup_sha256 and manifest["sha256"] != args.expect_backup_sha256:
        raise RuntimeError("approved_backup_changed")
    columns, payload, archive_rows = extract_table_copy(archive)
    result = validate_and_restore(env, columns, payload, archive_rows, apply=args.apply,
                                  expected_row_sha256=args.expect_row_sha256)
    print(json.dumps({"operation": "restore_rychlobezne_rolety", "mode": "apply" if args.apply else "preflight",
                      "checked_at_utc": datetime.now(timezone.utc).isoformat(),
                      "backup_file": archive.name, "backup_sha256": manifest["sha256"], **result},
                     ensure_ascii=True))


if __name__ == "__main__":
    main()
