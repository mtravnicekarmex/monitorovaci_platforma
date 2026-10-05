import datetime
import sys
import warnings
from pathlib import Path

import pandas as pd
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1]))

from services.api.services.vodomery import (
    BranchDashboardConfig,
    BranchHistoryMembershipRow,
    _aggregate_hourly_branch_values,
    _allocate_interval_values_to_segments,
    _build_branch_billing_payload,
    _build_atomic_time_segments,
    _load_archived_prediction_profiles,
    _load_branch_archived_prediction_rows,
    _load_branch_history_membership_rows,
    _load_branch_unavailable_prediction_identifiers,
    _load_current_prediction_profiles,
    _prepare_branch_measurements,
    _resolve_branch_membership_from_history_at,
    _resolve_branch_segments_from_history,
    _serialize_dataframe_rows,
)
from services.api.services import vodomery as vodomery_service


class _FakeMappingResult:
    def __init__(self, rows):
        self._rows = rows

    def mappings(self):
        return self

    def all(self):
        return self._rows


class _FakeArchiveSession:
    def __init__(self, rows):
        self.rows = rows
        self.statement = None
        self.params = None

    def execute(self, statement, params):
        self.statement = statement
        self.params = params
        return _FakeMappingResult(self.rows)


class _FakeRowResult:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class _FakeConnection:
    def __init__(self, rows):
        self.rows = rows
        self.statement = None
        self.params = None

    def execute(self, statement, params):
        self.statement = statement
        self.params = params
        return _FakeRowResult(self.rows)


class _FakeBranchOverviewConnection:
    def __init__(self, *, branch_history_rows=(), measurement_rows=(), prediction_rows=(), decision_rows=()):
        self.branch_history_rows = list(branch_history_rows)
        self.measurement_rows = list(measurement_rows)
        self.prediction_rows = list(prediction_rows)
        self.decision_rows = list(decision_rows)
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, statement, params):
        sql = str(statement)
        self.calls.append((sql, params))
        if "monitoring.historie_vetvi_scvk" in sql:
            return _FakeRowResult(self.branch_history_rows)
        if 'monitoring."Mereni_vodomery_vse"' in sql:
            return _FakeRowResult(self.measurement_rows)
        if "monitoring.prediction_profile_snapshots" in sql:
            return _FakeRowResult(self.prediction_rows)
        if "monitoring.prediction_selected_model_snapshots" in sql:
            return _FakeRowResult(self.decision_rows)
        raise AssertionError(f"Unexpected SQL in branch overview test: {sql}")


class _FakeEngine:
    def __init__(self, connection):
        self.connection = connection

    def connect(self):
        return self.connection


def test_load_archived_prediction_profiles_returns_overlapping_validity_metadata():
    period_start = datetime.datetime(2026, 1, 5)
    period_end = datetime.datetime(2026, 1, 12)
    base_row = {
        "forecast_period_start": period_start,
        "forecast_period_end": period_end,
        "archive_source": "historical_backfill",
        "archive_version": 1,
        "selection_run_id": 42,
        "model_version": 2,
        "model_key": "adaptive_strategy",
        "interval_minutes": 15,
        "day_of_week": 0,
        "slot": 8,
        "expected_mean": 1.25,
        "expected_median": 1.0,
        "expected_p10": None,
        "expected_p90": 2.0,
        "expected_std": 0.5,
        "sample_size": 10,
        "created_at": datetime.datetime(2026, 7, 1),
        "id": 2,
    }
    older_duplicate = {
        **base_row,
        "archive_version": 0,
        "expected_mean": 99.0,
        "created_at": datetime.datetime(2026, 6, 1),
        "id": 1,
    }
    session = _FakeArchiveSession([base_row, older_duplicate])

    rows = _load_archived_prediction_profiles(
        session,
        identifikace="L1_V1",
        start_date=datetime.date(2026, 1, 6),
        end_date=datetime.date(2026, 1, 7),
    )

    assert session.params == {
        "identifikace": "L1_V1",
        "range_start": datetime.datetime(2026, 1, 6),
        "range_end": datetime.datetime(2026, 1, 8),
    }
    assert "forecast_period_start <" in str(session.statement)
    assert "selection_mode = 'active'" in str(session.statement)
    assert len(rows) == 1
    assert rows[0] == {
        "interval_minutes": 15,
        "day_of_week": 0,
        "slot": 8,
        "expected_mean": 1.25,
        "expected_median": 1.0,
        "expected_p10": None,
        "expected_p90": 2.0,
        "expected_std": 0.5,
        "sample_size": 10,
        "model_version": 2,
        "model_key": "adaptive_strategy",
        "valid_from": period_start,
        "valid_to": period_end,
        "archive_source": "historical_backfill",
        "selection_run_id": 42,
    }


