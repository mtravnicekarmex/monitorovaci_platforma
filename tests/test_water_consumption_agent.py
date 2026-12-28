from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

from local_monitoring_agents import consumption
from local_monitoring_agents.consumption_core import merge_check_state


NOW = datetime(2026, 11, 11, 10, 0, tzinfo=timezone.utc)


def test_alert_evaluation_distinguishes_delivery_and_rule_gap():
    event = SimpleNamespace(id=4, identifikace="meter", event_type="SPIKE", severity="HIGH",
                            duration_minutes=60, is_active=True, resolved=False,
                            start_time=(NOW - timedelta(hours=1)).replace(tzinfo=None), resolved_at=None)
    rule = SimpleNamespace(id=8, enabled=True, identifikace=None, event_type="SPIKE",
                           severity_min="HIGH", min_duration_minutes=30, send_on="ACTIVE",
                           recipient_email="private@example.invalid")
    missing = consumption.evaluate_alerts([event], [rule], [], checked_at=NOW)
    assert [item["reason"] for item in missing] == ["delivery_record_missing"]
    failed = SimpleNamespace(event_id=4, rule_id=8, alert_state="ACTIVE_THRESHOLD",
                             recipient_email="private@example.invalid", status="FAILED")
    result = consumption.evaluate_alerts([event], [rule], [failed], checked_at=NOW)
    assert [item["reason"] for item in result] == ["delivery_failed"]
    assert "private@example.invalid" not in str(result)
    gap = consumption.evaluate_alerts([event], [], [], checked_at=NOW)
    assert gap[0]["reason"] == "no_matching_rule"
    assert gap[0]["severity"] == "info"


def test_newer_rule_does_not_create_false_missing_delivery():
    event = SimpleNamespace(id=1, identifikace="meter", event_type="SPIKE", severity="HIGH",
                            duration_minutes=60, is_active=True, resolved=False,
                            start_time=(NOW - timedelta(hours=1)).replace(tzinfo=None), resolved_at=None)
    rule = SimpleNamespace(id=2, enabled=True, identifikace=None, event_type="SPIKE",
                           severity_min="HIGH", min_duration_minutes=30, send_on="ACTIVE",
                           recipient_email="private@example.invalid", created_at=NOW.replace(tzinfo=None),
                           updated_at=NOW.replace(tzinfo=None))
    findings = consumption.evaluate_alerts([event], [rule], [], checked_at=NOW)
    assert [item["reason"] for item in findings] == ["rule_changed_after_event"]


def test_alert_event_query_restricts_to_runtime_model_version():
    query = consumption._alert_event_query(2, NOW.replace(tzinfo=None))
    compiled = query.compile()
    assert "model_version" in str(compiled)
    assert 2 in compiled.params.values()


def test_water_event_time_is_interpreted_as_prague_wall_time():
    assert consumption._prague_wall_time(NOW) == datetime(2026, 11, 11, 11, 0)
    assert consumption._prague_wall_time(datetime(2026, 11, 11, 11, 0)) == datetime(2026, 11, 11, 11, 0)


def test_daily_result_is_not_a_second_email_alert():
    rows = [SimpleNamespace(branch_key="A", status="exceeded", prediction_absolute_error_percent=12),
            SimpleNamespace(branch_key="B", status="unevaluable", prediction_absolute_error_percent=None)]
    findings, counts = consumption.evaluate_daily(rows, report_date=date(2026, 11, 10),
                                                  expected_branches=("A", "B", "C"))
    assert counts == {"within_limit": 0, "exceeded": 1, "unevaluable": 1, "missing": 1,
                      "prediction_error_available": 1}
    assert {item["reason"] for item in findings} == {
        "daily_limit_exceeded", "daily_unevaluable", "daily_result_missing"}
    assert next(item for item in findings if item["reason"] == "daily_limit_exceeded")["severity"] == "info"


