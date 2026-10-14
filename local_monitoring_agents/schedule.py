from datetime import datetime, timedelta, timezone

from core.scheduler.job_schedule import SCHEDULER_TIMEZONE, get_scheduler_job_specs


LOCAL_AGENT_STATE_STALE_AFTER_SECONDS = 20 * 60


def local_agent_schedule(*, now: datetime | None = None) -> dict[str, object]:
    checked_at = now or datetime.now(SCHEDULER_TIMEZONE)
    if checked_at.tzinfo is None or checked_at.utcoffset() is None:
        raise ValueError("Schedule reference must include a timezone")
    spec = next(spec for spec in get_scheduler_job_specs() if spec.id == "quarter_hour_job")
    minute_field = next(field for field in spec.build_trigger().fields if field.name == "minute")
    minutes = [
        minute for minute in range(60)
        if minute_field.get_next_value(datetime(2026, 1, 1, 0, minute)) == minute
    ]
    if len(minutes) != 4 or any(
        (minutes[(index + 1) % 4] - minute) % 60 != 15
        for index, minute in enumerate(minutes)
    ) or spec.trigger_kwargs.get("second", 0) != 0:
        raise ValueError("Quarter-hour schedule must have regular 15-minute slots")
    run_minutes = sorted((minute - 1) % 60 for minute in minutes)
    # Search absolute-time minutes, preserving both occurrences across DST.
    candidate = checked_at.astimezone(timezone.utc).replace(second=0, microsecond=0)
    for _ in range(61):
        if candidate > checked_at and candidate.astimezone(SCHEDULER_TIMEZONE).minute in run_minutes:
            break
        candidate += timedelta(minutes=1)
    else:
        raise ValueError("No upcoming local-agent slot")
    return {
        "interval_minutes": 15,
        "lead_seconds": 60,
        "run_minutes": run_minutes,
        "start_at": candidate.astimezone(SCHEDULER_TIMEZONE).isoformat(),
    }