def test_load_current_prediction_profiles_prefers_period_active_snapshot(monkeypatch):
    older_rows = [
        {
            "model_version": 3,
            "expected_mean": 9.0,
            "valid_from": datetime.datetime(2026, 7, 20, 4, 10),
            "valid_to": datetime.datetime(2026, 7, 27, 4, 10),
        }
    ]
    expected_rows = [
        {
            "model_version": 5,
            "expected_mean": 1.25,
            "valid_from": datetime.datetime(2026, 7, 27),
            "valid_to": datetime.datetime(2026, 8, 3),
        }
    ]
    calls = {}

    def fake_archive(session, *, identifikace, start_date, end_date):
        calls["archive"] = (session, identifikace, start_date, end_date)
        return older_rows + expected_rows

    def fail_global(*args, **kwargs):
        raise AssertionError("Global fallback must not be used when a snapshot exists.")

    monkeypatch.setattr(
        vodomery_service,
        "prague_now_naive",
        lambda: datetime.datetime(2026, 7, 27, 8, 0),
    )
    monkeypatch.setattr(
        vodomery_service,
        "_load_archived_prediction_profiles",
        fake_archive,
    )
    monkeypatch.setattr(
        vodomery_service,
        "_load_global_prediction_profiles",
        fail_global,
    )
    session = object()

    rows = _load_current_prediction_profiles(
        session,
        identifikace="I_V1",
    )

    assert rows == expected_rows
    assert calls["archive"] == (
        session,
        "I_V1",
        datetime.date(2026, 7, 27),
        datetime.date(2026, 7, 27),
    )


def test_prediction_profile_result_exposes_insufficient_history(monkeypatch):
    monkeypatch.setattr(
        vodomery_service,
        "load_prediction_profiles",
        lambda *args, **kwargs: [],
    )
    monkeypatch.setattr(
        vodomery_service,
        "prague_now_naive",
        lambda: datetime.datetime(2026, 7, 27, 8, 0),
    )

    class DecisionSession:
        def execute(self, statement, params):
            return _FakeMappingResult(
                [
                    {
                        "forecast_period_start": datetime.datetime(2026, 7, 27),
                        "forecast_period_end": datetime.datetime(2026, 8, 3),
                        "fallback_reason": "insufficient_history",
                    }
                ]
            )

        def close(self):
            pass

    monkeypatch.setattr(
        vodomery_service,
        "get_session_pg",
        lambda: DecisionSession(),
    )

    result = vodomery_service.load_prediction_profile_result(
        object(),
        identifikace="NEW_V1",
        start_date=datetime.date(2026, 7, 27),
        end_date=datetime.date(2026, 8, 2),
    )

    assert result == {
        "prediction_available": False,
        "availability_status": "unavailable",
        "availability_reason": "insufficient_history",
        "rows": [],
    }


def test_prediction_profile_result_fails_when_available_profile_is_missing(monkeypatch):
    monkeypatch.setattr(
        vodomery_service,
        "load_prediction_profiles",
        lambda *args, **kwargs: [],
    )

    class DecisionSession:
        def execute(self, statement, params):
            return _FakeMappingResult(
                [
                    {
                        "forecast_period_start": datetime.datetime(2026, 7, 27),
                        "forecast_period_end": datetime.datetime(2026, 8, 3),
                        "fallback_reason": "none",
                    }
                ]
            )

        def close(self):
            pass

    monkeypatch.setattr(
        vodomery_service,
        "get_session_pg",
        lambda: DecisionSession(),
    )

    with pytest.raises(RuntimeError, match="missing its profile"):
        vodomery_service.load_prediction_profile_result(
            object(),
            identifikace="BROKEN_V1",
            start_date=datetime.date(2026, 7, 27),
            end_date=datetime.date(2026, 8, 2),
        )


def test_branch_unavailable_lookup_uses_latest_period_decision():
    connection = _FakeConnection(
        [
            ("NEW_V1", "insufficient_history"),
            ("READY_V1", "none"),
        ]
    )

    unavailable = _load_branch_unavailable_prediction_identifiers(
        connection,
        identifiers=("NEW_V1", "READY_V1"),
        day_start=datetime.datetime(2026, 7, 27),
        day_end=datetime.datetime(2026, 7, 28),
    )

    assert unavailable == {"NEW_V1"}
    assert "DISTINCT ON (identifier)" in str(connection.statement)
    assert "forecast_period_start DESC" in str(connection.statement)


def test_serialize_dataframe_rows_converts_object_nan_to_none():
    rows = _serialize_dataframe_rows(
        pd.DataFrame(
            [
                {
                    "identifikace": "A_V1",
                    "branch_reconnection_note": float("nan"),
                }
            ]
        )
    )

    assert rows == [
        {
            "identifikace": "A_V1",
            "branch_reconnection_note": None,
        }
    ]


def test_load_current_prediction_profiles_falls_back_to_global(monkeypatch):
    fallback_rows = [{"model_version": 3, "expected_mean": 2.5}]
    calls = {}

    monkeypatch.setattr(
        vodomery_service,
        "prague_now_naive",
        lambda: datetime.datetime(2026, 7, 27, 8, 0),
    )
    monkeypatch.setattr(
        vodomery_service,
        "_load_archived_prediction_profiles",
        lambda *args, **kwargs: [],
    )

    def fake_global(session, *, identifikace):
        calls["global"] = (session, identifikace)
        return fallback_rows

    monkeypatch.setattr(
        vodomery_service,
        "_load_global_prediction_profiles",
        fake_global,
    )
    session = object()

    rows = _load_current_prediction_profiles(
        session,
        identifikace="B_V4",
    )

    assert rows == fallback_rows
    assert calls["global"] == (session, "B_V4")


