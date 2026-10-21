"""Safety checks for the two-copy SQL Server backup workflow."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "database"))
import backup_mssqldatabase as backup  # noqa: E402


def _setup(tmp_path, monkeypatch):
    local = tmp_path / "local"
    remote = tmp_path / "remote"
    local.mkdir()
    remote.mkdir()
    monkeypatch.setattr(backup, "_acl", lambda *_args, **_kwargs: None)

    def fake_sql(_env, archive):
        archive.write_bytes(b"native backup contents")
        return {"backup_set_id": 42, "backup_finished": "2026-10-20T12:00:00"}

    monkeypatch.setattr(backup, "_backup_to_unc", fake_sql)
    return local, remote


def test_success_requires_two_matching_files_and_manifests(tmp_path, monkeypatch):
    local, remote = _setup(tmp_path, monkeypatch)
    result = backup._run({"MSDATABASE": "example"}, local, remote, "server")
    assert result["status"] == "dual_hash_verified"
    local_archive = next(local.glob("*.bak"))
    remote_archive = remote / local_archive.name
    assert local_archive.read_bytes() == remote_archive.read_bytes()
    local_manifest = json.loads(next(local.glob("*.manifest.json")).read_text(encoding="utf-8"))
    remote_manifest = json.loads(next(remote.glob("*.manifest.json")).read_text(encoding="utf-8"))
    assert local_manifest == remote_manifest
    assert local_manifest["sql_backup_checksum"] is True
    assert local_manifest["restore_verifyonly_tested"] is False


def test_corrupt_second_copy_cannot_be_reported_verified(tmp_path, monkeypatch):
    local, remote = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr(backup.shutil, "copyfile", lambda _source, target: Path(target).write_bytes(b"damaged"))
    with pytest.raises(RuntimeError, match="backup_copy_hash_mismatch"):
        backup._run({"MSDATABASE": "example"}, local, remote, "server")
    assert len(list(remote.glob("*.bak"))) == 1
    assert not list(local.glob("*.bak"))
    assert not list(local.glob("*.manifest.json"))
    status = json.loads(next(local.glob("*.status.json")).read_text(encoding="utf-8"))
    assert status["phase"] == "local_hash"
    assert status["code"] == "backup_copy_hash_mismatch"


def test_write_probe_rejects_unavailable_target_without_backup(tmp_path, monkeypatch):
    local, remote = _setup(tmp_path, monkeypatch)
    remote.rmdir()
    called = []
    monkeypatch.setattr(backup, "_backup_to_unc", lambda *_args: called.append(True))
    with pytest.raises(RuntimeError, match="backup_target_write_failed"):
        backup._run({"MSDATABASE": "example"}, local, remote, "server")
    assert called == []
