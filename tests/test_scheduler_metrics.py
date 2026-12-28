from __future__ import annotations

from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from core.scheduler.job_schedule import build_schedule_runs
from core.scheduler.metrics import JobMetrics, SchedulerMetricsStore
from services.api.routes import scheduler_health
from services.api.services import scheduler_health as scheduler_health_service


def test_scheduler_metrics_store_persists_and_reloads(tmp_path):
    metrics_path = tmp_path / "scheduler_metrics.json"
    store = SchedulerMetricsStore(metrics_path=metrics_path)

    store.mark_scheduler_started()
    store.set_job_next_run("quarter_hour_job", datetime(2026, 4, 10, 10, 15, 5))
    store.record_job_started("quarter_hour_job")
    store.record_job_success("quarter_hour_job", 1.25)
    store.record_job_error("daily_job", 2.5)
    store.record_job_skipped("hourly_job", "lock_busy")
    store.record_job_skipped("hourly_job", "lock_busy")

    reloaded = SchedulerMetricsStore(metrics_path=metrics_path)

    assert reloaded.is_scheduler_running() is True
    assert reloaded.jobs["quarter_hour_job"].next_run == datetime(2026, 4, 10, 10, 15, 5)
    assert reloaded.jobs["quarter_hour_job"].last_status == "success"
    assert reloaded.jobs["quarter_hour_job"].last_started is not None
    assert reloaded.jobs["quarter_hour_job"].last_completed is not None
    assert reloaded.jobs["daily_job"].failure_count_24h == 1
    assert reloaded.jobs["hourly_job"].last_status == "skipped (lock_busy)"
    assert reloaded.jobs["hourly_job"].consecutive_skip_count == 2
    assert reloaded.get_avg_duration("quarter_hour_job") == 1.25


def test_scheduler_metrics_store_marks_stale_heartbeat_as_not_running(tmp_path):
    store = SchedulerMetricsStore(metrics_path=tmp_path / "scheduler_metrics.json")
    store.scheduler_running = True
    store.last_heartbeat = datetime.now() - timedelta(minutes=10)

    assert store.is_scheduler_running(stale_after_seconds=60) is False


def test_build_schedule_runs_returns_expected_next_24h_runs():
    runs = build_schedule_runs(
        window_start=datetime(2026, 4, 10, 10, 0, 0, tzinfo=ZoneInfo("Europe/Prague")),
        hours=24,
    )

    assert len(runs) == 100
    assert runs[0].job_id == "quarter_hour_job"
    assert runs[0].scheduled_at == datetime(2026, 4, 10, 10, 1, 0, tzinfo=ZoneInfo("Europe/Prague"))
    quarter_hour_runs = [run.scheduled_at for run in runs if run.job_id == "quarter_hour_job"]
    assert len(quarter_hour_runs) == 96
    assert {run.minute for run in quarter_hour_runs} == {1, 16, 31, 46}
    assert all(run.second == 0 for run in quarter_hour_runs)
    assert all(
        later - earlier == timedelta(minutes=15)
        for earlier, later in zip(quarter_hour_runs, quarter_hour_runs[1:])
    )
    assert not any(run.job_id == "hourly_job" for run in runs)
    assert any(run.job_id == "daily_job" for run in runs)
    assert any(run.job_id == "daily_vodomery_branch_report_job" for run in runs)
    daily_water = [run.scheduled_at for run in runs if run.job_id == "daily_vodomery_branch_report_job"]
    assert len(daily_water) == 1
    assert daily_water[0] == datetime(2026, 4, 11, 7, 30, 5, tzinfo=ZoneInfo("Europe/Prague"))
    assert not any(run.job_id == "daily_elektromery_branch_report_job" for run in runs)
    assert any(run.job_id == "daily_seven_and_two_job" for run in runs)
    assert not any(run.job_id == "weekly_job" for run in runs)


