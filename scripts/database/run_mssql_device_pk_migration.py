"""Run guarded MSSQL device PK migration for one allowlisted table.

Default is the read-only SQL preflight. Apply requires an exact confirmation
and the operator-approved deferral of the restore rehearsal.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
SQL_FILE = ROOT / "scripts/database/migrate_mssql_device_pk_to_fid.sql"
TABLES = (
    "Zarizeni_kalorimetry",
    "Zarizeni_plynomery",
    "Zarizeni_vodomery",
    "Zarizeni_elektromery",
)
CONFIRM = "SWITCH_MSSQL_DEVICE_PK_TO_FID"


def _sql(table: str, apply: bool) -> str:
    source = SQL_FILE.read_text(encoding="utf-8")
    controls = (
        ("DECLARE @TableName sysname = N'Zarizeni_kalorimetry';",
         f"DECLARE @TableName sysname = N'{table}';"),
    )
    if apply:
        controls += (
            ("DECLARE @Apply bit = 0;", "DECLARE @Apply bit = 1;"),
            ("DECLARE @RestoreProofDeferred bit = 0;",
             "DECLARE @RestoreProofDeferred bit = 1;"),
            ("DECLARE @Confirm nvarchar(64) = N'';",
             f"DECLARE @Confirm nvarchar(64) = N'{CONFIRM}';"),
        )
    for before, after in controls:
        if source.count(before) != 1:
            raise RuntimeError("sql_control_mismatch")
        source = source.replace(before, after, 1)
    return source


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", required=True, choices=TABLES)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.apply and args.confirm != CONFIRM:
        raise RuntimeError("exact_apply_confirmation_required")
    if not args.apply and args.confirm is not None:
        raise RuntimeError("confirmation_without_apply")

    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create("mssql+pyodbc", username=env["USER"], password=env["PASSWORD"],
                   host=env["HOST"], port=int(env["MSPORT"]), database=env["MSDATABASE"],
                   query={"driver": "ODBC Driver 18 for SQL Server", "Encrypt": "no"}),
        connect_args={"timeout": 5}, hide_parameters=True,
    )
    try:
        raw = engine.raw_connection()
        try:
            raw.driver_connection.autocommit = True
            raw.driver_connection.timeout = 120
            cursor = raw.cursor()
            cursor.execute(_sql(args.table, args.apply))
            records: list[dict] = []
            while True:
                if cursor.description:
                    columns = [item[0] for item in cursor.description]
                    records.extend(dict(zip(columns, row, strict=True))
                                   for row in cursor.fetchall())
                if not cursor.nextset():
                    break
        finally:
            raw.close()
    finally:
        engine.dispose()
    preflight = next((row for row in records if row.get("table_name") == args.table
                      and "apply_requested" in row), None)
    if preflight is None or bool(preflight["apply_requested"]) != args.apply:
        raise RuntimeError("preflight_result_missing")
    if args.apply:
        verified = next((row for row in records if row.get("table_name") == args.table
                         and row.get("status") == "verified"), None)
        if verified is None:
            raise RuntimeError("post_apply_verification_missing")
        print(json.dumps({"table": args.table, "status": "applied_and_verified",
                          "primary_key": verified["primary_key"]}))
    else:
        print(json.dumps({"table": args.table, "status": "ready", "applied": False}))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1)
