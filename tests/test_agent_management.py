from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from services.api.routes import admin as admin_routes
from services.api.schemas.admin import (
    AdminMonitoringAgentAuditUpdateRequest,
    AdminMonitoringAgentRecord,
)
from services.api.services import agent_management


@pytest.fixture(autouse=True)
def _isolate_water_agent_state(monkeypatch):
    monkeypatch.setattr(agent_management, "water_consumption_snapshot", lambda: {
        "status": "unavailable", "checked_at": "2026-09-09T08:30:00+00:00",
        "state_updated_at": None, "state_age_seconds": None,
        "summary": {}, "evidence_gaps": ["quarter_hour_check_missing"],
    })


def _db_snapshot(now: datetime) -> SimpleNamespace:
    return SimpleNamespace(
        agent_key="database_availability",
        mode="local_agent",
        status="ok",
        checked_at=now,
        state_updated_at=now,
        state_age_seconds=5.0,
        stale_after_seconds=1800.0,
        contract_version=1,
        service_count=2,
        unavailable_service_count=0,
        stale_service_count=0,
        pending_event_count=0,
        delivered_event_count_24h=0,
        recent_transition_count=0,
        evidence_gaps=[],
    )


def _scheduler_snapshot(now: datetime) -> SimpleNamespace:
    return SimpleNamespace(
        agent_key="scheduler_metrics",
        mode="local_agent",
        status="degraded",
        checked_at=now,
        state_updated_at=now,
        state_age_seconds=7.0,
        heartbeat_ttl_seconds=300,
        stale_after_seconds=1200,
        contract_version=1,
        scheduler_running=True,
        job_count=51,
        success_count_24h=100,
        failure_count_24h=0,
        error_job_count=2,
        degraded_job_count=0,
        evidence_gaps=[],
    )


@pytest.mark.parametrize("age, expected_status", [(900, "ok"), (1200, "ok"), (1201, "degraded")])
def test_remote_quarter_hour_audit_freshness(monkeypatch, tmp_path, age, expected_status):
    now = datetime(2026, 10, 8, 10, 0, tzinfo=timezone.utc)
    audit_file = tmp_path / "audit.json"
    audit_file.write_text(json.dumps({
        "event": "agent_state_audit", "audit_contract_version": 8,
        "captured_at": (now - timedelta(seconds=age)).isoformat(),
        "configuration": {"endpoint_count": 9, "poll_interval_seconds": 900,
                          "poll_jitter_seconds": 0, "poll_align_quarter_hour": True},
        "latest_heartbeat": {"status": "healthy", "transport_failure_count": 0},
        "shadow_incidents": {"active_state_count": 0, "outbox_pending_count": 0},
    }), encoding="utf-8")
    monkeypatch.setattr(agent_management, "load_database_availability_local_agent_facade_snapshot", lambda: _db_snapshot(now))
    monkeypatch.setattr(agent_management, "load_scheduler_metrics_local_agent_facade_snapshot", lambda: _scheduler_snapshot(now))
    overview = agent_management.collect_monitoring_agents_overview(
        checked_at=now, remote_audit_file=audit_file, remote_audit_import_dir=None)
    remote = next(row for row in overview.agents if row.agent_key == "external_health")
    assert remote.status == expected_status
    assert remote.summary["poll_align_quarter_hour"] is True
    assert ("remote_agent_audit_stale" in remote.evidence_gaps) == (age > 1200)


def test_agent_management_overview_projects_safe_agent_activity(monkeypatch, tmp_path):
    now = datetime(2026, 9, 9, 8, 30, tzinfo=timezone.utc)
    monkeypatch.setattr(
        agent_management,
        "load_database_availability_local_agent_facade_snapshot",
        lambda: _db_snapshot(now),
    )
    monkeypatch.setattr(
        agent_management,
        "load_scheduler_metrics_local_agent_facade_snapshot",
        lambda: _scheduler_snapshot(now),
    )

    payload = agent_management.collect_monitoring_agents_overview(
        checked_at=now,
        remote_audit_file=tmp_path / "missing-remote-agent-audit.json",
        remote_audit_import_dir=tmp_path / "empty-import",
    )
    rows = {agent.agent_key: agent for agent in payload.agents}

    assert payload.total == 4
    assert rows["water_consumption"].status == "unavailable"
    assert payload.status == "unavailable"
    assert rows["external_health"].status == "unavailable"
    assert rows["external_health"].summary["state_source_connected"] is False
    assert rows["external_health"].summary["auto_import_enabled"] is True
    assert "remote_agent_audit_file_missing" in rows["external_health"].evidence_gaps
    assert rows["external_health"].summary.items() >= {
        "audit_source": "file",
        "auto_import_enabled": True,
        "endpoint_count": 9,
        "managed_from_dashboard": False,
        "state_source_connected": False,
    }.items()
    assert rows["external_health"].summary["status_explanation"] == (
        "Dashboard nema posledni audit JSON ze vzdalene dohledove stanice."
    )
    assert rows["external_health"].summary["recommended_action"] == (
        "Neni k dispozici audit z exportni ulohy dohledove stanice."
    )
    assert rows["database_availability"].summary.items() >= {
        "contract_version": 1,
        "delivered_event_count_24h": 0,
        "pending_event_count": 0,
        "recent_transition_count": 0,
        "service_count": 2,
        "stale_service_count": 0,
        "unavailable_service_count": 0,
    }.items()
    assert "status_explanation" in rows["database_availability"].summary
    assert "recommended_action" in rows["database_availability"].summary
    assert rows["scheduler_metrics"].summary["job_count"] == 51
    assert rows["scheduler_metrics"].summary["error_job_count"] == 2
    assert "status_explanation" in rows["scheduler_metrics"].summary
    assert "recommended_action" in rows["scheduler_metrics"].summary