def test_scheduler_health_route_returns_degraded_status(monkeypatch):
    class FakeMetricsStore:
        def __init__(self):
            self.jobs = {
                "quarter_hour_job": JobMetrics(
                    last_run=datetime(2026, 4, 10, 8, 0, 0),
                    last_status="success",
                    success_count_24h=9,
                ),
                "daily_job": JobMetrics(
                    last_run=datetime(2026, 4, 10, 9, 0, 0),
                    last_status="error",
                    failure_count_24h=2,
                    success_count_24h=8,
                ),
            }

        def is_scheduler_running(self):
            return True

        def get_failure_rate(self, job_id):
            job = self.jobs[job_id]
            total = job.success_count_24h + job.failure_count_24h
            return 0.0 if total == 0 else job.failure_count_24h / total

        def get_avg_duration(self, job_id):
            del job_id
            return None

    fake_store = FakeMetricsStore()
    fake_schedule = [
        SimpleNamespace(
            job_id="quarter_hour_job",
            job_label="Quarter hour",
            description="Import SCVK vodomeru a konsolidace vodomeru.",
            scheduled_at=datetime(2026, 4, 10, 10, 5, 5),
        )
    ]
    monkeypatch.setattr(
        scheduler_health_service,
        "get_metrics_store",
        lambda *args, **kwargs: fake_store,
    )
    monkeypatch.setattr(
        scheduler_health_service,
        "build_schedule_runs",
        lambda *args, **kwargs: fake_schedule,
    )

    response = scheduler_health_service.collect_scheduler_health()

    assert response.status == "degraded"
    assert response.scheduler_running is True
    assert response.checked_at.tzinfo is not None
    assert response.checked_at.utcoffset() is not None
    job_by_id = {job.id: job for job in response.jobs}
    assert {"daily_job", "quarter_hour_job"}.issubset(job_by_id)
    assert job_by_id["daily_job"].last_status == "error"
    assert job_by_id["quarter_hour_job"].last_status == "success"
    assert [item.job_id for item in response.schedule] == ["quarter_hour_job"]


def test_scheduler_log_route_returns_tail_lines(monkeypatch, tmp_path):
    log_path = tmp_path / "scheduler.log"
    log_path.write_text("\n".join(f"line {index}" for index in range(1, 6)), encoding="utf-8")
    monkeypatch.setattr(scheduler_health, "SCHEDULER_LOG_PATH", log_path)

    response = scheduler_health.get_scheduler_log(
        lines=3,
        current_user=SimpleNamespace(is_admin=True),
    )

    assert response.exists is True
    assert response.path == str(log_path)
    assert response.max_lines == 3
    assert response.lines_returned == 3
    assert response.content == "line 3\nline 4\nline 5"
    assert response.updated_at is not None


def test_scheduler_log_route_can_return_records_since_timestamp(monkeypatch, tmp_path):
    log_path = tmp_path / "scheduler.log"
    log_path.write_text(
        "\n".join(
            [
                "2026-05-14 09:59:50,000 | INFO | core.scheduler.scheduler | old",
                "2026-05-14 10:00:01,000 | INFO | core.scheduler.scheduler | current",
                "continued current",
                "2026-05-14 10:00:02,000 | INFO | core.scheduler.scheduler | next",
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(scheduler_health, "SCHEDULER_LOG_PATH", log_path)

    response = scheduler_health.get_scheduler_log(
        lines=20,
        since=datetime(2026, 5, 14, 10, 0, 1),
        current_user=SimpleNamespace(is_admin=True),
    )

    assert response.exists is True
    assert response.lines_returned == 3
    assert response.content == "\n".join(
        [
            "2026-05-14 10:00:01,000 | INFO | core.scheduler.scheduler | current",
            "continued current",
            "2026-05-14 10:00:02,000 | INFO | core.scheduler.scheduler | next",
        ]
    )


def test_scheduler_log_route_handles_missing_log_file(monkeypatch, tmp_path):
    log_path = tmp_path / "missing-scheduler.log"
    monkeypatch.setattr(scheduler_health, "SCHEDULER_LOG_PATH", log_path)

    response = scheduler_health.get_scheduler_log(
        lines=100,
        current_user=SimpleNamespace(is_admin=True),
    )

    assert response.exists is False
    assert response.path == str(log_path)
    assert response.lines_returned == 0
    assert response.content == ""
    assert response.updated_at is None


def test_scheduler_health_retains_history_without_counting_it_as_current(monkeypatch, tmp_path):
    store = SchedulerMetricsStore(metrics_path=tmp_path / "metrics.json")
    store.mark_scheduler_started()
    store.record_job_error("elektromery_db_import")
    store.record_job_success("SOFTLINK_save_to_database_all")
    monkeypatch.setattr(scheduler_health_service, "get_metrics_store", lambda **kwargs: store)

    response = scheduler_health_service.collect_scheduler_health()
    jobs = {job.id: job for job in response.jobs}
    assert response.status == "ok"
    assert jobs["elektromery_db_import"].is_current is False
    assert jobs["elektromery_db_import"].last_status == "error"
    assert jobs["SOFTLINK_save_to_database_all"].is_current is True
    assert jobs["process_vodomery_branch_limit_prediction_alerts"].is_current is True

    store.record_job_error("process_vodomery_branch_limit_prediction_alerts")
    assert scheduler_health_service.collect_scheduler_health().status == "degraded"
