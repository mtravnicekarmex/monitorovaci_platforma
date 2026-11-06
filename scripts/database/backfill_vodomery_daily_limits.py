"""Preview or backfill daily water-limit evaluations without sending email.

Dates are inclusive. The default preview only reads source measurements.
Apply updates one day per transaction and is safe to resume by rerunning.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date, timedelta

from sqlalchemy import text

from app.time_utils import prague_today
from core.db.connect import ENGINE_PG
from moduly.mereni.vodomery.reporting.daily_limit_store import (
    evaluate_and_store_daily_limits,
    evaluate_daily_limits,
)
from services.api.services.vodomery import BRANCH_DASHBOARD_CONFIGS


CONFIRMATION = "BACKFILL_VODOMERY_DAILY_LIMITS"


def _dates(start: date, end: date):
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--end", type=date.fromisoformat, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.apply != (args.confirm == CONFIRMATION):
        raise RuntimeError("apply_confirmation_required")
    day_count = (args.end - args.start).days + 1
    if day_count < 1 or day_count > 366 or args.end >= prague_today():
        raise RuntimeError("invalid_or_incomplete_date_range")

    branches = tuple(
        (item.key, item.billing_ident, item.daily_limit)
        for item in BRANCH_DASHBOARD_CONFIGS
    )
    if not branches or len({branch[0] for branch in branches}) != len(branches):
        raise RuntimeError("invalid_branch_configuration")

    counts = Counter()
    for day in _dates(args.start, args.end):
        results = (
            evaluate_and_store_daily_limits(day, branches)
            if args.apply else evaluate_daily_limits(day, branches)
        )
        if set(results) != {branch[0] for branch in branches}:
            raise RuntimeError("incomplete_daily_evaluation")
        counts.update(result.status for result in results.values())

    expected = day_count * len(branches)
    if sum(counts.values()) != expected:
        raise RuntimeError("evaluation_count_mismatch")
    if args.apply:
        with ENGINE_PG.connect() as conn:
            rows = conn.execute(text('''
                SELECT status, count(*) AS row_count
                FROM monitoring.vodomery_daily_limit_evaluations
                WHERE report_date BETWEEN :start AND :end
                GROUP BY status
            '''), {"start": args.start, "end": args.end}).mappings().all()
        stored_counts = Counter({row["status"]: row["row_count"] for row in rows})
        if stored_counts != counts:
            raise RuntimeError("stored_counts_do_not_match_evaluation")

    print(json.dumps({
        "mode": "apply" if args.apply else "preview",
        "start": args.start.isoformat(),
        "end": args.end.isoformat(),
        "day_count": day_count,
        "branch_count": len(branches),
        "evaluation_count": expected,
        "status_counts": dict(sorted(counts.items())),
        "database_changed": args.apply,
        "email_sent": False,
    }))


if __name__ == "__main__":
    main()
