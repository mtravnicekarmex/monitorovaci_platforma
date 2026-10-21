"""Safety behavior of the two-copy logical backup after pg_dump starts."""

import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "database"))
import backup_pgdatabase as backup  # noqa: E402


def _fake_client_run(argv, **_kwargs):
    executable = Path(argv[0]).name
    if executable == "pg_dump.exe":
        Path(argv[argv.index("--file") + 1]).write_bytes(b"test custom archive bytes")
        return subprocess.CompletedProcess(argv, 0, b"", b"")
    if executable == "pg_restore.exe" and "--list" in argv:
        return subprocess.CompletedProcess(argv, 0, b"1; TABLE DATA public example\n", b"")
    if executable == "pg_restore.exe" and "--file" in argv:
        return subprocess.CompletedProcess(argv, 0, b"", b"")
    raise AssertionError("Unexpected client command")


def _args(tmp_path, secondary_exists):
    primary = tmp_path / "primary"
    secondary = tmp_path / "secondary"
    primary.mkdir()
    if secondary_exists:
        secondary.mkdir()
    return SimpleNamespace(
        backup_dir=primary,
        backup_dir2=secondary,
        client_dir=tmp_path / "clients",
        purpose="weekly",
    )


def _fake_env():
    return {"HOST": "localhost", "PGPORT": "5432", "USER": "test",
            "PASSWORD": "test-only", "PGDATABASE": "testdb"}


def test_unavailable_second_target_keeps_verified_primary(tmp_path, monkeypatch):
    args = _args(tmp_path, secondary_exists=False)
    monkeypatch.setattr(backup.subprocess, "run", _fake_client_run)
    with pytest.raises(RuntimeError, match="secondary_unavailable_primary_verified"):
        backup._create_backup(args, _fake_env())
    archive = next(args.backup_dir.glob("*.dump"))
    manifest = json.loads(next(args.backup_dir.glob("*.manifest.json")).read_text(encoding="utf-8"))
    assert archive.read_bytes() == b"test custom archive bytes"
    assert manifest["status"] == "primary_verified"
    assert manifest["copies_verified"] == 1


def test_success_requires_matching_verified_second_copy(tmp_path, monkeypatch):
    args = _args(tmp_path, secondary_exists=True)
    monkeypatch.setattr(backup.subprocess, "run", _fake_client_run)
    monkeypatch.setattr(backup, "_protected_directory", lambda _path: None)
    result = backup._create_backup(args, _fake_env())
    primary = next(args.backup_dir.glob("*.dump"))
    secondary = args.backup_dir2 / primary.name
    manifests = [json.loads(next(path.glob("*.manifest.json")).read_text(encoding="utf-8"))
                 for path in (args.backup_dir, args.backup_dir2)]
    assert result["status"] == "dual_verified"
    assert primary.read_bytes() == secondary.read_bytes()
    assert [item["copies_verified"] for item in manifests] == [2, 2]
    assert manifests[0]["sha256"] == manifests[1]["sha256"]


def test_corrupt_second_copy_cannot_be_marked_verified(tmp_path, monkeypatch):
    args = _args(tmp_path, secondary_exists=True)
    monkeypatch.setattr(backup.subprocess, "run", _fake_client_run)
    monkeypatch.setattr(backup, "_protected_directory", lambda _path: None)
    monkeypatch.setattr(backup.shutil, "copyfile", lambda _source, target: Path(target).write_bytes(b"damaged"))
    with pytest.raises(RuntimeError, match="secondary_backup_hash_mismatch"):
        backup._create_backup(args, _fake_env())
    assert len(list(args.backup_dir.glob("*.dump"))) == 1
    assert json.loads(next(args.backup_dir.glob("*.manifest.json")).read_text(encoding="utf-8"))["copies_verified"] == 1
    assert not list(args.backup_dir2.glob("*.dump"))
    assert not list(args.backup_dir2.glob("*.partial"))


def test_secondary_write_check_fails_before_dump_and_leaves_no_probe(tmp_path, monkeypatch):
    args = _args(tmp_path, secondary_exists=True)
    monkeypatch.setattr(backup, "_protected_directory", lambda _path: None)
    backup._check_secondary_write(args.backup_dir2)
    assert list(args.backup_dir2.iterdir()) == []

    args.backup_dir2.rmdir()
    with pytest.raises(RuntimeError, match="secondary_unavailable"):
        backup._check_secondary_write(args.backup_dir2)
    assert not list(args.backup_dir.glob("*.dump"))


def test_unattended_run_status_contains_only_sanitized_code(tmp_path):
    backup._record_run_status(tmp_path, status="failed", code="secondary_unavailable")
    record = json.loads(next(tmp_path.glob("run_status_*.json")).read_text(encoding="utf-8"))
    assert record["status"] == "failed"
    assert record["code"] == "secondary_unavailable"
    assert "database" not in record
    assert backup._safe_error_code(OSError("private path")) == "details_suppressed"
