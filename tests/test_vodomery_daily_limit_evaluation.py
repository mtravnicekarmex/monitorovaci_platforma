from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from moduly.mereni.vodomery.reporting.daily_limit_evaluation import (
    ScvkMeasurementInterval,
    evaluate_daily_limit,
)


PRAGUE = ZoneInfo("Europe/Prague")


def _day_intervals(day, *, consumption="0", hours=1):
    start = datetime.combine(day, datetime.min.time(), PRAGUE).astimezone(timezone.utc)
    end = datetime.combine(day + timedelta(days=1), datetime.min.time(), PRAGUE).astimezone(timezone.utc)
    return tuple(
        ScvkMeasurementInterval(start + timedelta(hours=index + hours), hours * 60, Decimal(consumption), True)
        for index in range(0, int((end - start).total_seconds() // 3600), hours)
    )


@pytest.mark.parametrize("day,expected_hours", [
    (date(2026, 3, 29), 23),
    (date(2026, 10, 25), 25),
])
def test_complete_day_including_clock_change(day, expected_hours):
    intervals = _day_intervals(day, consumption="1")
    assert len(intervals) == expected_hours
    result = evaluate_daily_limit(report_date=day, branch_key="SCVK_HE", daily_limit=20, intervals=intervals)
    assert result.status == "exceeded"
    assert result.scvk_consumption == Decimal(expected_hours)
    assert result.exceedance == Decimal(expected_hours - 20)


def test_exact_limit_and_valid_zero_are_within_limit():
    day = date(2026, 11, 4)
    result = evaluate_daily_limit(report_date=day, branch_key="SCVK_HE", daily_limit=24, intervals=_day_intervals(day, consumption="1"))
    assert (result.status, result.exceedance) == ("within_limit", Decimal("0.000"))
    zero = evaluate_daily_limit(report_date=day, branch_key="SCVK_HE", daily_limit=20, intervals=_day_intervals(day))
    assert (zero.status, zero.scvk_consumption) == ("within_limit", Decimal("0.000"))


def test_missing_overlap_and_invalid_intervals_cannot_be_evaluated():
    day = date(2026, 11, 4)
    intervals = _day_intervals(day, consumption="1")
    for altered in (intervals[:-1], intervals + intervals[:1], intervals[:-1] + (
        ScvkMeasurementInterval(intervals[-1].end_utc, 60, Decimal("1"), False),
    )):
        result = evaluate_daily_limit(report_date=day, branch_key="SCVK_HE", daily_limit=20, intervals=altered)
        assert (result.status, result.reason_code) == ("unevaluable", "incomplete_scvk_measurement")


def test_cross_midnight_interval_contributes_only_day_overlap():
    day = date(2026, 11, 4)
    intervals = _day_intervals(day, consumption="1")
    first = intervals[0]
    extended = ScvkMeasurementInterval(first.end_utc, 120, Decimal("2"), True)
    result = evaluate_daily_limit(report_date=day, branch_key="SCVK_HE", daily_limit=24, intervals=(extended, *intervals[1:]))
    assert (result.status, result.scvk_consumption) == ("within_limit", Decimal("24.000"))


def test_missing_limit_is_unevaluable():
    day = date(2026, 11, 4)
    result = evaluate_daily_limit(report_date=day, branch_key="SCVK_HE", daily_limit=None, intervals=_day_intervals(day))
    assert (result.status, result.reason_code) == ("unevaluable", "missing_limit")
