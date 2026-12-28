"""Read-only, compact summaries of historical active-model scores."""
from datetime import timedelta
import math

from sqlalchemy import text

from local_monitoring_agents.consumption import _prague_wall_time
from local_monitoring_agents.water_model_context import _ambiguous_wall

HISTORY_DAYS = 90
MAX_CASES = 20

# The validity predicate mirrors the scorer and checks that the source
# measurement still agrees with the value that was scored. Historical scores
# describe the profile in force when they were recorded, not a re-scoring.
QUERY = text('''
WITH samples AS (
    SELECT s.date, s.actual_value, s.expected_mean, m.interval_minutes,
       (m.identifikace = s.identifikace AND m.date = s.date
        AND m.platne IS TRUE AND m.synthetic IS FALSE
        AND m.reset_detected IS FALSE AND m.gap_detected IS FALSE
        AND m.time_utc IS NOT NULL AND m.time_utc <= :observed_at
        AND m.interval_minutes > 0 AND m.delta IS NOT NULL
        AND s.actual_value NOT IN ('NaN'::float8, 'Infinity'::float8, '-Infinity'::float8)
        AND s.expected_mean NOT IN ('NaN'::float8, 'Infinity'::float8, '-Infinity'::float8)
        AND m.delta NOT IN ('NaN'::float8, 'Infinity'::float8, '-Infinity'::float8)
        AND abs(s.actual_value - m.delta) <= 0.000000001 * (1 + abs(s.actual_value))) AS valid
    FROM monitoring.vodomery_anomaly_scores s
    JOIN monitoring."Mereni_vodomery_vse" m ON m.id = s.measurement_id
    WHERE s.identifikace = :ident AND s.model_version = :version
      AND s.date >= :start_at AND s.date < :end_at
)
SELECT extract(isodow FROM date)::int AS weekday,
       CASE WHEN extract(hour FROM date) >= 6 AND extract(hour FROM date) < 22
            THEN 'day' ELSE 'night' END AS period,
       count(*) AS total_count,
       count(*) FILTER (WHERE valid IS TRUE) AS valid_count,
       count(DISTINCT date::date) FILTER (WHERE valid IS TRUE) AS sample_days,
       sum(interval_minutes) FILTER (WHERE valid IS TRUE) AS valid_minutes,
       sum(actual_value) FILTER (WHERE valid IS TRUE) AS actual_total,
       sum(expected_mean) FILTER (WHERE valid IS TRUE) AS expected_total,
       min(date) FILTER (WHERE valid IS TRUE) AS first_at,
       max(date) FILTER (WHERE valid IS TRUE) AS last_at
FROM samples GROUP BY 1, 2 ORDER BY 1, 2
''')


def project_groups(rows, *, start, end, version):
    groups = []
    for row in rows:
        minutes = int(row.valid_minutes or 0)
        if row.valid_count and (minutes <= 0 or row.actual_total is None or row.expected_total is None
                                or not math.isfinite(row.actual_total) or not math.isfinite(row.expected_total)):
            return {"status": "unavailable", "reason": "invalid_aggregate"}
        groups.append({"weekday": int(row.weekday), "period": row.period,
                       "sample_count": int(row.valid_count), "rejected_count": int(row.total_count - row.valid_count),
                       "sample_days": int(row.sample_days), "valid_minutes": minutes,
                       "actual_m3_per_hour": round(float(row.actual_total) * 60 / minutes, 4) if minutes else None,
                       "expected_m3_per_hour": round(float(row.expected_total) * 60 / minutes, 4) if minutes else None,
                       "first_local": row.first_at.isoformat() if row.first_at else None,
                       "last_local": row.last_at.isoformat() if row.last_at else None})
    return {"status": "available" if any(g["sample_count"] for g in groups) else "unavailable",
            "history_start_local": start.isoformat(), "history_end_exclusive_local": end.isoformat(),
            "window_days": HISTORY_DAYS, "scoring_model_version": version,
            "coverage": "unverified", "model_basis": "stored_scores_at_scoring_time",
            "grouping_basis": "scored_timestamp_local", "day_period_local": "06:00-22:00", "groups": groups}


def read_historical_baselines(session, events, *, model_version, observed_at):
    """One bounded aggregation per distinct meter and event start, before the event."""
    cases = {}
    for event in events:
        if not event.is_active or event.start_time is None:
            continue
        end = _prague_wall_time(event.start_time)
        cases[event.id] = (event.identifikace, end)
    unique = set(cases.values())
    if len(unique) > MAX_CASES:
        return {event_id: {"status": "unavailable", "reason": "case_limit_exceeded"} for event_id in cases}
    cache = {}
    now_local = _prague_wall_time(observed_at)
    for ident, end in sorted(unique):
        if end > now_local or _ambiguous_wall(end):
            cache[(ident, end)] = {"status": "unavailable", "reason": "event_start_invalid_or_ambiguous"}
            continue
        start = end - timedelta(days=HISTORY_DAYS)
        rows = session.execute(QUERY, {"ident": ident, "version": model_version,
                                       "start_at": start, "end_at": end,
                                       "observed_at": observed_at}).all()
        cache[(ident, end)] = project_groups(rows, start=start, end=end, version=model_version)
    return {event_id: cache[key] for event_id, key in cases.items()}
