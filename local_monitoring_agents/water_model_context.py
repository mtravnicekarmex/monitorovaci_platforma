"""Read stored active scoring results for an alert's last scored interval."""
from collections import defaultdict
from datetime import timedelta, timezone
import math

from sqlalchemy import and_, or_, select, tuple_

from local_monitoring_agents.consumption import _prague_wall_time
from moduly.mereni.vodomery.database.models import Mereni_vodomery, VodomeryAnomalyScore

MAX_EVENT_DAYS = 7
MAX_HISTORY_ROWS = 100_000


def project_score(score, measurement, *, observed_at):
    values = (score.actual_value, score.expected_mean, score.expected_p10,
              score.expected_p90, score.z_score, measurement.delta)
    if any(value is None or not math.isfinite(value) for value in values):
        return {"status": "invalid_measurement_or_score"}
    if (measurement.identifikace != score.identifikace or score.expected_p10 > score.expected_p90
            or measurement.platne is not True or measurement.reset_detected is not False
            or measurement.synthetic is not False or measurement.time_utc is None
            or measurement.time_utc.utcoffset() is None or not measurement.interval_minutes
            or measurement.interval_minutes <= 0
            or not math.isclose(score.actual_value, measurement.delta, rel_tol=1e-9, abs_tol=1e-9)):
        return {"status": "invalid_measurement_or_score"}
    stamp = measurement.time_utc.astimezone(timezone.utc)
    if stamp > observed_at:
        return {"status": "future_measurement"}
    comparison = ("below_range" if score.actual_value < score.expected_p10 else
                  "above_range" if score.actual_value > score.expected_p90 else "within_range")
    return {"status": "available", "measurement_at": stamp.isoformat(),
            "age_seconds": (observed_at - stamp).total_seconds(),
            "interval_minutes": measurement.interval_minutes,
            "actual_m3": score.actual_value, "expected_mean_m3": score.expected_mean,
            "expected_p10_m3": score.expected_p10, "expected_p90_m3": score.expected_p90,
            "comparison_to_p10_p90": comparison, "z_score": score.z_score,
            "scoring_model_version": score.model_version,
            "gap_detected": measurement.gap_detected is True}


def read_model_context(session, events, *, model_version, observed_at):
    pairs = sorted({(e.identifikace, _prague_wall_time(e.last_score_time)) for e in events if e.last_score_time})
    if not pairs:
        return {}
    score, meter = VodomeryAnomalyScore, Mereni_vodomery
    query = (select(score, meter).join(meter, meter.id == score.measurement_id)
             .where(score.model_version == model_version, tuple_(score.identifikace, score.date).in_(pairs))
             .limit(1001))
    rows = session.execute(query).all()
    if len(rows) > 1000:
        return {pair: {"status": "too_many_results"} for pair in pairs}
    grouped = defaultdict(list)
    for score_row, measurement in rows:
        grouped[(score_row.identifikace, _prague_wall_time(score_row.date))].append((score_row, measurement))
    result = {}
    for pair in pairs:
        matches = grouped[pair]
        if not matches:
            result[pair] = {"status": "missing"}
        elif len(matches) != 1:
            result[pair] = {"status": "ambiguous"}
        else:
            result[pair] = project_score(*matches[0], observed_at=observed_at)
    return result


def _ambiguous_wall(value):
    from local_monitoring_agents.consumption import PRAGUE
    return value.replace(tzinfo=PRAGUE, fold=0).utcoffset() != value.replace(tzinfo=PRAGUE, fold=1).utcoffset()


def summarize_event_history(event, records, *, observed_at):
    """Compare scored intervals over at most seven days of one alert.

    Coverage is complete only when both source boundaries are represented and
    all scored measurement intervals between them are valid and contiguous.
    """
    if event.start_time is None or event.last_score_time is None:
        return {"status": "unavailable", "reason": "event_time_missing"}
    start = _prague_wall_time(event.start_time)
    end = _prague_wall_time(event.last_score_time)
    if end < start:
        return {"status": "unavailable", "reason": "event_time_invalid"}
    bounded_start = max(start, end - timedelta(days=MAX_EVENT_DAYS))
    truncated = bounded_start != start
    selected = [(score, meter) for score, meter in records
                if score.identifikace == event.identifikace and bounded_start <= _prague_wall_time(score.date) <= end]
    valid = []
    invalid_count = 0
    for score, meter in selected:
        fact = project_score(score, meter, observed_at=observed_at)
        if fact["status"] != "available" or fact["gap_detected"]:
            invalid_count += 1
        else:
            valid.append((score, meter, fact))
    valid.sort(key=lambda item: item[1].time_utc)
    counts = {"below_range": 0, "within_range": 0, "above_range": 0}
    for _, _, fact in valid:
        counts[fact["comparison_to_p10_p90"]] += 1
    boundary_ambiguous = _ambiguous_wall(bounded_start) or _ambiguous_wall(end)
    local_dates = [_prague_wall_time(score.date) for score, _, _ in valid]
    complete = bool(valid) and not truncated and not invalid_count and not boundary_ambiguous
    complete = complete and local_dates[0] == start and local_dates[-1] == end and len(set(local_dates)) == len(local_dates)
    for prior, current in zip(valid, valid[1:]):
        prior_end = prior[1].time_utc.astimezone(timezone.utc)
        current_end = current[1].time_utc.astimezone(timezone.utc)
        if current_end - timedelta(minutes=current[1].interval_minutes) != prior_end:
            complete = False
    return {"status": "complete" if complete else "partial" if selected else "unavailable",
            "basis": "active_scoring_model", "scope": "event_last_7_days_max",
            "event_start_local": start.isoformat(), "event_end_local": end.isoformat(),
            "truncated": truncated, "boundary_time_ambiguous": boundary_ambiguous,
            "matched_score_count": len(selected), "valid_score_count": len(valid),
            "invalid_score_count": invalid_count, "comparison_counts": counts}


def read_event_histories(session, events, *, model_version, observed_at):
    """Read bounded model outputs; never re-score or modify the source."""
    ranges = {}
    for event in events:
        if event.start_time is None or event.last_score_time is None:
            continue
        start, end = _prague_wall_time(event.start_time), _prague_wall_time(event.last_score_time)
        if end < start:
            continue
        start = max(start, end - timedelta(days=MAX_EVENT_DAYS))
        old = ranges.get(event.identifikace)
        ranges[event.identifikace] = (min(start, old[0]), max(end, old[1])) if old else (start, end)
    if not ranges:
        return {}
    score, meter = VodomeryAnomalyScore, Mereni_vodomery
    filters = [and_(score.identifikace == key, score.date >= start, score.date <= end)
               for key, (start, end) in ranges.items()]
    query = (select(score, meter).join(meter, meter.id == score.measurement_id)
             .where(score.model_version == model_version, or_(*filters)).limit(MAX_HISTORY_ROWS + 1))
    rows = session.execute(query).all()
    if len(rows) > MAX_HISTORY_ROWS:
        return {event.id: {"status": "unavailable", "reason": "history_limit_exceeded"} for event in events}
    grouped = defaultdict(list)
    for score_row, measurement in rows:
        grouped[score_row.identifikace].append((score_row, measurement))
    return {event.id: summarize_event_history(event, grouped[event.identifikace], observed_at=observed_at)
            for event in events}
