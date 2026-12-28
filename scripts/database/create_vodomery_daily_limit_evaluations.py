"""Prepare or create the daily water-limit evaluation table in PostgreSQL.

The default preflight is read-only. Apply requires an explicit confirmation and
a separately verified database backup. Run from the repository root with -m.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, inspect

from moduly.mereni.vodomery.database.models import VodomeryDailyLimitEvaluation


TABLE = VodomeryDailyLimitEvaluation.__table__
CONFIRMATION = "CREATE_VODOMERY_DAILY_LIMIT_EVALUATIONS"
EXPECTED_COLUMNS = {
    "report_date": ("date", False),
    "branch_key": ("varchar(40)", False),
    "status": ("varchar(24)", False),
    "daily_limit": ("numeric(12, 3)", True),
    "scvk_consumption": ("numeric(12, 3)", True),
    "predicted_areal_consumption": ("numeric(12, 3)", True),
    "actual_areal_consumption": ("numeric(12, 3)", True),
    "prediction_absolute_error_percent": ("numeric(12, 3)", True),
    "exceedance": ("numeric(12, 3)", True),
    "reason_code": ("varchar(40)", True),
    "evaluated_at": ("timestamp with time zone", False),
}
EXPECTED_CHECKS = {
    "vodomery_daily_limit_status_check",
    "vodomery_daily_limit_nonnegative_check",
    "vodomery_daily_scvk_nonnegative_check",
    "vodomery_daily_prediction_values_check",
    "vodomery_daily_limit_result_check",
}


def _verify_table(conn) -> None:
    inspector = inspect(conn)
    columns = {
        row["name"]: (row["type"].compile(dialect=conn.dialect).lower(), row["nullable"])
        for row in inspector.get_columns(TABLE.name, schema=TABLE.schema)
    }
    if columns != EXPECTED_COLUMNS:
        raise RuntimeError("unexpected_daily_limit_table_columns")
    primary_key = inspector.get_pk_constraint(TABLE.name, schema=TABLE.schema)
    if primary_key["constrained_columns"] != ["report_date", "branch_key"]:
        raise RuntimeError("unexpected_daily_limit_table_primary_key")
    checks = {
        row["name"]
        for row in inspector.get_check_constraints(TABLE.name, schema=TABLE.schema)
    }
    if checks != EXPECTED_CHECKS:
        raise RuntimeError("unexpected_daily_limit_table_checks")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.apply != (args.confirm == CONFIRMATION):
        raise RuntimeError("apply_confirmation_required")

    root = Path(__file__).resolve().parents[2]
    env = RepositoryEnv(str(root / ".env"))
    engine = create_engine(
        URL.create(
            "postgresql+psycopg2",
            username=env["USER"],
            password=env["PASSWORD"],
            host=env["HOST"],
            port=int(env["PGPORT"]),
            database=env["PGDATABASE"],
        ),
        connect_args={
            "connect_timeout": 5,
            "options": "" if args.apply else "-c default_transaction_read_only=on",
        },
        hide_parameters=True,
    )
    try:
        with engine.begin() as conn:
            conn.exec_driver_sql("SET LOCAL lock_timeout = '2s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout = '15s'")
            if conn.exec_driver_sql("SELECT current_database()").scalar_one() != env["PGDATABASE"]:
                raise RuntimeError("wrong_database")
            if not inspect(conn).has_schema(TABLE.schema):
                raise RuntimeError("monitoring_schema_missing")
            exists = inspect(conn).has_table(TABLE.name, schema=TABLE.schema)
            if exists:
                _verify_table(conn)
                status = "already_present"
            elif args.apply:
                TABLE.create(conn, checkfirst=False)
                _verify_table(conn)
                status = "created"
            else:
                status = "ready"
        print(json.dumps({
            "operation": "create_vodomery_daily_limit_evaluations",
            "mode": "apply" if args.apply else "preflight",
            "status": status,
            "database_changed": status == "created",
        }))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
