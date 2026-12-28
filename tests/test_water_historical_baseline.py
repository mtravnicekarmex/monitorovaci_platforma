from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as Row

from local_monitoring_agents.water_historical_baseline import project_groups, read_historical_baselines


NOW = datetime(2026, 11, 13, 10, tzinfo=timezone.utc)


def test_aggregates_use_duration_weighted_rates_and_expose_exclusions():
    row = Row(weekday=5, period="day", total_count=5, valid_count=4, sample_days=2,
              valid_minutes=120, actual_total=4.0, expected_total=6.0,
              first_at=datetime(2026, 10, 1), last_at=datetime(2026, 11, 1))
    result = project_groups([row], start=datetime(2026, 8, 1), end=datetime(2026, 11, 1), version=2)
    assert result["status"] == "available" and result["coverage"] == "unverified"
    assert result["groups"][0]["actual_m3_per_hour"] == 2.0
    assert result["groups"][0]["expected_m3_per_hour"] == 3.0
    assert result["groups"][0]["rejected_count"] == 1


def test_baseline_excludes_event_period_and_does_not_expose_meter_name():
    event = Row(id=8, identifikace="private", is_active=True, start_time=datetime(2026, 11, 12, 11))
    class Session:
        def execute(self, query, params):
            assert params["end_at"] == event.start_time
            assert params["start_at"] == event.start_time - timedelta(days=90)
            assert params["version"] == 2
            return Row(all=lambda: [])
    result = read_historical_baselines(Session(), [event], model_version=2, observed_at=NOW)
    assert result[8]["status"] == "unavailable"
    assert "private" not in str(result)


def test_ambiguous_start_is_not_given_a_hypothetical_history():
    event = Row(id=1, identifikace="private", is_active=True, start_time=datetime(2026, 10, 25, 2, 30))
    result = read_historical_baselines(None, [event], model_version=2, observed_at=NOW)
    assert result[1]["reason"] == "event_start_invalid_or_ambiguous"


def test_many_cases_are_bounded_without_database_queries():
    events = [Row(id=i, identifikace=str(i), is_active=True, start_time=datetime(2026, 11, 12, 11))
              for i in range(21)]
    result = read_historical_baselines(None, events, model_version=2, observed_at=NOW)
    assert len(result) == 21
    assert all(item["reason"] == "case_limit_exceeded" for item in result.values())
