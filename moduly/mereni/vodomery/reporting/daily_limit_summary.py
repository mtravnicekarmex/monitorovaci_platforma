"""Read and summarize recorded daily SČVK limit evaluations for PDF reports."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import bindparam, text

from core.db.connect import ENGINE_PG


@dataclass(frozen=True)
class BranchLimitSummary:
    branch_key: str
    exceeded_days: tuple[tuple[date, Decimal], ...]
    total_excess: Decimal
    maximum_excess: Decimal | None
    maximum_date: date | None
    unevaluable_count: int
    missing_count: int

    @property
    def exceeded_count(self) -> int:
        return len(self.exceeded_days)


def load_period_limit_summaries(
    start_date: date,
    end_date_exclusive: date,
    branch_keys: tuple[str, ...],
) -> dict[str, BranchLimitSummary]:
    """Read stored days; absent branch/day rows remain visibly unreported."""
    if start_date >= end_date_exclusive or len(set(branch_keys)) != len(branch_keys):
        raise ValueError("invalid_limit_summary_period_or_branches")
    if not branch_keys:
        return {}
    statement = text('''
        SELECT report_date, branch_key, status, exceedance
        FROM monitoring.vodomery_daily_limit_evaluations
        WHERE report_date >= :start_date AND report_date < :end_date
          AND branch_key IN :branch_keys
        ORDER BY branch_key, report_date
    ''').bindparams(bindparam("branch_keys", expanding=True))
    with ENGINE_PG.connect() as conn:
        rows = conn.execute(statement, {
            "start_date": start_date,
            "end_date": end_date_exclusive,
            "branch_keys": branch_keys,
        }).mappings().all()
    return summarize_period_limit_rows(start_date, end_date_exclusive, branch_keys, rows)


def summarize_period_limit_rows(
    start_date: date,
    end_date_exclusive: date,
    branch_keys: tuple[str, ...],
    rows,
) -> dict[str, BranchLimitSummary]:
    expected_days = (end_date_exclusive - start_date).days
    if expected_days < 1:
        raise ValueError("invalid_limit_summary_period")
    grouped: dict[str, dict[date, dict]] = {key: {} for key in branch_keys}
    for row in rows:
        branch_key, report_date = row["branch_key"], row["report_date"]
        if branch_key not in grouped or not start_date <= report_date < end_date_exclusive:
            raise ValueError("unexpected_limit_summary_row")
        if report_date in grouped[branch_key]:
            raise ValueError("duplicate_limit_summary_day")
        grouped[branch_key][report_date] = row

    summaries = {}
    for branch_key, branch_rows in grouped.items():
        exceedances = tuple(
            (day, Decimal(str(row["exceedance"])))
            for day, row in sorted(branch_rows.items())
            if row["status"] == "exceeded"
        )
        maximum = max(exceedances, key=lambda item: item[1]) if exceedances else None
        missing_count = expected_days - len(branch_rows)
        summaries[branch_key] = BranchLimitSummary(
            branch_key=branch_key,
            exceeded_days=exceedances,
            total_excess=sum((amount for _, amount in exceedances), Decimal(0)),
            maximum_excess=maximum[1] if maximum else None,
            maximum_date=maximum[0] if maximum else None,
            unevaluable_count=sum(row["status"] == "unevaluable" for row in branch_rows.values()) + missing_count,
            missing_count=missing_count,
        )
    return summaries