def test_record_check_is_idempotent_and_source_failure_preserves_finding(monkeypatch, tmp_path):
    state_file = tmp_path / "water" / "state.json"
    finding = consumption._finding("quarter_hour", "4", "delivery_failed")
    monkeypatch.setattr(consumption, "_read_source", lambda *args: ([finding], {"event_count": 1}))
    first = consumption.record_check("quarter_hour", "run-1", checked_at=NOW, state_file=state_file,
                                     successful=True)
    again = consumption.record_check("quarter_hour", "run-1", checked_at=NOW, state_file=state_file,
                                     successful=True)
    assert first == again
    assert len(again["transitions"]) == 1
    failed = consumption.record_check("quarter_hour", "run-2", checked_at=NOW + timedelta(minutes=15),
                                      state_file=state_file, successful=False)
    assert {item["reason"] for item in failed["findings"]} == {"delivery_failed", "source_failed"}
    assert len(failed["transitions"]) == 2


def test_dashboard_rejects_unapproved_state_content(tmp_path):
    state_file = tmp_path / "state.json"
    state_file.write_text('{"contract_version":1,"checks":{},"findings":[{"kind":"quarter_hour","reason":"raw_token","severity":"degraded","key":"secret"}],"transitions":[]}', encoding="utf-8")
    snapshot = consumption.dashboard_snapshot(state_file=state_file, checked_at=NOW)
    assert snapshot["status"] == "error"
    assert snapshot["evidence_gaps"] == ["state_invalid"]
    assert "secret" not in str(snapshot)


def test_scheduler_hook_uses_completed_run_and_previous_prague_day(monkeypatch):
    from core.scheduler import scheduler

    calls = []
    monkeypatch.setattr(consumption, "record_check", lambda *args, **kwargs: calls.append((args, kwargs)))
    scheduled = datetime(2026, 11, 11, 6, 0, tzinfo=consumption.PRAGUE)
    scheduler._run_consumption_supervision(
        SimpleNamespace(job_id="daily_vodomery_branch_report_job", scheduled_run_time=scheduled),
        successful=True,
    )
    assert calls[0][0][0] == "daily"
    assert calls[0][1]["report_date"] == date(2026, 11, 10)
    assert calls[0][1]["successful"] is True


def test_prediction_summary_exposes_only_aggregate(tmp_path):
    state = tmp_path / "prediction.json"
    state.write_text('{"active":{"2026-11-11|meter-private":{"notified_at":"2026-11-11T08:00:00+01:00"},"2026-11-10|old":{}},"last_target_date":"2026-11-11","last_checked_at":"2026-11-11T09:00:00+01:00"}', encoding="utf-8")
    result = consumption._prediction_summary(state, observed_at=NOW - timedelta(hours=1, minutes=50))
    assert result == {"status": "ok", "active_count": 1,
                      "last_checked_at": "2026-11-11T08:00:00+00:00"}
    assert "meter-private" not in str(result)
    stale = consumption._prediction_summary(state, observed_at=NOW + timedelta(hours=1))
    assert stale["status"] == "prediction_state_stale"


def test_source_read_failure_is_visible_without_raw_error(monkeypatch, tmp_path):
    def failed_read(*args):
        raise ValueError("private database detail")

    monkeypatch.setattr(consumption, "_read_source", failed_read)
    state = consumption.record_check("quarter_hour", "run-1", successful=True,
                                     checked_at=NOW, state_file=tmp_path / "state.json")
    assert state["checks"]["quarter_hour"]["successful"] is False
    assert state["findings"][0]["reason"] == "source_unavailable"
    assert "private database detail" not in str(state)


def test_daily_finding_survives_bounded_quarter_hour_update():
    daily = consumption._finding("daily", "branch", "daily_unevaluable")
    daily["first_seen_at"] = NOW.isoformat()
    daily["last_seen_at"] = NOW.isoformat()
    state = {"contract_version": 1, "checks": {}, "findings": [daily], "transitions": []}
    quarter = [consumption._finding("quarter_hour", str(i), "no_matching_rule", severity="info")
               for i in range(100)]
    updated = merge_check_state(state, kind="quarter_hour", run_id="run-1", checked_at=NOW,
                                successful=True, counts={}, findings=quarter,
                                max_findings=consumption.MAX_FINDINGS,
                                max_transitions=consumption.MAX_TRANSITIONS)
    assert any(item["kind"] == "daily" for item in updated["findings"])
