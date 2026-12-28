"""Preflight, rollback rehearsal, or guarded apply of daily prediction columns."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, inspect


ROOT = Path(__file__).resolve().parents[2]
TABLE = "vodomery_daily_limit_evaluations"
SCHEMA = "monitoring"
NEW_COLUMNS = {
    "predicted_areal_consumption",
    "actual_areal_consumption",
    "prediction_absolute_error_percent",
}
CONSTRAINT = "vodomery_daily_prediction_values_check"
CONFIRMATION = "ADD_VODOMERY_DAILY_PREDICTION_COLUMNS"


def _snapshot(conn) -> tuple[set[str], set[str], int]:
    inspector = inspect(conn)
    if not inspector.has_table(TABLE, schema=SCHEMA):
        raise RuntimeError("daily_limit_table_missing")
    columns = {item["name"] for item in inspector.get_columns(TABLE, schema=SCHEMA)}
    constraints = {item["name"] for item in inspector.get_check_constraints(TABLE, schema=SCHEMA)}
    count = conn.exec_driver_sql(f"SELECT count(*) FROM {SCHEMA}.{TABLE}").scalar_one()
    return columns, constraints, count


def _verify_new(conn, baseline: tuple[set[str], set[str], int]) -> None:
    columns, constraints, count = _snapshot(conn)
    if columns != baseline[0] | NEW_COLUMNS or constraints != baseline[1] | {CONSTRAINT} or count != baseline[2]:
        raise RuntimeError("migration_schema_or_row_count_mismatch")
    inspector = inspect(conn)
    column_types = {
        item["name"]: (str(item["type"]).lower(), item["nullable"])
        for item in inspector.get_columns(TABLE, schema=SCHEMA)
        if item["name"] in NEW_COLUMNS
    }
    if column_types != {name: ("numeric(12, 3)", True) for name in NEW_COLUMNS}:
        raise RuntimeError("migration_column_type_mismatch")
    nonnull = conn.exec_driver_sql(
        f"SELECT count(*) FROM {SCHEMA}.{TABLE} WHERE "
        "predicted_areal_consumption IS NOT NULL OR actual_areal_consumption IS NOT NULL "
        "OR prediction_absolute_error_percent IS NOT NULL"
    ).scalar_one()
    if nonnull:
        raise RuntimeError("existing_rows_modified")


def _alter(conn) -> None:
    conn.exec_driver_sql("SET LOCAL lock_timeout = '2s'")
    conn.exec_driver_sql("SET LOCAL statement_timeout = '15s'")
    conn.exec_driver_sql("""
        ALTER TABLE monitoring.vodomery_daily_limit_evaluations
          ADD COLUMN predicted_areal_consumption numeric(12,3),
          ADD COLUMN actual_areal_consumption numeric(12,3),
          ADD COLUMN prediction_absolute_error_percent numeric(12,3),
          ADD CONSTRAINT vodomery_daily_prediction_values_check CHECK (
            (predicted_areal_consumption IS NULL OR predicted_areal_consumption >= 0)
            AND (actual_areal_consumption IS NULL OR actual_areal_consumption >= 0)
            AND (prediction_absolute_error_percent IS NULL OR (
              predicted_areal_consumption IS NOT NULL AND actual_areal_consumption > 0
              AND prediction_absolute_error_percent >= 0
            ))
          )
    """)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "rehearse", "apply"))
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.action == "apply" and args.confirm != CONFIRMATION:
        raise RuntimeError("apply_confirmation_required")
    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create("postgresql+psycopg2", username=env["USER"], password=env["PASSWORD"],
                   host=env["HOST"], port=int(env["PGPORT"]), database=env["PGDATABASE"]),
        connect_args={"connect_timeout": 5, "options": "-c default_transaction_read_only=on" if args.action == "preflight" else ""},
        hide_parameters=True,
    )
    try:
        with engine.connect() as conn:
            transaction = conn.begin()
            try:
                conn.exec_driver_sql("SET LOCAL statement_timeout = '15s'")
                if conn.exec_driver_sql("SELECT current_database()").scalar_one() != env["PGDATABASE"]:
                    raise RuntimeError("wrong_database")
                baseline = _snapshot(conn)
                if NEW_COLUMNS & baseline[0] or CONSTRAINT in baseline[1]:
                    raise RuntimeError("migration_already_started_or_applied")
                if args.action != "preflight":
                    _alter(conn)
                    _verify_new(conn, baseline)
                if args.action == "apply":
                    transaction.commit()
                else:
                    transaction.rollback()
            except BaseException:
                transaction.rollback()
                raise
        if args.action == "apply":
            with engine.connect() as conn:
                _verify_new(conn, baseline)
        else:
            with engine.connect() as conn:
                if _snapshot(conn) != baseline:
                    raise RuntimeError("database_changed_after_readonly_or_rehearsal")
        print(json.dumps({"operation": "migrate_vodomery_daily_prediction_columns",
                          "action": args.action, "status": "applied" if args.action == "apply" else "verified",
                          "row_count": baseline[2]}))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