def test_load_branch_archived_prediction_rows_uses_active_per_identifier_period_snapshots():
    rows = [
        ("A", 15, 0, 8, 1.25, 2),
        ("B", 15, 0, 8, 2.5, 3),
    ]
    connection = _FakeConnection(rows)
    day_start = datetime.datetime(2026, 1, 6)
    day_end = datetime.datetime(2026, 1, 7)

    result = _load_branch_archived_prediction_rows(
        connection,
        identifiers=("A", "B"),
        day_start=day_start,
        day_end=day_end,
    )

    assert result == rows
    assert connection.params == {
        "identifiers": ["A", "B"],
        "day_start": day_start,
        "day_end": day_end,
    }
    sql = str(connection.statement)
    assert "monitoring.prediction_profile_snapshots" in sql
    assert "selection_mode = 'active'" in sql
    assert "forecast_period_start <" in sql
    assert "forecast_period_end >" in sql
    assert "DISTINCT ON" in sql
    assert "archive_version DESC" in sql
    assert "vodomery_anomaly_profiles" not in sql


def test_load_branch_archived_prediction_rows_skips_database_for_no_devices():
    connection = _FakeConnection([])

    result = _load_branch_archived_prediction_rows(
        connection,
        identifiers=(),
        day_start=datetime.datetime(2026, 1, 6),
        day_end=datetime.datetime(2026, 1, 7),
    )

    assert result == []
    assert connection.statement is None


def test_load_branch_day_overview_marks_missing_prediction_snapshot_unavailable(monkeypatch):
    target_date = datetime.date(2026, 1, 6)
    branch_config = BranchDashboardConfig(
        key="TEST_BRANCH",
        title="Test branch",
        billing_ident="BILLING_V1",
        daily_limit=10.0,
        intervals=(
            (
                datetime.datetime(2026, 1, 6, 0, 0, 0),
                datetime.datetime(2026, 1, 6, 23, 59, 59),
                ["LEGACY_ONLY"],
            ),
        ),
        membership_resolver=lambda _moment: ["LEGACY_ONLY"],
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "TEST_BRANCH",
                "A_V1",
                datetime.datetime(2026, 1, 6, 0, 0),
                datetime.datetime(2026, 1, 7, 0, 0),
                1,
            ),
        ],
        measurement_rows=[],
        prediction_rows=[],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (branch_config,))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )

    assert len(payloads) == 1
    branch = payloads[0]
    assert branch["expected_total"] is None
    assert branch["expected_end_of_day"] is None
    assert branch["remaining_to_limit"] is None
    assert branch["expected_vs_limit"] is None
    assert all(row["ocekavana_spotreba"] is None for row in branch["hourly_rows"])
    assert branch["device_consumption_rows"] == [
        {
            "identifikace": "A_V1",
            "start_value": None,
            "end_value": None,
            "spotreba": 0.0,
            "ocekavana_spotreba": None,
            "odchylka_od_ocekavani_procent": None,
            "branch_reconnection_note": None,
            "podil_procent": 0.0,
        }
    ]


def test_load_branch_day_overview_keeps_hourly_prediction_available_in_15_minute_view(monkeypatch):
    target_date = datetime.date(2026, 1, 6)
    branch_config = BranchDashboardConfig(
        key="TEST_BRANCH",
        title="Test branch",
        billing_ident=None,
        daily_limit=30.0,
        intervals=(),
        membership_resolver=lambda _moment: [],
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "TEST_BRANCH",
                "A_V1",
                datetime.datetime(2026, 1, 6, 0, 0),
                datetime.datetime(2026, 1, 7, 0, 0),
                1,
            ),
        ],
        prediction_rows=[
            ("A_V1", 60, target_date.weekday(), slot, 1.0, 1)
            for slot in range(24)
        ],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (branch_config,))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )

    branch = payloads[0]
    rows_by_date = {row["date"]: row for row in branch["hourly_rows"]}

    assert branch["expected_total"] == 24.0
    assert branch["expected_end_of_day"] == 24.0
    assert branch["remaining_to_limit"] == 6.0
    assert branch["expected_vs_limit"] == -6.0
    assert rows_by_date[datetime.datetime(2026, 1, 6, 0, 0)]["ocekavana_spotreba"] == 0.25
    assert rows_by_date[datetime.datetime(2026, 1, 6, 0, 45)]["ocekavana_spotreba"] == 0.25
    assert rows_by_date[datetime.datetime(2026, 1, 6, 23, 45)]["ocekavana_spotreba"] == 0.25
    assert branch["device_consumption_rows"][0]["ocekavana_spotreba"] == 0.0


