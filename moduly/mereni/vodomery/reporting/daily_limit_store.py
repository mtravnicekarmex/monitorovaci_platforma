"""Read SČVK intervals and persist one daily evaluation per branch."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert

from core.db.connect import ENGINE_PG
from moduly.mereni.vodomery.database.models import VodomeryDailyLimitEvaluation
from moduly.mereni.vodomery.reporting.daily_limit_evaluation import (
    DailyLimitEvaluation,
    ScvkMeasurementInterval,
    evaluate_daily_limit,
    with_areal_prediction,
)


SOURCE_SQL = text('''
    SELECT time_utc, interval_minutes, delta, platne, reset_detected
    FROM monitoring."Mereni_vodomery_vse"
    WHERE identifikace = :billing_ident
      AND time_utc > :day_start
      AND time_utc <= :day_end + INTERVAL '1 day'
      AND ((interval_minutes IS NULL AND time_utc <= :day_end)
           OR (interval_minutes IS NOT NULL
               AND time_utc - interval_minutes * INTERVAL '1 minute' < :day_end))
    ORDER BY time_utc
''')


def _evaluate_daily_limits_on_connection(
    conn,
    report_date: date,
    branches: tuple[tuple[str, str, float | None], ...],
) -> dict[str, DailyLimitEvaluation]:
    zone = ZoneInfo("Europe/Prague")
    day_start = datetime.combine(report_date, time.min, zone).astimezone(timezone.utc)
    day_end = datetime.combine(report_date + timedelta(days=1), time.min, zone).astimezone(timezone.utc)
    results: dict[str, DailyLimitEvaluation] = {}
    for branch_key, billing_ident, daily_limit in branches:
        rows = conn.execute(SOURCE_SQL, {
            "billing_ident": billing_ident,
            "day_start": day_start,
            "day_end": day_end,
        }).mappings().all()
        intervals = tuple(
            ScvkMeasurementInterval(
                end_utc=row["time_utc"],
                interval_minutes=row["interval_minutes"] or 0,
                consumption=row["delta"],
                valid=row["platne"] is True,
                reset_detected=row["reset_detected"] is True,
            )
            for row in rows
        )
        results[branch_key] = evaluate_daily_limit(
            report_date=report_date,
            branch_key=branch_key,
            daily_limit=daily_limit,
            intervals=intervals,
        )
    return results


def evaluate_daily_limits(
    report_date: date,
    branches: tuple[tuple[str, str, float | None], ...],
) -> dict[str, DailyLimitEvaluation]:
    """Read-only evaluation for dry runs and previews."""
    with ENGINE_PG.connect() as conn:
        return _evaluate_daily_limits_on_connection(conn, report_date, branches)


def evaluate_and_store_daily_limits(
    report_date: date,
    branches: tuple[tuple[str, str, float | None], ...],
    *,
    areal_prediction_by_branch: dict[str, tuple[object, object]] | None = None,
) -> dict[str, DailyLimitEvaluation]:
    """Evaluate from source intervals and upsert atomically before delivery."""
    table = VodomeryDailyLimitEvaluation.__table__
    with ENGINE_PG.begin() as conn:
        results = _evaluate_daily_limits_on_connection(conn, report_date, branches)
        if areal_prediction_by_branch is not None:
            if set(areal_prediction_by_branch) != set(results):
                raise ValueError("areal_prediction_branches_mismatch")
            results = {
                key: with_areal_prediction(result, predicted=areal_prediction_by_branch[key][0],
                                            actual=areal_prediction_by_branch[key][1])
                for key, result in results.items()
            }
        for result in results.values():
            values = {
                "report_date": result.report_date,
                "branch_key": result.branch_key,
                "status": result.status,
                "daily_limit": result.daily_limit,
                "scvk_consumption": result.scvk_consumption,
                "predicted_areal_consumption": result.predicted_areal_consumption,
                "actual_areal_consumption": result.actual_areal_consumption,
                "prediction_absolute_error_percent": result.prediction_absolute_error_percent,
                "exceedance": result.exceedance,
                "reason_code": result.reason_code,
                "evaluated_at": datetime.now(timezone.utc),
            }
            statement = insert(table).values(**values)
            update_values = {key: value for key, value in values.items() if key not in {"report_date", "branch_key"}}
            if areal_prediction_by_branch is None:
                for key in ("predicted_areal_consumption", "actual_areal_consumption", "prediction_absolute_error_percent"):
                    update_values.pop(key)
            conn.execute(statement.on_conflict_do_update(
                index_elements=[table.c.report_date, table.c.branch_key],
                set_=update_values,
            ))
    return results
