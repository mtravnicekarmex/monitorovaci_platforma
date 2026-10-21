"""Guarded sequence/default migration for evidence fire-door fid.

Preflight is read-only. Rehearsal rolls all DDL back. Apply needs an exact
confirmation and a fresh, separately verified PGDATABASE backup.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
TABLE = "POŽÁRNÍ ROLETY"
PEER_SEQUENCE = "rychlobezne_rolety_fid_seq"
SEQUENCE = "pozarni_rolety_fid_seq"
EXPECTED_DEFAULT = f"nextval('evidence.{SEQUENCE}'::regclass)"
CONFIRMATION = "ADD_POZARNI_ROLETY_FID_SEQUENCE"
MAX_BIGINT = 9223372036854775807


def _table_info(conn) -> dict:
    info = conn.exec_driver_sql(
        """SELECT c.oid, c.relkind, pg_get_userbyid(c.relowner) AS owner,
                  format_type(a.atttypid, a.atttypmod) AS fid_type,
                  a.attnotnull, a.attidentity, a.attnum,
                  pg_get_expr(ad.adbin, ad.adrelid) AS default_expr,
                  ad.oid AS default_oid,
                  pg_get_serial_sequence(format('%%I.%%I', n.nspname, c.relname), 'fid') AS owned_sequence,
                  (SELECT count(*) FROM pg_constraint k WHERE k.conrelid = c.oid
                     AND k.contype = 'p' AND k.conkey = ARRAY[a.attnum]) AS fid_pk_count
           FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           JOIN pg_attribute a ON a.attrelid = c.oid AND a.attname = 'fid' AND NOT a.attisdropped
           LEFT JOIN pg_attrdef ad ON ad.adrelid = c.oid AND ad.adnum = a.attnum
           WHERE n.nspname = 'evidence' AND c.relname = %s""",
        (TABLE,),
    ).mappings().one()
    return dict(info)


def _sequence_info(conn, name: str) -> dict | None:
    row = conn.exec_driver_sql(
        """SELECT s.oid, pg_get_userbyid(s.relowner) AS owner,
                  q.seqtypid::regtype::text AS type, q.seqstart, q.seqincrement,
                  q.seqmin, q.seqmax, q.seqcache, q.seqcycle,
                  s.relacl,
                  (SELECT count(*) FROM pg_depend d WHERE d.classid = 'pg_class'::regclass
                     AND d.objid = s.oid AND d.refclassid = 'pg_class'::regclass
                     AND d.refobjsubid > 0 AND d.deptype IN ('a', 'i')) AS owned_by_count
           FROM pg_class s JOIN pg_namespace n ON n.oid = s.relnamespace
           JOIN pg_sequence q ON q.seqrelid = s.oid
           WHERE n.nspname = 'evidence' AND s.relname = %s AND s.relkind = 'S'""",
        (name,),
    ).mappings().one_or_none()
    return dict(row) if row else None


def _sequence_name_free(conn) -> bool:
    return conn.exec_driver_sql(
        """SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
           WHERE n.nspname = 'evidence' AND c.relname = %s""",
        (SEQUENCE,),
    ).scalar_one() == 0


def _profile(conn) -> tuple[int, int | None]:
    return conn.exec_driver_sql('SELECT count(*), max(fid) FROM evidence."POŽÁRNÍ ROLETY"').one()


def _base_guard(conn) -> dict:
    conn.exec_driver_sql("SET LOCAL search_path = pg_catalog")
    env = RepositoryEnv(str(ROOT / ".env"))
    if conn.exec_driver_sql("SELECT current_database()").scalar_one() != env["PGDATABASE"]:
        raise RuntimeError("wrong_database")
    current_user = conn.exec_driver_sql("SELECT current_user").scalar_one()
    info = _table_info(conn)
    if (info["relkind"], info["owner"], info["fid_type"], info["attnotnull"],
        info["attidentity"], info["fid_pk_count"]) != ("r", current_user, "bigint", True, "", 1):
        raise RuntimeError("unexpected_fid_definition_or_owner")
    peer = _sequence_info(conn, PEER_SEQUENCE)
    if peer is None or (
        peer["owner"], peer["type"], peer["seqstart"], peer["seqincrement"],
        peer["seqmin"], peer["seqmax"], peer["seqcache"], peer["seqcycle"],
        peer["relacl"], peer["owned_by_count"]
    ) != (current_user, "bigint", 1, 1, 1, MAX_BIGINT, 1, False, None, 0):
        raise RuntimeError("peer_sequence_changed")
    return info


def _preflight(conn) -> dict:
    info = _base_guard(conn)
    if info["default_expr"] is not None or info["owned_sequence"] is not None:
        raise RuntimeError("fid_already_has_default_or_sequence")
    if not _sequence_name_free(conn):
        raise RuntimeError("sequence_name_taken")
    rows, max_fid = _profile(conn)
    if max_fid is not None and max_fid >= MAX_BIGINT:
        raise RuntimeError("fid_sequence_range_exhausted")
    next_fid = max(1, (max_fid or 0) + 1)
    return {"rows": rows, "max_fid": max_fid, "next_fid": next_fid}


def _verify(conn, expected_profile: tuple[int, int | None] | None = None) -> dict:
    info = _base_guard(conn)
    if info["default_expr"] != EXPECTED_DEFAULT or info["owned_sequence"] is not None:
        raise RuntimeError("unexpected_fid_default_or_ownership")
    seq = _sequence_info(conn, SEQUENCE)
    if seq is None or (
        seq["owner"], seq["type"], seq["seqincrement"], seq["seqmin"],
        seq["seqmax"], seq["seqcache"], seq["seqcycle"], seq["relacl"], seq["owned_by_count"]
    ) != (info["owner"], "bigint", 1, 1, MAX_BIGINT, 1, False, None, 0):
        raise RuntimeError("unexpected_sequence_definition")
    linked = conn.exec_driver_sql(
        """SELECT count(*) FROM pg_depend d WHERE d.classid = 'pg_attrdef'::regclass
           AND d.objid = %s AND d.refclassid = 'pg_class'::regclass
           AND d.refobjid = %s AND d.deptype = 'n'""",
        (info["default_oid"], seq["oid"]),
    ).scalar_one()
    if linked != 1:
        raise RuntimeError("default_not_linked_to_sequence")
    profile = _profile(conn)
    if expected_profile is not None and profile != expected_profile:
        raise RuntimeError("table_data_changed")
    return {"rows": profile[0], "sequence_start": seq["seqstart"], "fid_default_verified": True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=("preflight", "rehearse", "apply", "verify"), default="preflight")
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
                result = _verify(conn) | {"status": "verified"}
            else:
                if args.action != "preflight":
                    conn.exec_driver_sql('LOCK TABLE evidence."POŽÁRNÍ ROLETY" IN ACCESS EXCLUSIVE MODE')
                before = _preflight(conn)
                if args.action == "preflight":
                    result = before | {"status": "ready"}
                else:
                    conn.exec_driver_sql(
                        f"CREATE SEQUENCE evidence.{SEQUENCE} AS bigint INCREMENT BY 1 "
                        f"MINVALUE 1 NO MAXVALUE START WITH {before['next_fid']} CACHE 1 NO CYCLE"
                    )
                    conn.exec_driver_sql(
                        f'ALTER TABLE evidence."POŽÁRNÍ ROLETY" ALTER COLUMN fid SET DEFAULT {EXPECTED_DEFAULT}'
                    )
                    result = _verify(conn, (before["rows"], before["max_fid"])) | {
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