def test_branch_limit_alert_uses_full_day_prediction_from_15_minute_view(monkeypatch):
    target_date = datetime.date(2026, 1, 6)
    branch_config = BranchDashboardConfig(
        key="TEST_BRANCH",
        title="Test branch",
        billing_ident="SCVK_TEST",
        daily_limit=20.0,
        intervals=(),
        membership_resolver=lambda _moment: [],
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "TEST_BRANCH",
                "A_V1",
                datetime.datetime(2026, 1, 6, 0, 0),
                datetime.datetime(2026, 1, 7, 0, 0),
                1,
            ),
        ],
        prediction_rows=[
            ("A_V1", 60, target_date.weekday(), slot, 1.0, 1)
            for slot in range(24)
        ],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (branch_config,))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )
    branch = payloads[0]
    alerts = vodomery_service.build_branch_limit_projection_alerts(
        payloads,
        target_date=target_date,
    )

    assert len(branch["hourly_rows"]) == 96
    assert branch["expected_end_of_day"] == 24.0
    assert branch["expected_vs_limit"] == 4.0
    assert alerts == [
        vodomery_service.BranchLimitProjectionAlert(
            key="TEST_BRANCH",
            title="Test branch",
            billing_ident="SCVK_TEST",
            target_date=target_date,
            daily_limit=20.0,
            expected_end_of_day=24.0,
            expected_vs_limit=4.0,
            actual_total=0.0,
            last_actual_timestamp=None,
        )
    ]


def test_load_branch_day_overview_adds_comparison_meter_without_changing_branch_total(monkeypatch):
    target_date = datetime.date(2026, 9, 29)
    monkeypatch.setattr(
        vodomery_service,
        "prague_now_naive",
        lambda: datetime.datetime(2026, 9, 30, 10, 0),
    )
    branch_config = BranchDashboardConfig(
        key="SCVK_HE",
        title="HECHT",
        billing_ident="SCVK_HE",
        daily_limit=10.0,
        intervals=(
            (
                datetime.datetime(2026, 9, 29, 0, 0, 0),
                datetime.datetime(2026, 9, 29, 23, 59, 59),
                ["LEGACY_ONLY"],
            ),
        ),
        membership_resolver=lambda _moment: ["LEGACY_ONLY"],
        comparison_meter_ident="L_V1",
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "SCVK_HE",
                "A_V1",
                datetime.datetime(2026, 9, 29, 0, 0),
                datetime.datetime(2026, 9, 30, 0, 0),
                1,
            ),
        ],
        measurement_rows=[
            (datetime.datetime(2026, 9, 29, 0, 15), "A_V1", 101.0, 1.0, True, False, 15),
            (datetime.datetime(2026, 9, 29, 1, 15), "A_V1", 103.0, 2.0, True, False, 15),
            (datetime.datetime(2026, 9, 29, 0, 20), "SCVK_HE", 510.0, 10.0, True, False, 20),
            (datetime.datetime(2026, 9, 29, 1, 0), "SCVK_HE", 517.0, 7.0, True, False, 20),
            (datetime.datetime(2026, 9, 29, 1, 20), "SCVK_HE", 522.0, 12.0, True, False, 20),
            (datetime.datetime(2026, 9, 29, 0, 15), "L_V1", 205.0, 5.0, True, False, 15),
            (datetime.datetime(2026, 9, 29, 1, 15), "L_V1", 211.0, 6.0, True, False, 15),
        ],
        prediction_rows=[],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (branch_config,))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )

    assert len(payloads) == 1
    branch = payloads[0]
    assert branch["actual_total"] == 3.0
    assert branch["last_actual_timestamp"] == datetime.datetime(2026, 9, 29, 1, 15)
    assert branch["last_billing_timestamp"] == datetime.datetime(2026, 9, 29, 1, 20)
    assert branch["last_comparison_timestamp"] == datetime.datetime(2026, 9, 29, 1, 15)
    assert branch["device_consumption_rows"][0]["identifikace"] == "A_V1"
    assert branch["device_consumption_rows"][0]["spotreba"] == 3.0
    assert {row["identifikace"] for row in branch["device_consumption_rows"]} == {"A_V1"}
    measurement_call = next(
        call for call in connection.calls if 'monitoring."Mereni_vodomery_vse"' in call[0]
    )
    assert set(measurement_call[1]["identifiers"]) == {"A_V1", "SCVK_HE", "L_V1"}

    assert len(branch["hourly_rows"]) == 96
    rows_by_date = {row["date"]: row for row in branch["hourly_rows"]}
    first_slot = rows_by_date[datetime.datetime(2026, 9, 29, 0, 0)]
    second_slot = rows_by_date[datetime.datetime(2026, 9, 29, 0, 15)]
    latest_actual_slot = rows_by_date[datetime.datetime(2026, 9, 29, 1, 15)]
    latest_billing_slot = rows_by_date[datetime.datetime(2026, 9, 29, 1, 15)]

    assert first_slot["spotreba"] == 1.0
    assert first_slot["fakturacni_spotreba"] == 7.5
    assert first_slot["fakturacni_kumulovana_spotreba_graf"] == 7.5
    assert first_slot["srovnavaci_vodomer"] == "L_V1"
    assert first_slot["srovnavaci_spotreba"] == 5.0
    assert first_slot["srovnavaci_kumulovana_spotreba"] == 5.0
    assert second_slot["spotreba"] == 0.0
    assert second_slot["fakturacni_spotreba"] == 2.5
    assert second_slot["fakturacni_kumulovana_spotreba_graf"] == 10.0
    assert pd.isna(second_slot["srovnavaci_spotreba"])
    assert pd.isna(second_slot["srovnavaci_kumulovana_spotreba"])
    assert latest_actual_slot["kumulovana_spotreba_graf"] == 3.0
    assert latest_billing_slot["fakturacni_kumulovana_spotreba_graf"] == 29.0
    assert rows_by_date[datetime.datetime(2026, 9, 29, 1, 0)]["srovnavaci_spotreba"] == 6.0
    assert rows_by_date[datetime.datetime(2026, 9, 29, 1, 0)]["srovnavaci_kumulovana_spotreba"] == 11.0


