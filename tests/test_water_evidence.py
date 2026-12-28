from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as Row

import pytest

from local_monitoring_agents.water_evidence import build_evidence


NOW = datetime(2026, 11, 13, 10, tzinfo=timezone.utc)


def event(version=2):
    return Row(id=17, identifikace="private-meter", model_version=version, event_type="SPIKE",
               severity="HIGH", duration_minutes=60, is_active=True, resolved=False,
               start_time=datetime(2026, 11, 13, 10), last_score_time=datetime(2026, 11, 13, 11),
               resolved_at=None)


def package(events, rules=(), deliveries=(), rows=()):
    return build_evidence(events, rules, deliveries, rows, checked_at=NOW,
                          model_version=2, report_date=date(2026, 11, 12),
                          prediction={"status": "ok", "active_count": 0, "last_checked_at": None})


def test_active_alert_failed_delivery_and_private_data_are_separated():
    rule = Row(id=5, enabled=True, identifikace=None, event_type="SPIKE", severity_min="HIGH",
               min_duration_minutes=30, send_on="ACTIVE", recipient_email="private@example.invalid")
    delivery = Row(event_id=17, rule_id=5, alert_state="ACTIVE_THRESHOLD",
                   recipient_email="private@example.invalid", status="FAILED", error_message="secret")
    result = package([event()], [rule], [delivery])
    alert = result["events"][0]
    assert alert["rule_findings"] == ["delivery_failed"]
    assert alert["delivery_statuses"] == ["FAILED"]
    assert alert["start_at"] == "2026-11-13T09:00:00+00:00"
    assert "private" not in str(result) and "secret" not in str(result)


def test_candidate_model_and_missing_daily_evidence_are_not_misrepresented():
    result = package([event(version=3)])
    assert result["events"] == []
    assert "expected_daily_branches_not_checked" in result["evidence_gaps"]
    assert "measurement_trend_unavailable" in result["evidence_gaps"]


def test_unevaluable_daily_result_remains_unevaluable():
    row = Row(branch_key="private-branch", status="unevaluable", evaluated_at=NOW,
              prediction_absolute_error_percent=None)
    result = package([], rows=[row])
    assert result["daily"][0]["status"] == "unevaluable"
    assert "private-branch" not in str(result)


def test_oversized_input_is_rejected():
    with pytest.raises(ValueError, match="limit"):
        package([event()] * 501)


def test_branch_history_uses_event_time_and_same_alias_as_daily_result():
    from services.api.services.vodomery import BranchHistoryMembershipRow

    configs = [Row(key="branch-private-a", billing_ident="billing-a"),
               Row(key="branch-private-b", billing_ident="billing-b")]
    boundary = datetime(2026, 11, 13, 11)
    history = [BranchHistoryMembershipRow("branch-private-a", "private-meter", datetime(2026, 1, 1), boundary, 0),
               BranchHistoryMembershipRow("branch-private-b", "private-meter", boundary, None, 0)]
    daily = [Row(branch_key="branch-private-b", status="within_limit", evaluated_at=NOW,
                 prediction_absolute_error_percent=None)]
    result = build_evidence([event()], [], [], daily, checked_at=NOW, model_version=2,
                            report_date=date(2026, 11, 12), prediction={},
                            branch_configs=configs, history_rows=history)
    assert result["events"][0]["branches"] == [{"branch": "branch-2", "role": "member"}]
    assert result["events"][0]["branch_at"] == "2026-11-13T10:00:00+00:00"
    assert next(item for item in result["daily"] if item["status"] == "within_limit")["branch"] == "branch-2"
    assert "private" not in str(result)
    assert "event_branch_mapping_incomplete" not in result["evidence_gaps"]


def test_unknown_membership_does_not_guess_a_branch():
    result = build_evidence([event()], [], [], [], checked_at=NOW, model_version=2,
                            report_date=date(2026, 11, 12), prediction={},
                            branch_configs=[Row(key="x", billing_ident="billing")], history_rows=[])
    assert result["events"][0]["branches"] == []
    assert result["events"][0]["branch_status"] == "unresolved"
    assert "event_branch_mapping_incomplete" in result["evidence_gaps"]


def test_expected_branches_include_missing_without_fabricating_result():
    configs = [Row(key="A", billing_ident="x"), Row(key="B", billing_ident="y")]
    row = Row(branch_key="A", status="unevaluable", evaluated_at=NOW,
              prediction_absolute_error_percent=None, report_date=date(2026, 11, 12))
    result = build_evidence([], [], [], [row], checked_at=NOW, model_version=2,
                            report_date=date(2026, 11, 12), prediction={}, branch_configs=configs)
    assert [item["status"] for item in result["daily"]] == ["unevaluable", "missing"]
    assert result["daily"][1]["evaluated_at"] is None
    assert result["daily_expected_basis"] == "current_report_configuration"
    assert "daily_results_missing" in result["evidence_gaps"]
    assert "historical_rule_state_unavailable" in result["evidence_gaps"]


def test_daily_rows_from_other_day_and_duplicates_are_rejected():
    row = Row(branch_key="A", status="within_limit", evaluated_at=NOW,
              prediction_absolute_error_percent=None, report_date=date(2026, 11, 11))
    with pytest.raises(ValueError, match="date mismatch"):
        package([], rows=[row])
    with pytest.raises(ValueError, match="duplicate daily"):
        package([], rows=[row, row])


def test_event_includes_its_model_context_without_exposing_identifier():
    data = build_evidence([event()], [], [], [], checked_at=NOW, model_version=2,
                          report_date=date(2026, 11, 12), prediction={},
                          model_context={("private-meter", datetime(2026, 11, 13, 11)): {
                              "status": "available", "actual_m3": 0.0, "expected_mean_m3": 0.2}})
    assert data["events"][0]["usual_behavior"]["expected_mean_m3"] == 0.2
    assert "model_context_incomplete" not in data["evidence_gaps"]
    assert "private-meter" not in str(data)


def test_active_event_gets_historical_baseline_or_an_explicit_gap():
    params = dict(checked_at=NOW, model_version=2, report_date=date(2026, 11, 12), prediction={})
    absent = build_evidence([event()], [], [], [], **params)
    assert "historical_baseline_unavailable" in absent["evidence_gaps"]
    present = build_evidence([event()], [], [], [], historical_baselines={17: {
        "status": "available", "coverage": "unverified", "groups": []}}, **params)
    assert "historical_baseline_unavailable" not in present["evidence_gaps"]
    assert present["events"][0]["historical_baseline"]["coverage"] == "unverified"
