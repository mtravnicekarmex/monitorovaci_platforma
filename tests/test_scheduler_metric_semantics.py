from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from core.scheduler import metrics
from core.scheduler.metric_semantics import (
    scheduler_run_unfinished,
    scheduler_timestamp_in_window,
    scheduler_timestamp_utc,
)
from local_monitoring_agents.scheduler_metrics import collect_scheduler_metrics_local_agent_snapshot
from services.api.services.agent_management import _scheduler_status_explanation, _scheduler_recommended_action
from services.api.services.system_health import _build_scheduler_job_status


def test_prague_legacy_and_explicit_offsets_preserve_dst_fold():
    first = datetime(2026, 10, 25, 2, 30)
    second = first.replace(fold=1)
    assert scheduler_timestamp_utc(first) == datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc)
    assert scheduler_timestamp_utc(second) == datetime(2026, 10, 25, 1, 30, tzinfo=timezone.utc)
    assert scheduler_timestamp_utc(datetime.fromisoformat("2026-10-25T02:30:00+01:00")) == scheduler_timestamp_utc(second)


def test_store_and_agent_recompute_the_same_24_hour_window_across_dst(monkeypatch, tmp_path):
    checked_at = datetime(2026, 10, 26, 1, 30, tzinfo=timezone.utc)
    cutoff = checked_at - timedelta(hours=24)
    events = [
        (cutoff - timedelta(microseconds=1)).isoformat(),
        cutoff.isoformat(), checked_at.isoformat(),
        (checked_at + timedelta(microseconds=1)).isoformat(),
        "2026-10-25T02:45:00+01:00",  # Inside the window, second 02:45.
        "2026-10-25T02:45:00+02:00",  # Outside, first 02:45.
        "2026-10-26T02:15:00",  # Legacy Prague time, inside.
    ]
    source = tmp_path / "metrics.json"
    source.write_text(json.dumps({
        "scheduler_running": True, "last_heartbeat": checked_at.isoformat(),
        "jobs": {"custom_agent_step": {
            "last_status": "success", "failure_count_24h": 999, "success_count_24h": 999,
        }},
        "job_success_timestamps": {"custom_agent_step": events},
        "job_failure_timestamps": {"custom_agent_step": events},
    }), encoding="utf-8")

    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return checked_at.astimezone(tz) if tz else checked_at.astimezone(ZoneInfo("Europe/Prague")).replace(tzinfo=None)

    monkeypatch.setattr(metrics, "datetime", FixedDatetime)
    original_bytes = source.read_bytes()
    store = metrics.SchedulerMetricsStore(metrics_path=source)
    agent = collect_scheduler_metrics_local_agent_snapshot(metrics_file=source, checked_at=checked_at)
    assert store.jobs["custom_agent_step"].failure_count_24h == agent.failure_count_24h == 4
    assert store.jobs["custom_agent_step"].success_count_24h == agent.success_count_24h == 4
    assert agent.job_count == 1  # No registry filtering: independent agent scope.
    assert source.read_bytes() == original_bytes


def test_heartbeat_window_includes_ttl_boundary_and_rejects_future():
    now = datetime(2026, 10, 8, 10, tzinfo=timezone.utc)
    assert scheduler_timestamp_in_window(now - timedelta(seconds=300), checked_at=now, seconds=300)
    assert not scheduler_timestamp_in_window(now - timedelta(seconds=300, microseconds=1), checked_at=now, seconds=300)
    assert not scheduler_timestamp_in_window(now + timedelta(seconds=1), checked_at=now, seconds=300)


@pytest.mark.parametrize("seconds_ago, expected", [(0, True), (300, True), (301, False), (-1, False)])
def test_store_and_agent_use_the_same_heartbeat_boundary(monkeypatch, tmp_path, seconds_ago, expected):
    checked_at = datetime(2026, 10, 8, 10, tzinfo=timezone.utc)
    heartbeat = checked_at - timedelta(seconds=seconds_ago)
    source = tmp_path / "metrics.json"
    source.write_text(json.dumps({
        "scheduler_running": True, "last_heartbeat": heartbeat.isoformat(),
        "jobs": {"custom_step": {"last_status": "success"}},
        "job_success_timestamps": {}, "job_failure_timestamps": {},
    }), encoding="utf-8")

    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return checked_at.astimezone(tz) if tz else checked_at.replace(tzinfo=None)

    monkeypatch.setattr(metrics, "datetime", FixedDatetime)
    store = metrics.SchedulerMetricsStore(metrics_path=source)
    agent = collect_scheduler_metrics_local_agent_snapshot(metrics_file=source, checked_at=checked_at)
    assert store.is_scheduler_running() is agent.scheduler_running is expected
    if seconds_ago < 0:
        assert "future_scheduler_heartbeat" in agent.evidence_gaps


def test_finished_run_with_mixed_timestamp_formats_is_not_overdue():
    started = datetime(2026, 10, 8, 12)
    completed = datetime(2026, 10, 8, 10, 5, tzinfo=timezone.utc)
    assert not scheduler_run_unfinished(started, completed)
    job = metrics.JobMetrics(last_status="success", last_started=started, last_completed=completed, next_run=completed)
    status = _build_scheduler_job_status("daily_job", "Daily", job, now=completed + timedelta(hours=1))
    assert status.status == "ok"
    assert scheduler_run_unfinished(started, completed - timedelta(minutes=6))


def test_metrics_writer_uses_prague_time_even_on_a_utc_host(monkeypatch, tmp_path):
    checked_at = datetime(2026, 10, 8, 10, tzinfo=timezone.utc)

    class UtcHostDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return checked_at.astimezone(tz) if tz else checked_at.replace(tzinfo=None)

    monkeypatch.setattr(metrics, "datetime", UtcHostDatetime)
    store = metrics.SchedulerMetricsStore(metrics_path=tmp_path / "metrics.json")
    store.mark_scheduler_started()
    store.record_job_success("custom_step")
    assert store.last_heartbeat == datetime(2026, 10, 8, 12)
    assert store.jobs["custom_step"].success_count_24h == 1
    assert store.is_scheduler_running()


def test_recovered_database_failure_is_reported_without_repair_instruction():
    snapshot = SimpleNamespace(
        status="degraded", evidence_gaps=(), scheduler_running=True,
        error_job_count=0, degraded_job_count=1, failure_count_24h=1,
        jobs=[SimpleNamespace(job_id="check_database_availability", failure_count_24h=1, last_status_class="success")],
    )
    explanation = _scheduler_status_explanation(snapshot)
    context = _scheduler_recommended_action(snapshot)
    assert "bylo zaznamenano" in explanation
    assert "posledni kontrola je uspesna" in explanation
    assert "24 hodin" in context
    assert "oprav" not in explanation + context
