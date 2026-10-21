"""Guarded PostgreSQL change of selected evidence serial numbers to varchar.

Preflight is read-only. Rehearsal executes the exact DDL in one transaction and
rolls it back. Apply requires an exact confirmation and a separately verified
fresh PGDATABASE backup. No view is dropped with CASCADE.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
TARGETS = {
    "RYCHLOBEZNE_ROLETY": "RYCHLOBĚŽNÉ ROLETY",
    "SEKCNI_VRATA": "SEKČNÍ VRATA",
    "VZT": "VZT",
    "VYTAHY": "VÝTAHY",
    "ELEKTRICKE_KOTLE": "ELEKTRICKÉ KOTLE",
    "HASICI_PRISTROJE": "HASÍCÍ PŘÍSTROJE",
    "PLYNOVA_ZARIZENI": "PLYNOVÁ ZAŘÍZENÍ",
    "TLAKOVE_NADOBY": "TLAKOVÉ NÁDOBY",
    "ZDVIHACI_PLOSINY": "ZDVIHACÍ PLOŠINY",
}
SOURCE_TYPES = {
    "ELEKTRICKE_KOTLE": "character varying(30)",
    "HASICI_PRISTROJE": "character varying(10)",
    "PLYNOVA_ZARIZENI": "character varying(30)",
    "TLAKOVE_NADOBY": "character varying(50)",
    "ZDVIHACI_PLOSINY": "character varying(50)",
}
TABLE = ""
COLUMN = "výrobní_číslo"
VIEWS: tuple[tuple[str, str], ...] = ()
EXPECTED_TYPE = "bigint"


def quoted(conn, schema: str, name: str) -> str:
    quote = conn.dialect.identifier_preparer.quote
    return f"{quote(schema)}.{quote(name)}"


def view_info(conn, schema: str, name: str) -> dict:
    row = conn.exec_driver_sql(
        """SELECT c.oid, c.relkind, c.reloptions, c.relacl,
                  pg_get_userbyid(c.relowner) AS owner,
                  obj_description(c.oid, 'pg_class') AS comment,
                  pg_get_viewdef(c.oid, true) AS definition
           FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           WHERE n.nspname = %s AND c.relname = %s""",
        (schema, name),
    ).mappings().one()
    if row["relkind"] != "v" or row["owner"] != conn.exec_driver_sql("SELECT current_user").scalar():
        raise RuntimeError(f"unexpected_view_owner_or_kind:{schema}.{name}")
    if row["reloptions"] or row["comment"]:
        raise RuntimeError(f"unpreserved_view_metadata:{schema}.{name}")
    external_grants = conn.exec_driver_sql(
        """SELECT count(*) FROM pg_class c,
                  LATERAL aclexplode(COALESCE(c.relacl, acldefault('r', c.relowner))) acl
           WHERE c.oid = %s AND acl.grantee <> c.relowner""",
        (row["oid"],),
    ).scalar()
    column_grants = conn.exec_driver_sql(
        "SELECT count(*) FROM pg_attribute WHERE attrelid = %s AND attacl IS NOT NULL",
        (row["oid"],),
    ).scalar()
    triggers = conn.exec_driver_sql(
        "SELECT count(*) FROM pg_trigger WHERE tgrelid = %s AND NOT tgisinternal",
        (row["oid"],),
    ).scalar()
    if external_grants or column_grants or triggers:
        raise RuntimeError(f"unpreserved_view_grants_or_triggers:{schema}.{name}")
    columns = conn.exec_driver_sql(
        """SELECT attname, format_type(atttypid, atttypmod) AS type
           FROM pg_attribute WHERE attrelid = %s AND attnum > 0 AND NOT attisdropped
           ORDER BY attnum""",
        (row["oid"],),
    ).all()
    return dict(row) | {"columns": columns}


def dependent_views(conn, object_oid: int, subid: int = 0) -> set[int]:
    return set(conn.exec_driver_sql(
        """SELECT DISTINCT r.ev_class FROM pg_depend d
           JOIN pg_rewrite r ON r.oid = d.objid
           WHERE d.refobjid = %s AND (%s = 0 OR d.refobjsubid = %s)
             AND d.deptype = 'n' AND r.ev_class <> %s""",
        (object_oid, subid, subid, object_oid),
    ).scalars())


def profile(conn) -> tuple:
    quote = conn.dialect.identifier_preparer.quote
    return conn.exec_driver_sql(
        f"SELECT count(*), count({quote(COLUMN)}), "
        f"md5(COALESCE(string_agg(fid::text || ':' || "
        f"COALESCE({quote(COLUMN)}::text, '<NULL>'), ',' ORDER BY fid), '')) "
        f"FROM {quoted(conn, 'evidence', TABLE)}"
    ).one()


def inspect(conn) -> dict:
    conn.exec_driver_sql("SET LOCAL search_path = pg_catalog")
    env = RepositoryEnv(str(ROOT / ".env"))
    if conn.exec_driver_sql("SELECT current_database()").scalar() != env["PGDATABASE"]:
        raise RuntimeError("wrong_database")
    table_oid = conn.exec_driver_sql(
        """SELECT c.oid FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           WHERE n.nspname = 'evidence' AND c.relname = %s AND c.relkind = 'r'""",
        (TABLE,),
    ).scalar_one()
    column = conn.exec_driver_sql(
        """SELECT attnum, format_type(atttypid, atttypmod) AS type, attnotnull
           FROM pg_attribute WHERE attrelid = %s AND attname = %s AND NOT attisdropped""",
        (table_oid, COLUMN),
    ).one()
    if column[1] != EXPECTED_TYPE or column[2]:
        raise RuntimeError("unexpected_column_type_or_nullability")
    views = [view_info(conn, *name) for name in VIEWS]
    expected_view_dependencies = {views[0]["oid"]} if views else set()
    if dependent_views(conn, table_oid, column[0]) != expected_view_dependencies:
        raise RuntimeError("unexpected_column_view_dependencies")
    if views:
        if dependent_views(conn, views[0]["oid"]) != {views[1]["oid"]}:
            raise RuntimeError("unexpected_first_view_dependents")
        if dependent_views(conn, views[1]["oid"]):
            raise RuntimeError("unexpected_map_view_dependents")
        serial_columns = [item for item in views[0]["columns"] if item[0] == COLUMN]
        if len(serial_columns) != 1 or serial_columns[0][1] != EXPECTED_TYPE:
            raise RuntimeError("unexpected_view_column")
    return {"views": views, "profile": profile(conn)}


def migrate(conn, before: dict) -> dict:
    for schema, name in reversed(VIEWS):
        conn.exec_driver_sql(f"DROP VIEW {quoted(conn, schema, name)} RESTRICT")
    quote = conn.dialect.identifier_preparer.quote
    conn.exec_driver_sql(
        f"ALTER TABLE {quoted(conn, 'evidence', TABLE)} "
        f"ALTER COLUMN {quote(COLUMN)} TYPE character varying "
        f"USING {quote(COLUMN)}::character varying"
    )
    for (schema, name), original in zip(VIEWS, before["views"], strict=True):
        conn.exec_driver_sql(f"CREATE VIEW {quoted(conn, schema, name)} AS {original['definition']}")
        current = view_info(conn, schema, name)
        expected_columns = [
            (column_name, "character varying" if (schema, name) == VIEWS[0] and column_name == COLUMN else type_name)
            for column_name, type_name in original["columns"]
        ]
        if list(current["columns"]) != expected_columns:
            raise RuntimeError(f"view_projection_changed:{schema}.{name}")
    if profile(conn) != before["profile"]:
        raise RuntimeError("table_rows_changed")
    serial_type = conn.exec_driver_sql(
        """SELECT format_type(a.atttypid,a.atttypmod) FROM pg_attribute a
           JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace
           WHERE n.nspname='evidence' AND c.relname=%s AND a.attname=%s""",
        (TABLE, COLUMN),
    ).scalar_one()
    if serial_type != "character varying":
        raise RuntimeError("column_type_not_changed")
    for schema, name in VIEWS:
        conn.exec_driver_sql(f"SELECT * FROM {quoted(conn, schema, name)} LIMIT 0")
    return {"rows": before["profile"][0], "nonnull_serials": before["profile"][1], "views_recreated": len(VIEWS)}


def main() -> None:
    global TABLE, VIEWS, EXPECTED_TYPE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", choices=tuple(TARGETS), required=True)
    parser.add_argument("action", nargs="?", choices=("preflight", "rehearse", "apply"), default="preflight")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    TABLE = TARGETS[args.table]
    EXPECTED_TYPE = SOURCE_TYPES.get(args.table, "bigint")
    VIEWS = () if args.table == "ELEKTRICKE_KOTLE" else (
        ("evidence", "v_" + TABLE), ("revize", "v_mapa_terminy_zarizeni")
    )
    if args.action == "apply" and args.confirm != f"MIGRATE_{args.table}_SERIAL_TO_VARCHAR":
        raise RuntimeError("confirmation_required")
    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create("postgresql+psycopg2", username=env["USER"], password=env["PASSWORD"],
                   host=env["HOST"], port=int(env["PGPORT"]), database=env["PGDATABASE"]),
        connect_args={"connect_timeout": 5}, hide_parameters=True,
    )
    with engine.connect() as conn:
        transaction = conn.begin()
        try:
            conn.exec_driver_sql("SET LOCAL lock_timeout = '3s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout = '30s'")
            if args.action == "preflight":
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
            before = inspect(conn)
            if args.action == "preflight":
                result = {"status": "ready", "rows": before["profile"][0],
                          "nonnull_serials": before["profile"][1], "dependent_views": len(before["views"])}
            else:
                result = migrate(conn, before) | {"status": "rehearsed" if args.action == "rehearse" else "applied"}
            if args.action == "apply":
                transaction.commit()
            else:
                transaction.rollback()
            print(json.dumps(result, ensure_ascii=False))
        except BaseException:
            transaction.rollback()
            raise


if __name__ == "__main__":
    main()