def test_agent_management_reads_sanitized_remote_agent_audit(monkeypatch, tmp_path):
    now = datetime(2026, 9, 9, 8, 30, tzinfo=timezone.utc)
    audit_file = tmp_path / "remote-agent-audit.json"
    audit_file.write_text(
        json.dumps(
            {
                "audit_contract_version": 8,
                "captured_at": "2026-09-09T08:28:00+00:00",
                "event": "agent_state_audit",
                "configuration": {
                    "endpoint_count": 9,
                    "endpoint_set_version": 3,
                    "poll_interval_seconds": 300.0,
                    "poll_jitter_seconds": 30.0,
                },
                "observations": {
                    "complete_cycle_count": 123,
                    "in_progress_cycle_count": 0,
                    "incomplete_cycle_count": 0,
                },
                "cycles": {
                    "process_run_reentry_count": 0,
                    "single_writer_observation_history_valid": True,
                },
                "timing": {
                    "overlap_count": 0,
                    "cross_run_overlap_count": 0,
                },
                "latest_heartbeat": {
                    "status": "healthy",
                    "observation_count": 9,
                    "transport_failure_count": 0,
                },
                "lifecycle": {
                    "single_writer_lifecycle_valid": True,
                },
                "shadow_incidents": {
                    "present": True,
                    "mode": "shadow_only",
                    "delivery_enabled": True,
                    "active_state_count": 1,
                    "outbox_pending_count": 0,
                    "outbox_sent_count": 1,
                    "outbox_dead_letter_count": 14,
                    "updated_at": "2026-09-09T08:27:00+00:00",
                },
                "evidence_gaps": ["heartbeat_transition_history_not_persisted"],
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        agent_management,
        "load_database_availability_local_agent_facade_snapshot",
        lambda: _db_snapshot(now),
    )
    monkeypatch.setattr(
        agent_management,
        "load_scheduler_metrics_local_agent_facade_snapshot",
        lambda: _scheduler_snapshot(now),
    )

    payload = agent_management.collect_monitoring_agents_overview(
        checked_at=now,
        remote_audit_file=audit_file,
        remote_audit_import_dir=tmp_path / "empty-import",
    )
    remote = {agent.agent_key: agent for agent in payload.agents}["external_health"]

    assert remote.status == "degraded"
    assert remote.state_updated_at == datetime(2026, 9, 9, 8, 28, tzinfo=timezone.utc)
    assert remote.state_age_seconds == 120.0
    assert remote.stale_after_seconds == 1200.0
    assert remote.summary["state_source_connected"] is True
    assert remote.summary["audit_contract_version"] == 8
    assert remote.summary["complete_cycle_count"] == 123
    assert remote.summary["latest_heartbeat_status"] == "healthy"
    assert remote.summary["latest_transport_failure_count"] == 0
    assert remote.summary["active_state_count"] == 1
    assert remote.summary["delivery_enabled"] is True
    assert remote.summary["status_explanation"] == (
        "Agent eviduje aktivni incident ve stinovem incident store."
    )
    assert remote.summary["recommended_action"] == (
        "Byl zaznamenan aktivni incident; podrobnosti jsou v incident state dohledove stanice."
    )
    assert "heartbeat_transition_history_not_persisted" in remote.evidence_gaps


def test_agent_management_auto_imports_latest_remote_audit(monkeypatch, tmp_path):
    now = datetime(2026, 9, 9, 8, 30, tzinfo=timezone.utc)
    import_dir = tmp_path / "incoming"
    import_dir.mkdir()
    incoming_file = import_dir / "remote-agent-audit.json"
    incoming_file.write_text(
        json.dumps(
            {
                "audit_contract_version": 8,
                "captured_at": "2026-09-09T08:29:00+00:00",
                "event": "agent_state_audit",
                "configuration": {
                    "endpoint_count": 9,
                    "endpoint_set_version": 3,
                },
                "latest_heartbeat": {
                    "status": "healthy",
                    "observation_count": 9,
                    "transport_failure_count": 0,
                },
                "shadow_incidents": {
                    "present": True,
                    "mode": "shadow_only",
                    "active_state_count": 0,
                    "outbox_pending_count": 0,
                },
            }
        ),
        encoding="utf-8",
    )
    canonical_file = tmp_path / "canonical" / "remote-agent-audit.json"
    monkeypatch.setattr(
        agent_management,
        "load_database_availability_local_agent_facade_snapshot",
        lambda: _db_snapshot(now),
    )
    monkeypatch.setattr(
        agent_management,
        "load_scheduler_metrics_local_agent_facade_snapshot",
        lambda: _scheduler_snapshot(now),
    )

    payload = agent_management.collect_monitoring_agents_overview(
        checked_at=now,
        remote_audit_file=canonical_file,
        remote_audit_import_dir=import_dir,
    )
    remote = {agent.agent_key: agent for agent in payload.agents}["external_health"]
    stored_payload = json.loads(canonical_file.read_text(encoding="utf-8"))

    assert remote.status == "ok"
    assert remote.state_age_seconds == 60.0
    assert remote.summary["state_source_connected"] is True
    assert remote.summary["latest_heartbeat_status"] == "healthy"
    assert remote.summary["status_explanation"] == (
        "Agent exportuje cerstvy audit a posledni cyklus nehlasi problem."
    )
    assert remote.summary["recommended_action"] == (
        "Posledni dostupny audit neobsahuje problem vyzadujici pozornost."
    )
    assert stored_payload["captured_at"] == "2026-09-09T08:29:00+00:00"


def test_store_remote_agent_audit_validates_and_writes_file(tmp_path):
    now = datetime(2026, 9, 9, 8, 30, tzinfo=timezone.utc)
    audit_file = tmp_path / "remote-agent-audit.json"

    record = agent_management.store_remote_agent_audit(
        {
            "audit_contract_version": 8,
            "event": "agent_state_audit",
            "configuration": {"endpoint_count": 9},
            "latest_heartbeat": {
                "status": "healthy",
                "transport_failure_count": 0,
            },
            "shadow_incidents": {
                "active_state_count": 0,
                "outbox_pending_count": 0,
            },
        },
        stored_at=now,
        audit_file=audit_file,
    )
    stored_payload = json.loads(audit_file.read_text(encoding="utf-8"))

    assert record.status == "ok"
    assert record.summary["state_source_connected"] is True
    assert stored_payload["captured_at"] == "2026-09-09T08:30:00+00:00"


def test_store_remote_agent_audit_rejects_wrong_contract(tmp_path):
    try:
        agent_management.store_remote_agent_audit(
            {
                "audit_contract_version": 7,
                "event": "agent_state_audit",
            },
            audit_file=tmp_path / "remote-agent-audit.json",
        )
    except ValueError as exc:
        assert "contract version" in str(exc)
    else:
        raise AssertionError("Expected invalid remote audit contract to fail")


def test_admin_route_reuses_agent_management_service(monkeypatch):
    expected = object()
    monkeypatch.setattr(
        admin_routes,
        "collect_monitoring_agents_overview",
        lambda: expected,
    )

    assert admin_routes.get_admin_monitoring_agents(current_user=object()) is expected


def test_admin_route_updates_remote_agent_audit(monkeypatch):
    checked_at = datetime(2026, 9, 9, 8, 30, tzinfo=timezone.utc)
    expected_record = AdminMonitoringAgentRecord(
        agent_key="external_health",
        name="Vzdaleny dohledovy agent",
        kind="remote_observer",
        location="supervision_center",
        mode="test",
        status="ok",
        checked_at=checked_at,
        activity="audit",
    )
    monkeypatch.setattr(
        admin_routes,
        "store_remote_agent_audit",
        lambda audit: expected_record,
    )

    response = admin_routes.update_remote_monitoring_agent_audit(
        payload=AdminMonitoringAgentAuditUpdateRequest(
            audit={
                "audit_contract_version": 8,
                "event": "agent_state_audit",
            },
        ),
        current_user=object(),
    )

    assert response.status == "updated"
    assert response.stored_at == checked_at
    assert response.output is expected_record