def test_load_branch_day_overview_hides_incomplete_billing_slot_only_for_today(monkeypatch):
    target_date = datetime.date(2026, 9, 29)
    monkeypatch.setattr(
        vodomery_service,
        "prague_now_naive",
        lambda: datetime.datetime(2026, 9, 29, 10, 0),
    )
    branch_config = BranchDashboardConfig(
        key="SCVK_HE",
        title="HECHT",
        billing_ident="SCVK_HE",
        daily_limit=10.0,
        intervals=(),
        membership_resolver=lambda _moment: [],
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "SCVK_HE",
                "A_V1",
                datetime.datetime(2026, 9, 29, 0, 0),
                datetime.datetime(2026, 9, 30, 0, 0),
                1,
            ),
        ],
        measurement_rows=[
            (datetime.datetime(2026, 9, 29, 0, 15), "A_V1", 101.0, 1.0, True, False, 15),
            (datetime.datetime(2026, 9, 29, 0, 20), "SCVK_HE", 510.0, 10.0, True, False, 20),
        ],
        prediction_rows=[],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (branch_config,))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )

    rows_by_date = {row["date"]: row for row in payloads[0]["hourly_rows"]}

    assert rows_by_date[datetime.datetime(2026, 9, 29, 0, 0)]["fakturacni_kumulovana_spotreba_graf"] == 7.5
    assert pd.isna(
        rows_by_date[datetime.datetime(2026, 9, 29, 0, 15)]["fakturacni_kumulovana_spotreba_graf"]
    )


def test_load_branch_day_overview_splits_same_display_slot_by_branch_history(monkeypatch):
    target_date = datetime.date(2026, 9, 30)
    branch_config = BranchDashboardConfig(
        key="SCVK_HE",
        title="HECHT",
        billing_ident="SCVK_HE",
        daily_limit=None,
        intervals=(),
        membership_resolver=lambda _moment: [],
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "SCVK_HE",
                "OLD_V1",
                datetime.datetime(2026, 9, 30, 0, 0),
                datetime.datetime(2026, 9, 30, 7, 40),
                1,
            ),
            (
                "SCVK_HE",
                "NEW_V1",
                datetime.datetime(2026, 9, 30, 7, 40),
                datetime.datetime(2026, 10, 1, 0, 0),
                1,
            ),
        ],
        measurement_rows=[
            (datetime.datetime(2026, 9, 30, 7, 45), "OLD_V1", 103.0, 3.0, True, False, 15),
            (datetime.datetime(2026, 9, 30, 7, 45), "NEW_V1", 206.0, 6.0, True, False, 15),
        ],
        prediction_rows=[],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (branch_config,))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )

    branch = payloads[0]
    rows_by_date = {row["date"]: row for row in branch["hourly_rows"]}
    device_rows = {
        row["identifikace"]: row
        for row in branch["device_consumption_rows"]
    }

    assert rows_by_date[datetime.datetime(2026, 9, 30, 7, 30)]["spotreba"] == 4.0
    assert branch["actual_total"] == 4.0
    assert device_rows["OLD_V1"]["spotreba"] == 2.0
    assert device_rows["NEW_V1"]["spotreba"] == 2.0


