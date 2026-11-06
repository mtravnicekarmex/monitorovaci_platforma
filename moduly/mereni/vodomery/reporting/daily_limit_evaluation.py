"""Pure daily SČVK limit evaluation over source measurement intervals."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from zoneinfo import ZoneInfo


PRAGUE = ZoneInfo("Europe/Prague")
VOLUME_PRECISION = Decimal("0.001")


@dataclass(frozen=True)
class ScvkMeasurementInterval:
    """A reading for (end_utc - interval_minutes, end_utc]."""

    end_utc: datetime
    interval_minutes: int
    consumption: Decimal | float | None
    valid: bool
    reset_detected: bool = False


@dataclass(frozen=True)
class DailyLimitEvaluation:
    report_date: date
    branch_key: str
    status: str
    daily_limit: Decimal | None
    scvk_consumption: Decimal | None
    exceedance: Decimal | None
    reason_code: str | None


def _volume(value: object) -> Decimal | None:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None
    return result if result.is_finite() and result >= 0 else None


def evaluate_daily_limit(
    *,
    report_date: date,
    branch_key: str,
    daily_limit: object,
    intervals: tuple[ScvkMeasurementInterval, ...],
) -> DailyLimitEvaluation:
    """Return a final result only when valid intervals exactly cover the local day.

    UTC boundaries preserve 23- and 25-hour Prague days. Gaps, overlaps,
    invalid/reset readings, or missing consumption make the day unevaluable.
    An interval crossing midnight contributes only its proportional overlap.
    """
    limit = _volume(daily_limit)
    if limit is None:
        return DailyLimitEvaluation(report_date, branch_key, "unevaluable", None, None, None, "missing_limit")

    day_start = datetime.combine(report_date, time.min, PRAGUE).astimezone(timezone.utc)
    day_end = datetime.combine(report_date + timedelta(days=1), time.min, PRAGUE).astimezone(timezone.utc)
    pieces: list[tuple[datetime, datetime, Decimal]] = []
    for interval in intervals:
        if interval.end_utc.tzinfo is None or interval.interval_minutes <= 0:
            return DailyLimitEvaluation(report_date, branch_key, "unevaluable", limit, None, None, "incomplete_scvk_measurement")
        end = interval.end_utc.astimezone(timezone.utc)
        start = end - timedelta(minutes=interval.interval_minutes)
        clipped_start, clipped_end = max(start, day_start), min(end, day_end)
        if clipped_start >= clipped_end:
            continue
        consumption = _volume(interval.consumption)
        if not interval.valid or interval.reset_detected or consumption is None:
            return DailyLimitEvaluation(report_date, branch_key, "unevaluable", limit, None, None, "incomplete_scvk_measurement")
        fraction = Decimal(str((clipped_end - clipped_start).total_seconds())) / Decimal(str((end - start).total_seconds()))
        pieces.append((clipped_start, clipped_end, consumption * fraction))

    pieces.sort(key=lambda item: (item[0], item[1]))
    cursor = day_start
    total = Decimal(0)
    for start, end, amount in pieces:
        if start != cursor:
            return DailyLimitEvaluation(report_date, branch_key, "unevaluable", limit, None, None, "incomplete_scvk_measurement")
        total += amount
        cursor = end
    if cursor != day_end:
        return DailyLimitEvaluation(report_date, branch_key, "unevaluable", limit, None, None, "incomplete_scvk_measurement")

    total = total.quantize(VOLUME_PRECISION, rounding=ROUND_HALF_UP)
    limit = limit.quantize(VOLUME_PRECISION, rounding=ROUND_HALF_UP)
    excess = total - limit
    return DailyLimitEvaluation(
        report_date, branch_key,
        "exceeded" if excess > 0 else "within_limit",
        limit, total, max(excess, Decimal(0)), None,
    )
