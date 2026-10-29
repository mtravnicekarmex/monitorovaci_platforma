"""Guarded fid sequence migration for evidence.VZT ROZVODY.

Preflight and verify are read-only. Rehearse rolls back its DDL. Apply requires
an explicit confirmation after a separately verified PGDATABASE backup.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
TABLE = 'evidence."VZT ROZVODY"'
SEQUENCE = "vzt_rozvody_fid_seq"
PEER_SEQUENCE = "pozarni_rolety_fid_seq"
DEFAULT = f"nextval('evidence.{SEQUENCE}'::regclass)"
CONFIRMATION = "ADD_VZT_ROZVODY_FID_SEQUENCE"
MAX_BIGINT = 9223372036854775807


def _table_info(conn) -> dict:
    row = conn.exec_driver_sql(
        """SELECT c.oid, c.relkind, pg_get_userbyid(c.relowner) AS owner,
                  format_type(a.atttypid, a.atttypmod) AS fid_type,
                  a.attnotnull, a.attidentity,
                  pg_get_expr(d.adbin, d.adrelid) AS default_expr, d.oid AS default_oid,
                  pg_get_serial_sequence('evidence."VZT ROZVODY"', 'fid') AS owned_sequence,
                  (SELECT count(*) FROM pg_constraint k
                   WHERE k.conrelid = c.oid AND k.contype = 'p'
                     AND k.conkey = ARRAY[a.attnum]) AS fid_pk_count
           FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           JOIN pg_attribute a ON a.attrelid = c.oid AND a.attname = 'fid'
                              AND NOT a.attisdropped
           LEFT JOIN pg_attrdef d ON d.adrelid = c.oid AND d.adnum = a.attnum
           WHERE n.nspname = 'evidence' AND c.relname = 'VZT ROZVODY'"""
    ).mappings().one_or_none()
    if row is None:
        raise RuntimeError("target_table_missing")
    return dict(row)


def _sequence_info(conn, name: str) -> dict | None:
    row = conn.exec_driver_sql(
        """SELECT c.oid, pg_get_userbyid(c.relowner) AS owner,
                  q.seqtypid::regtype::text AS type, q.seqstart, q.seqincrement,
                  q.seqmin, q.seqmax, q.seqcache, q.seqcycle, c.relacl,
                  (SELECT count(*) FROM pg_depend d
                   WHERE d.classid = 'pg_class'::regclass AND d.objid = c.oid
                     AND d.refclassid = 'pg_class'::regclass
                     AND d.refobjsubid > 0 AND d.deptype IN ('a', 'i')) AS owned_by_count
           FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           JOIN pg_sequence q ON q.seqrelid = c.oid
           WHERE n.nspname = 'evidence' AND c.relname = %s AND c.relkind = 'S'""",
        (name,),
    ).mappings().one_or_none()
    return dict(row) if row else None


def _profile(conn) -> tuple[int, int | None]:
    return conn.exec_driver_sql(f"SELECT count(*), max(fid) FROM {TABLE}").one()


def _guard(conn, expected_database: str) -> dict:
    conn.exec_driver_sql("SET LOCAL search_path = pg_catalog")
    if conn.exec_driver_sql("SELECT current_database()").scalar_one() != expected_database:
        raise RuntimeError("wrong_database")
    info = _table_info(conn)
    current_user = conn.exec_driver_sql("SELECT current_user").scalar_one()
    if (info["relkind"], info["owner"], info["fid_type"], info["attnotnull"],
        info["attidentity"], info["fid_pk_count"]) != ("r", current_user, "bigint", True, "", 1):
        raise RuntimeError("unexpected_fid_definition_or_owner")
    peer = _sequence_info(conn, PEER_SEQUENCE)
    if peer is None or (
        peer["owner"], peer["type"], peer["seqincrement"], peer["seqmin"],
        peer["seqmax"], peer["seqcache"], peer["seqcycle"], peer["relacl"],
        peer["owned_by_count"]
    ) != (current_user, "bigint", 1, 1, MAX_BIGINT, 1, False, None, 0):
        raise RuntimeError("peer_sequence_changed")
    return info


def _preflight(conn, expected_database: str) -> dict:
    info = _guard(conn, expected_database)
    if info["default_expr"] is not None or info["owned_sequence"] is not None:
        raise RuntimeError("fid_already_has_default_or_sequence")
    if conn.exec_driver_sql(
        """SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
           WHERE n.nspname='evidence' AND c.relname=%s""", (SEQUENCE,)
    ).scalar_one():
        raise RuntimeError("sequence_name_taken")
    rows, max_fid = _profile(conn)
    if max_fid is not None and max_fid >= MAX_BIGINT:
        raise RuntimeError("fid_sequence_range_exhausted")
    return {"rows": rows, "max_fid": max_fid, "next_fid": max(1, (max_fid or 0) + 1)}


def _verify(conn, expected_database: str, original_profile=None) -> dict:
    info = _guard(conn, expected_database)
    if info["default_expr"] != DEFAULT or info["owned_sequence"] is not None:
        raise RuntimeError("unexpected_fid_default_or_ownership")
    seq = _sequence_info(conn, SEQUENCE)
    if seq is None or (
        seq["owner"], seq["type"], seq["seqincrement"], seq["seqmin"],
        seq["seqmax"], seq["seqcache"], seq["seqcycle"], seq["relacl"],
        seq["owned_by_count"]
    ) != (info["owner"], "bigint", 1, 1, MAX_BIGINT, 1, False, None, 0):
        raise RuntimeError("unexpected_sequence_definition")
    dependency_count = conn.exec_driver_sql(
        """SELECT count(*) FROM pg_depend d
           WHERE d.classid='pg_attrdef'::regclass AND d.objid=%s
             AND d.refclassid='pg_class'::regclass AND d.refobjid=%s AND d.deptype='n'""",
        (info["default_oid"], seq["oid"]),
    ).scalar_one()
    if dependency_count != 1:
        raise RuntimeError("default_not_linked_to_sequence")
    profile = _profile(conn)
    if original_profile is not None and profile != original_profile:
        raise RuntimeError("table_data_changed")
    return {"rows": profile[0], "max_fid": profile[1],
            "sequence_start": seq["seqstart"], "fid_default_verified": True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="preflight",
                        choices=("preflight", "rehearse", "apply", "verify"))
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.action == "apply" and args.confirm != CONFIRMATION:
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
            if args.action in ("preflight", "verify"):
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
            if args.action == "verify":
                result = _verify(conn, env["PGDATABASE"]) | {"status": "verified"}
            else:
                if args.action != "preflight":
                    conn.exec_driver_sql(f"LOCK TABLE {TABLE} IN ACCESS EXCLUSIVE MODE")
                before = _preflight(conn, env["PGDATABASE"])
                if args.action == "preflight":
                    result = before | {"status": "ready"}
                else:
                    conn.exec_driver_sql(
                        f"CREATE SEQUENCE evidence.{SEQUENCE} AS bigint INCREMENT BY 1 "
                        f"MINVALUE 1 NO MAXVALUE START WITH {before['next_fid']} CACHE 1 NO CYCLE"
                    )
                    conn.exec_driver_sql(f"ALTER TABLE {TABLE} ALTER COLUMN fid SET DEFAULT {DEFAULT}")
                    result = _verify(conn, env["PGDATABASE"],
                                     (before["rows"], before["max_fid"])) | {
                        "status": "rehearsed" if args.action == "rehearse" else "applied"
                    }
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