def test_load_branch_day_overview_marks_device_reconnection_between_branches(monkeypatch):
    target_date = datetime.date(2026, 10, 5)
    hecht_config = BranchDashboardConfig(
        key="SCVK_HE",
        title="HECHT",
        billing_ident="SCVK_HE",
        daily_limit=None,
        intervals=(),
        membership_resolver=lambda _moment: [],
    )
    doktor_pozarni_config = BranchDashboardConfig(
        key="SCVK_DP",
        title="DOKTOR požární voda",
        billing_ident="SCVK_DP",
        daily_limit=None,
        intervals=(),
        membership_resolver=lambda _moment: [],
    )
    connection = _FakeBranchOverviewConnection(
        branch_history_rows=[
            (
                "SCVK_HE",
                "L2-L3_V1",
                datetime.datetime(2026, 9, 30, 7, 40),
                datetime.datetime(2026, 10, 5, 9, 20),
                1,
            ),
            (
                "SCVK_DP",
                "L2-L3_V1",
                datetime.datetime(2026, 10, 5, 9, 20),
                datetime.datetime(2099, 12, 31, 23, 59, 59),
                1,
            ),
        ],
        measurement_rows=[
            (datetime.datetime(2026, 10, 5, 9, 15), "L2-L3_V1", 101.0, 1.0, True, False, 15),
            (datetime.datetime(2026, 10, 5, 9, 30), "L2-L3_V1", 102.0, 1.0, True, False, 15),
        ],
        prediction_rows=[],
        decision_rows=[],
    )
    monkeypatch.setattr(vodomery_service, "BRANCH_DASHBOARD_CONFIGS", (hecht_config, doktor_pozarni_config))
    monkeypatch.setattr(vodomery_service, "ENGINE_PG", _FakeEngine(connection))

    payloads = vodomery_service.load_branch_day_overview(
        vodomery_service.DashboardUserContext(
            username="admin",
            email=None,
            is_admin=True,
            is_active=True,
            allowed_sections=(),
            allowed_pages=(),
            allowed_devices=(),
            last_login_at=None,
            token_version=0,
        ),
        target_date=target_date,
    )

    rows_by_branch = {branch["key"]: branch["device_consumption_rows"] for branch in payloads}
    hecht_device = rows_by_branch["SCVK_HE"][0]
    doktor_pozarni_device = rows_by_branch["SCVK_DP"][0]

    assert hecht_device["branch_reconnection_note"] == (
        "odběrné místo přepojeno na větev DOKTOR požární voda v 09:20 05.10.2026"
    )
    assert doktor_pozarni_device["branch_reconnection_note"] == (
        "odběrné místo přepojeno z větve HECHT v 09:20 05.10.2026"
    )


def test_build_branch_limit_projection_alerts_returns_only_exceeded_limits():
    alerts = vodomery_service.build_branch_limit_projection_alerts(
        [
            {
                "key": "SCVK_HE",
                "title": "HECHT",
                "billing_ident": "SCVK_HE",
                "daily_limit": 10.0,
                "expected_end_of_day": 12.25,
                "expected_vs_limit": 2.25,
                "actual_total": 7.5,
                "last_actual_timestamp": datetime.datetime(2026, 9, 17, 10, 15),
            },
            {
                "key": "SCVK_DV",
                "title": "DOKTOR voda",
                "billing_ident": "SCVK_DV",
                "daily_limit": 8.0,
                "expected_end_of_day": 7.5,
                "expected_vs_limit": -0.5,
                "actual_total": 2.0,
                "last_actual_timestamp": datetime.datetime(2026, 9, 17, 10, 15),
            },
        ],
        target_date=datetime.date(2026, 9, 17),
    )

    assert alerts == [
        vodomery_service.BranchLimitProjectionAlert(
            key="SCVK_HE",
            title="HECHT",
            billing_ident="SCVK_HE",
            target_date=datetime.date(2026, 9, 17),
            daily_limit=10.0,
            expected_end_of_day=12.25,
            expected_vs_limit=2.25,
            actual_total=7.5,
            last_actual_timestamp=datetime.datetime(2026, 9, 17, 10, 15),
        )
    ]


def test_serialize_dataframe_rows_converts_datetime_columns_without_future_warning():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-04-09 10:15:00", None]),
            "value": [1, 2],
        }
    )

    with warnings.catch_warnings():
        warnings.simplefilter("error", FutureWarning)
        rows = _serialize_dataframe_rows(frame)

    assert rows[0]["date"] == datetime.datetime(2026, 4, 9, 10, 15)
    assert isinstance(rows[0]["date"], datetime.datetime)
    assert rows[1]["date"] is None
    assert rows[0]["value"] == 1
    assert rows[1]["value"] == 2


def test_prepare_branch_measurements_zeroes_invalid_rows():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-04-10 10:00:00",
                    "2026-04-10 10:15:00",
                    "2026-04-10 10:30:00",
                ]
            ),
            "identifikace": ["A", "A", "A"],
            "objem": [100.0, 120.0, 100.6],
            "delta": [None, None, 0.6],
            "platne": [True, False, True],
            "reset_detected": [False, False, False],
        }
    )

    prepared = _prepare_branch_measurements(frame)

    assert prepared["spotreba"].tolist() == [0.0, 0.0, 0.6]


def test_aggregate_hourly_branch_values_rounds_numeric_column_without_datetime_warning():
    frame = pd.DataFrame(
        {
            "identifikace": ["A", "A", "B"],
            "hour_bucket": pd.to_datetime(
                [
                    "2026-04-10 10:00:00",
                    "2026-04-10 10:00:00",
                    "2026-04-10 11:00:00",
                ]
            ),
            "spotreba": [0.3333, 0.3333, 1.6666],
        }
    )

    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)
        hourly = _aggregate_hourly_branch_values(frame, value_column="spotreba")

    assert hourly.to_dict(orient="records") == [
        {
            "identifikace": "A",
            "hour_bucket": pd.Timestamp("2026-04-10 10:00:00"),
            "spotreba": 0.667,
        },
        {
            "identifikace": "B",
            "hour_bucket": pd.Timestamp("2026-04-10 11:00:00"),
            "spotreba": 1.667,
        },
    ]


