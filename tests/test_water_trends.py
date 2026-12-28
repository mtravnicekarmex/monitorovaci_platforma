from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as Row

from local_monitoring_agents.water_trends import _window, summarize_meter


NOW = datetime(2026, 11, 13, 12, tzinfo=timezone.utc)


def reading(end, delta=1, valid=True, reset=False):
    return Row(time_utc=end, interval_minutes=60, delta=delta, platne=valid, reset_detected=reset)


def test_eight_complete_windows_and_age():
    rows = [reading(NOW - timedelta(hours=i)) for i in range(192)]
    result = summarize_meter(rows, observed_at=NOW + timedelta(minutes=10))
    assert result["status"] == "complete"
    assert result["age_seconds"] == 600
    assert len(result["windows"]) == 8
    assert all(w["consumption_m3"] == 24 for w in result["windows"])


def test_gap_and_duplicate_never_produce_a_total():
    rows = [reading(NOW - timedelta(hours=i)) for i in range(24)]
    missing = summarize_meter(rows[:-1], observed_at=NOW)
    assert missing["windows"][0] == {"start_at": (NOW - timedelta(days=1)).isoformat(),
        "end_at": NOW.isoformat(), "status": "incomplete", "consumption_m3": None}
    duplicate = summarize_meter(rows + [rows[0]], observed_at=NOW)
    assert duplicate["windows"][0]["consumption_m3"] is None


def test_invalid_or_reset_measurement_is_not_zero_consumption():
    rows = [reading(NOW - timedelta(hours=i)) for i in range(24)]
    rows[3] = reading(NOW - timedelta(hours=3), valid=False)
    assert summarize_meter(rows, observed_at=NOW)["windows"][0]["status"] == "incomplete"
    rows[3] = reading(NOW - timedelta(hours=3), reset=True)
    assert summarize_meter(rows, observed_at=NOW)["windows"][0]["consumption_m3"] is None


def test_no_measurements_are_unavailable():
    assert summarize_meter([], observed_at=NOW)["status"] == "unavailable"


def test_interval_crossing_window_boundary_is_proportional():
    row = Row(time_utc=NOW + timedelta(minutes=30), interval_minutes=60, delta=2,
              platne=True, reset_detected=False)
    result = _window([row], NOW - timedelta(minutes=30), NOW)
    assert result == {"status": "complete", "consumption_m3": 1.0}
