"""Audit monitoring/source/web-search sequences; apply forward-only repairs.

Each repair blocks table writers briefly. Sequence changes are not rolled back
by PostgreSQL, so a partial run must be audited again before retrying.
"""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import psycopg2
from psycopg2 import sql
from decouple import Config, RepositoryEnv


ROOT = Path(__file__).resolve().parents[2]


def inspect_sequence(cursor, schema, table, column, sequence):
    cursor.execute(
        "SELECT n.nspname, c.relname, s.seqincrement, s.seqcache "
        "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
        "JOIN pg_sequence s ON s.seqrelid=c.oid WHERE c.oid=%s::regclass",
        (sequence,),
    )
    namespace, name, increment, cache = cursor.fetchone()
    cursor.execute(
        sql.SQL("SELECT last_value, is_called FROM {}.{}").format(
            sql.Identifier(namespace), sql.Identifier(name)
        )
    )
    value, called = cursor.fetchone()
    cursor.execute(
        sql.SQL("SELECT max({}) FROM {}.{}").format(
            sql.Identifier(column), sql.Identifier(schema), sql.Identifier(table)
        )
    )
    maximum = cursor.fetchone()[0]
    return {
        "schema": schema,
        "table": table,
        "column": column,
        "sequence": sequence,
        "last_value": value,
        "is_called": called,
        "increment": increment,
        "cache": cache,
        "max_id": maximum,
        "behind": maximum is not None
        and increment > 0
        and (value + increment if called else value) <= maximum,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    cfg = Config(RepositoryEnv(str(ROOT / ".env")))
    report = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "mode": "apply" if args.apply else "audit",
        "repairs": [],
    }
    connection = None
    try:
        connection = psycopg2.connect(
            user=cfg("USER"), password=cfg("PASSWORD"), host=cfg("HOST"),
            port=cfg("PGPORT"), dbname=cfg("PGDATABASE"), connect_timeout=8,
            options="-c lock_timeout=8000 -c statement_timeout=20000",
        )
        connection.set_session(readonly=True)
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database() = %s", (cfg("PGDATABASE"),))
            if not cursor.fetchone()[0]:
                raise RuntimeError("database_identity_mismatch")
            cursor.execute(
                "SELECT n.nspname, c.relname, a.attname, pg_get_serial_sequence("
                "format('%I.%I', n.nspname, c.relname), a.attname) "
                "FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace "
                "JOIN pg_attribute a ON a.attrelid=c.oid "
                "WHERE n.nspname IN ('monitoring', 'dbo', 'web_search') "
                "AND c.relkind='r' AND a.attnum>0 AND NOT a.attisdropped "
                "ORDER BY n.nspname, c.relname, a.attnum"
            )
            targets = [row for row in cursor.fetchall() if row[3]]
            before = [inspect_sequence(cursor, *target) for target in targets]
        connection.rollback()
        report["before"] = before
        if args.apply:
            connection.set_session(readonly=False)
            for candidate in before:
                if not candidate["behind"]:
                    continue
                with connection.cursor() as cursor:
                    cursor.execute(
                        sql.SQL("LOCK TABLE {}.{} IN SHARE ROW EXCLUSIVE MODE")
                        .format(sql.Identifier(candidate["schema"]), sql.Identifier(candidate["table"]))
                    )
                    cursor.execute(
                        "SELECT pg_get_serial_sequence(%s, %s)",
                        (sql.Identifier(candidate["schema"], candidate["table"]).as_string(connection), candidate["column"]),
                    )
                    if cursor.fetchone()[0] != candidate["sequence"]:
                        raise RuntimeError("sequence_identity_changed")
                    current = inspect_sequence(cursor, candidate["schema"], candidate["table"], candidate["column"], candidate["sequence"])
                    if current["increment"] != 1 or current["cache"] != 1:
                        raise RuntimeError("unsupported_sequence_contract")
                    if current["behind"]:
                        cursor.execute(
                            "SELECT setval(%s::regclass, %s, true)",
                            (current["sequence"], max(current["last_value"], current["max_id"])),
                        )
                        current["repaired_last_value"] = cursor.fetchone()[0]
                        report["repairs"].append(current)
                connection.commit()
        connection.set_session(readonly=True)
        with connection.cursor() as cursor:
            after = [inspect_sequence(cursor, *target) for target in targets]
        connection.rollback()
        report["after"] = after
        report["remaining_behind"] = sum(item["behind"] for item in after)
        report["status"] = "ok" if not report["remaining_behind"] else "behind"
    except Exception as exc:
        if connection:
            connection.rollback()
        report.update(status="error", error_type=type(exc).__name__, sqlstate=getattr(exc, "pgcode", None))
    finally:
        if connection:
            connection.close()
    output_dir = ROOT / "artifacts" / "scheduler"
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / ("monitoring_sequence_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps({
        "status": report["status"], "mode": report["mode"],
        "checked": len(report.get("after", [])), "repaired": len(report["repairs"]),
        "remaining_behind": report.get("remaining_behind"),
        "artifact": str(output.relative_to(ROOT)),
        "error_type": report.get("error_type"), "sqlstate": report.get("sqlstate"),
    }))
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