def test_build_atomic_time_segments_keeps_exact_off_grid_branch_boundary():
    segments = _build_atomic_time_segments(
        datetime.datetime(2026, 9, 30, 9, 50),
        datetime.datetime(2026, 9, 30, 10, 0),
        additional_boundaries=(datetime.datetime(2026, 9, 30, 9, 52),),
    )

    assert segments == [
        (
            datetime.datetime(2026, 9, 30, 9, 50),
            datetime.datetime(2026, 9, 30, 9, 52),
        ),
        (
            datetime.datetime(2026, 9, 30, 9, 52),
            datetime.datetime(2026, 9, 30, 9, 55),
        ),
        (
            datetime.datetime(2026, 9, 30, 9, 55),
            datetime.datetime(2026, 9, 30, 10, 0),
        ),
    ]


def test_allocate_interval_values_to_segments_splits_15_minute_row_at_branch_boundary():
    frame = pd.DataFrame(
        {
            "date": [datetime.datetime(2026, 9, 30, 7, 45)],
            "identifikace": ["A_V1"],
            "interval_minutes": [15],
            "spotreba": [3.0],
        }
    )

    allocated = _allocate_interval_values_to_segments(
        frame,
        segments=[
            (
                datetime.datetime(2026, 9, 30, 7, 30),
                datetime.datetime(2026, 9, 30, 7, 40),
            ),
            (
                datetime.datetime(2026, 9, 30, 7, 40),
                datetime.datetime(2026, 9, 30, 7, 45),
            ),
        ],
        value_column="spotreba",
    )

    assert allocated[["segment_start", "segment_end", "display_bucket", "spotreba"]].to_dict(
        orient="records"
    ) == [
        {
            "segment_start": datetime.datetime(2026, 9, 30, 7, 30),
            "segment_end": datetime.datetime(2026, 9, 30, 7, 40),
            "display_bucket": pd.Timestamp("2026-09-30 07:30:00"),
            "spotreba": 2.0,
        },
        {
            "segment_start": datetime.datetime(2026, 9, 30, 7, 40),
            "segment_end": datetime.datetime(2026, 9, 30, 7, 45),
            "display_bucket": pd.Timestamp("2026-09-30 07:30:00"),
            "spotreba": 1.0,
        },
    ]


def test_allocate_interval_values_to_segments_splits_20_minute_row_to_15_minute_buckets():
    frame = pd.DataFrame(
        {
            "date": [datetime.datetime(2026, 9, 30, 7, 40)],
            "identifikace": ["SCVK_HE"],
            "interval_minutes": [20],
            "spotreba": [4.0],
        }
    )

    allocated = _allocate_interval_values_to_segments(
        frame,
        segments=[
            (
                datetime.datetime(2026, 9, 30, 7, 20),
                datetime.datetime(2026, 9, 30, 7, 30),
            ),
            (
                datetime.datetime(2026, 9, 30, 7, 30),
                datetime.datetime(2026, 9, 30, 7, 40),
            ),
        ],
        value_column="spotreba",
    )

    by_bucket = allocated.groupby("display_bucket")["spotreba"].sum().round(3).to_dict()

    assert by_bucket == {
        pd.Timestamp("2026-09-30 07:15:00"): 2.0,
        pd.Timestamp("2026-09-30 07:30:00"): 2.0,
    }


def test_load_branch_history_membership_rows_queries_overlapping_intervals():
    rows = [
        (
            "SCVK_HE",
            "A_V1",
            datetime.datetime(2026, 9, 30, 7, 40),
            None,
            2,
        ),
        (
            "SCVK_HE",
            "L0_V1",
            datetime.datetime(2026, 9, 30, 7, 40),
            None,
            1,
        ),
    ]
    connection = _FakeConnection(rows)
    start_dt = datetime.datetime(2026, 9, 30)
    end_dt = datetime.datetime(2026, 10, 1)

    result = _load_branch_history_membership_rows(
        connection,
        branch_keys=("SCVK_HE", "SCVK_HE"),
        start_dt=start_dt,
        end_dt=end_dt,
    )

    assert result == (
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="A_V1",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=2,
        ),
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="L0_V1",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=1,
        ),
    )
    assert connection.params == {
        "branch_keys": ["SCVK_HE"],
        "start_dt": start_dt,
        "end_dt": end_dt,
    }
    sql = str(connection.statement)
    assert "monitoring.historie_vetvi_scvk" in sql
    assert "valid_from < :end_dt" in sql
    assert "valid_to_exclusive IS NULL" in sql
    assert "valid_to_exclusive > :start_dt" in sql
    assert "ORDER BY branch_key ASC, valid_from ASC, position ASC, identifikace ASC" in sql


def test_load_branch_history_membership_rows_skips_database_without_branch_keys():
    connection = _FakeConnection([])

    result = _load_branch_history_membership_rows(
        connection,
        branch_keys=(),
        start_dt=datetime.datetime(2026, 9, 30),
        end_dt=datetime.datetime(2026, 10, 1),
    )

    assert result == ()
    assert connection.statement is None


