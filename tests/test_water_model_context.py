from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as Row

from local_monitoring_agents.water_model_context import project_score, read_model_context, summarize_event_history


NOW = datetime(2026, 11, 13, 10, tzinfo=timezone.utc)


def samples():
    score = Row(identifikace="private", date=datetime(2026, 11, 13, 11), actual_value=0.0,
                expected_mean=0.2, expected_p10=0.1, expected_p90=0.3, z_score=-2.0, model_version=2)
    measurement = Row(identifikace="private", delta=0.0, platne=True, reset_detected=False,
                      synthetic=False, time_utc=NOW, interval_minutes=15, gap_detected=False)
    return score, measurement


def test_context_uses_scored_interval_and_marks_its_age():
    score, measurement = samples()
    result = project_score(score, measurement, observed_at=NOW + timedelta(minutes=15))
    assert result["status"] == "available"
    assert result["actual_m3"] == 0 and result["expected_p10_m3"] == 0.1
    assert result["comparison_to_p10_p90"] == "below_range"
    assert result["age_seconds"] == 900 and result["scoring_model_version"] == 2
    assert "private" not in str(result)


def test_changed_or_invalid_source_not_treated_as_model_evidence():
    score, measurement = samples()
    measurement.delta = 1.0
    assert project_score(score, measurement, observed_at=NOW)["status"] == "invalid_measurement_or_score"
    score, measurement = samples()
    measurement.synthetic = True
    assert project_score(score, measurement, observed_at=NOW)["status"] == "invalid_measurement_or_score"


def test_missing_and_ambiguous_scores_remain_unavailable():
    score, measurement = samples()
    event = Row(identifikace="private", last_score_time=score.date)
    class Session:
        def __init__(self, rows): self.rows = rows
        def execute(self, query):
            assert 2 in query.compile().params.values()
            return Row(all=lambda: self.rows)
    key = ("private", score.date)
    assert read_model_context(Session([]), [event], model_version=2, observed_at=NOW)[key]["status"] == "missing"
    assert read_model_context(Session([(score, measurement)] * 2), [event], model_version=2, observed_at=NOW)[key]["status"] == "ambiguous"


def _history_record(minutes_ago, value):
    score, meter = samples()
    meter.time_utc = NOW - timedelta(minutes=minutes_ago)
    meter.delta = score.actual_value = value
    score.date = (meter.time_utc + timedelta(hours=1)).replace(tzinfo=None)
    return score, meter


def test_event_history_compares_all_contiguous_scored_intervals():
    event = Row(identifikace="private", start_time=datetime(2026, 11, 13, 10, 30),
                last_score_time=datetime(2026, 11, 13, 11))
    rows = [_history_record(30, 0.0), _history_record(15, 0.2), _history_record(0, 0.5)]
    result = summarize_event_history(event, rows, observed_at=NOW)
    assert result["status"] == "complete"
    assert result["comparison_counts"] == {"below_range": 1, "within_range": 1, "above_range": 1}
    assert "private" not in str(result)
    assert summarize_event_history(event, [rows[0], rows[2]], observed_at=NOW)["status"] == "partial"


def test_history_truncation_and_ambiguous_boundary_are_visible():
    rows = [_history_record(0, 0.0)]
    event = Row(identifikace="private", start_time=datetime(2026, 10, 1),
                last_score_time=datetime(2026, 11, 13, 11))
    result = summarize_event_history(event, rows, observed_at=NOW)
    assert result["truncated"] is True and result["status"] == "partial"
    event.start_time = event.last_score_time = datetime(2026, 10, 25, 2, 30)
    assert summarize_event_history(event, [], observed_at=NOW)["boundary_time_ambiguous"] is True


def test_changed_measurement_prevents_complete_history():
    event = Row(identifikace="private", start_time=datetime(2026, 11, 13, 11),
                last_score_time=datetime(2026, 11, 13, 11))
    score, meter = _history_record(0, 0.0)
    meter.delta = 5
    result = summarize_event_history(event, [(score, meter)], observed_at=NOW)
    assert result["status"] == "partial" and result["invalid_score_count"] == 1
