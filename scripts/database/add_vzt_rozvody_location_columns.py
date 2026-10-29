"""Guarded location-column migration for evidence."VZT ROZVODY"."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
TABLE = 'evidence."VZT ROZVODY"'
PEER = 'evidence."VZT"'
ROOMS = 'evidence."MÍSTNOSTI"'
CONFIRMATION = "ADD_VZT_ROZVODY_LOCATION_COLUMNS"
NAMES = ("budova", "patro", "místnost", "mistnost_id")


def columns(conn, relation: str) -> dict:
    rows = conn.exec_driver_sql(
        """SELECT a.attname, format_type(a.atttypid, a.atttypmod) AS type,
                  a.attnotnull, a.attgenerated,
                  pg_get_expr(d.adbin, d.adrelid) AS expression
           FROM pg_attribute a
           LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
           WHERE a.attrelid=to_regclass(%s) AND a.attnum>0 AND NOT a.attisdropped""",
        (relation,),
    ).mappings().all()
    return {r["attname"]: dict(r) for r in rows}


def room_fk(conn, relation: str) -> list[dict]:
    rows = conn.exec_driver_sql(
        """SELECT k.conname, k.confrelid::regclass::text AS references_table,
                  pg_get_constraintdef(k.oid) AS definition,
                  ARRAY(SELECT a.attname FROM unnest(k.conkey) AS x(attnum)
                        JOIN pg_attribute a ON a.attrelid=k.conrelid AND a.attnum=x.attnum)
                    AS source_columns
           FROM pg_constraint k WHERE k.conrelid=to_regclass(%s) AND k.contype='f'""",
        (relation,),
    ).mappings().all()
    return [dict(r) for r in rows if r["source_columns"] == ["mistnost_id"]]


def profile(conn) -> tuple[int, int | None]:
    return conn.exec_driver_sql(f"SELECT count(*), max(fid) FROM {TABLE}").one()


def guard(conn, database: str) -> tuple[dict, dict]:
    conn.exec_driver_sql("SET LOCAL search_path=pg_catalog")
    if conn.exec_driver_sql("SELECT current_database()").scalar_one() != database:
        raise RuntimeError("wrong_database")
    owner = conn.exec_driver_sql(
        "SELECT pg_get_userbyid(relowner) FROM pg_class WHERE oid=to_regclass(%s)",
        (TABLE,),
    ).scalar_one_or_none()
    if owner is None or owner != conn.exec_driver_sql("SELECT current_user").scalar_one():
        raise RuntimeError("target_missing_or_owner_changed")
    target, peer = columns(conn, TABLE), columns(conn, PEER)
    if not target or not peer:
        raise RuntimeError("target_or_peer_missing")
    for name in NAMES[:3]:
        c = peer.get(name)
        if not c or (c["type"], c["attnotnull"], c["attgenerated"], c["expression"]) != (
            "character varying", False, "", None
        ):
            raise RuntimeError("peer_location_column_changed")
    room = peer.get("mistnost_id")
    if not room or (room["type"], room["attnotnull"], room["attgenerated"]) != (
        "text", False, "s"
    ) or not room["expression"] or "budova" not in room["expression"] or "místnost" not in room["expression"]:
        raise RuntimeError("peer_room_key_changed")
    peer_fks = room_fk(conn, PEER)
    if len(peer_fks) != 1 or peer_fks[0]["references_table"] != ROOMS:
        raise RuntimeError("peer_room_fk_changed")
    return target, peer


def preflight(conn, database: str) -> dict:
    target, _ = guard(conn, database)
    if any(name in target for name in NAMES) or room_fk(conn, TABLE):
        raise RuntimeError("location_columns_already_present")
    rows, max_fid = profile(conn)
    return {"rows": rows, "max_fid": max_fid, "columns_to_add": list(NAMES)}


def verify(conn, database: str, before: tuple[int, int | None] | None = None) -> dict:
    target, peer = guard(conn, database)
    for name in NAMES:
        if target.get(name) is None:
            raise RuntimeError("missing_location_column")
        p, t = peer[name], target[name]
        if (t["type"], t["attnotnull"], t["attgenerated"], t["expression"]) != (
            p["type"], p["attnotnull"], p["attgenerated"], p["expression"]
        ):
            raise RuntimeError("location_column_differs_from_peer")
    fks = room_fk(conn, TABLE)
    if len(fks) != 1 or fks[0]["references_table"] != ROOMS or "(mistnost_id)" not in fks[0]["definition"]:
        raise RuntimeError("room_fk_missing_or_changed")
    current = profile(conn)
    if before is not None and current != before:
        raise RuntimeError("table_data_changed")
    return {"rows": current[0], "max_fid": current[1], "location_columns_verified": True,
            "room_fk_verified": True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="preflight",
                        choices=("preflight", "rehearse", "apply", "verify"))
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.action == "apply" and args.confirm != CONFIRMATION:
        raise RuntimeError("confirmation_required")
    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(URL.create(
        "postgresql+psycopg2", username=env["USER"], password=env["PASSWORD"],
        host=env["HOST"], port=int(env["PGPORT"]), database=env["PGDATABASE"]),
        connect_args={"connect_timeout": 5}, hide_parameters=True)
    with engine.connect() as conn:
        tx = conn.begin()
        try:
            conn.exec_driver_sql("SET LOCAL lock_timeout='3s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout='30s'")
            if args.action in ("preflight", "verify"):
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
            if args.action == "verify":
                result = verify(conn, env["PGDATABASE"]) | {"status": "verified"}
            else:
                if args.action != "preflight":
                    conn.exec_driver_sql(f"LOCK TABLE {TABLE} IN ACCESS EXCLUSIVE MODE")
                before = preflight(conn, env["PGDATABASE"])
                if args.action == "preflight":
                    result = before | {"status": "ready"}
                else:
                    conn.exec_driver_sql(
                        f'ALTER TABLE {TABLE} ADD COLUMN budova varchar, '
                        'ADD COLUMN patro varchar, ADD COLUMN "místnost" varchar, '
                        'ADD COLUMN mistnost_id text GENERATED ALWAYS AS '
                        '(budova::text || "místnost"::text) STORED'
                    )
                    conn.exec_driver_sql(
                        f'ALTER TABLE {TABLE} ADD CONSTRAINT vzt_rozvody_mistnost_id_fkey '
                        f'FOREIGN KEY (mistnost_id) REFERENCES {ROOMS}(mistnost_id)'
                    )
                    result = verify(conn, env["PGDATABASE"],
                                    (before["rows"], before["max_fid"])) | {
                        "status": "rehearsed" if args.action == "rehearse" else "applied"
                    }
            if args.action == "apply":
                tx.commit()
            else:
                tx.rollback()
            print(json.dumps(result, ensure_ascii=False))
        except BaseException:
            tx.rollback()
            raise


if __name__ == "__main__":
    main()