def test_resolve_branch_segments_from_history_splits_midday_reconnection():
    rows = (
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="L0_V1",
            valid_from=datetime.datetime(2026, 9, 30, 0, 0),
            valid_to_exclusive=datetime.datetime(2026, 9, 30, 7, 40),
            position=1,
        ),
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="OLD_V1",
            valid_from=datetime.datetime(2026, 9, 30, 0, 0),
            valid_to_exclusive=datetime.datetime(2026, 9, 30, 7, 40),
            position=2,
        ),
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="L0_V1",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=1,
        ),
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="NEW_V1",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=2,
        ),
    )
    start_dt = datetime.datetime(2026, 9, 30, 7, 30)
    end_dt = datetime.datetime(2026, 9, 30, 8, 0)

    segments = _resolve_branch_segments_from_history(
        "SCVK_HE",
        rows,
        start_dt,
        end_dt,
        additional_boundaries=(datetime.datetime(2026, 9, 30, 7, 45),),
        merge_adjacent=False,
    )

    assert segments == [
        (
            datetime.datetime(2026, 9, 30, 7, 30),
            datetime.datetime(2026, 9, 30, 7, 40),
            ("L0_V1", "OLD_V1"),
        ),
        (
            datetime.datetime(2026, 9, 30, 7, 40),
            datetime.datetime(2026, 9, 30, 7, 45),
            ("L0_V1", "NEW_V1"),
        ),
        (
            datetime.datetime(2026, 9, 30, 7, 45),
            datetime.datetime(2026, 9, 30, 8, 0),
            ("L0_V1", "NEW_V1"),
        ),
    ]


def test_resolve_branch_membership_from_history_at_uses_positions_and_open_rows():
    rows = (
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="SECOND",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=2,
        ),
        BranchHistoryMembershipRow(
            branch_key="SCVK_HE",
            identifikace="FIRST",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=1,
        ),
        BranchHistoryMembershipRow(
            branch_key="SCVK_DP",
            identifikace="OTHER_BRANCH",
            valid_from=datetime.datetime(2026, 9, 30, 7, 40),
            valid_to_exclusive=None,
            position=1,
        ),
    )

    assert _resolve_branch_membership_from_history_at(
        "SCVK_HE",
        rows,
        datetime.datetime(2026, 9, 30, 8, 0),
    ) == ("FIRST", "SECOND")
    assert _resolve_branch_membership_from_history_at(
        "SCVK_HE",
        rows,
        datetime.datetime(2026, 9, 30, 7, 39, 59),
    ) == ()


def test_build_branch_billing_payload_allocates_consumption_and_merges_assignments():
    period_start = datetime.datetime(2026, 4, 1, 0, 0, 0)
    midpoint = datetime.datetime(2026, 4, 15, 0, 0, 0)
    period_end = datetime.datetime(2026, 5, 1, 0, 0, 0)
    config = BranchDashboardConfig(
        key="TEST",
        title="Test větev",
        billing_ident="MAIN",
        daily_limit=None,
        intervals=(),
        membership_resolver=lambda _: [],
    )
    effective_segments = [
        (period_start, midpoint, ("A", "B")),
        (midpoint, period_end, ("A", "C")),
    ]
    snapshot_cache = {
        period_start: {"MAIN": 100.0, "A": 10.0, "B": 20.0, "C": 30.0},
        midpoint: {"MAIN": 120.0, "A": 15.0, "B": 24.0, "C": 30.0},
        period_end: {"MAIN": 150.0, "A": 25.0, "B": 24.0, "C": 45.0},
    }

    payload = _build_branch_billing_payload(
        config_item=config,
        start_date=datetime.date(2026, 4, 1),
        end_date=datetime.date(2026, 4, 30),
        period_start=period_start,
        period_end=period_end,
        effective_segments=effective_segments,
        snapshot_cache=snapshot_cache,
    )

    assert payload["billing_consumption"] == 50.0
    assert payload["submeter_consumption_total"] == 34.0
    assert payload["difference"] == 16.0
    assert payload["coverage_percent"] == 68.0
    assert payload["segment_rows"][0]["device_consumptions"] == [
        {"identifikace": "A", "spotreba": 5.0},
        {"identifikace": "B", "spotreba": 4.0},
    ]
    assert payload["segment_rows"][1]["device_consumptions"] == [
        {"identifikace": "A", "spotreba": 10.0},
        {"identifikace": "C", "spotreba": 15.0},
    ]

    assignment_rows = payload["assignment_rows"]
    assert len(assignment_rows) == 3
    row_a = next(row for row in assignment_rows if row["identifikace"] == "A")
    assert row_a["start_time"] == period_start
    assert row_a["end_time"] == datetime.datetime(2026, 4, 30, 23, 59, 59)

    device_rows = {row["identifikace"]: row for row in payload["device_rows"]}
    assert device_rows["A"]["spotreba"] == 15.0
    assert device_rows["A"]["active_segment_count"] == 2
    assert device_rows["A"]["segments_with_data_count"] == 2
    assert device_rows["A"]["segments_without_data_count"] == 0
    assert device_rows["A"]["rozpoctena_fakturacni_spotreba"] == 22.059
    assert device_rows["B"]["spotreba"] == 4.0
    assert device_rows["C"]["spotreba"] == 15.0
