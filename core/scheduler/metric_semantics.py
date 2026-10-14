from __future__ import annotations

from datetime import datetime, timedelta, timezone

from core.scheduler.job_schedule import SCHEDULER_TIMEZONE


def scheduler_timestamp_utc(value: datetime) -> datetime:
    # Legacy timestamps without an offset represent scheduler Prague time.
    if value.tzinfo is None or value.utcoffset() is None:
        value = value.replace(tzinfo=SCHEDULER_TIMEZONE)
    return value.astimezone(timezone.utc)


def scheduler_timestamp_in_window(
    value: datetime, *, checked_at: datetime, seconds: float,
) -> bool:
    now = scheduler_timestamp_utc(checked_at)
    return now - timedelta(seconds=seconds) <= scheduler_timestamp_utc(value) <= now


def scheduler_timestamp_age(checked_at: datetime, value: datetime | None) -> float | None:
    if value is None:
        return None
    return max(0.0, (scheduler_timestamp_utc(checked_at) - scheduler_timestamp_utc(value)).total_seconds())


def scheduler_run_unfinished(started: datetime | None, completed: datetime | None) -> bool:
    return started is not None and (
        completed is None or scheduler_timestamp_utc(completed) < scheduler_timestamp_utc(started)
    )
