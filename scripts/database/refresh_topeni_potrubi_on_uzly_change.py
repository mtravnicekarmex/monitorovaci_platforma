"""Refresh heating pipe assignments after every change to heating nodes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
CONFIRMATION = "REFRESH_TOPENI_POTRUBI_ON_UZLY_CHANGE"
NODE_TABLE = "evidence.topeni_uzly"
PIPE_TABLE = "evidence.topeni_potrubi"
NETWORK_TRIGGER = "trg_recompute_topeni_from_topeni_uzly"
OPEN_TRIGGER = "trg_update_topeni_potrubi_otevreno_from_uzly"

REFRESH_FUNCTION = """
CREATE OR REPLACE FUNCTION evidence.trg_refresh_topeni_potrubi_from_uzly()
RETURNS trigger LANGUAGE plpgsql AS $function$
DECLARE
    refreshed_count bigint;
BEGIN
    -- The existing pipe trigger derives endpoints, circuit, source and openness
    -- from current node data. Its statement trigger then recomputes heat flow.
    UPDATE evidence.topeni_potrubi SET geom = geom;
    GET DIAGNOSTICS refreshed_count = ROW_COUNT;
    IF refreshed_count = 0 THEN
        PERFORM evidence.recompute_topeni_network();
    END IF;
    RETURN NULL;
END;
$function$
"""

NEW_TRIGGER = """
CREATE TRIGGER trg_recompute_topeni_from_topeni_uzly
AFTER INSERT OR UPDATE OR DELETE ON evidence.topeni_uzly
FOR EACH STATEMENT
EXECUTE FUNCTION evidence.trg_refresh_topeni_potrubi_from_uzly()
"""


def triggers(conn) -> dict[str, str]:
    rows = conn.exec_driver_sql(
        """SELECT t.tgname, pg_get_triggerdef(t.oid)
           FROM pg_trigger t
           WHERE t.tgrelid = to_regclass(%s) AND NOT t.tgisinternal""",
        (NODE_TABLE,),
    ).all()
    return dict(rows)


def preflight(conn, database: str) -> dict:
    conn.exec_driver_sql("SET LOCAL search_path=pg_catalog,postgis")
    if conn.exec_driver_sql("SELECT current_database()").scalar_one() != database:
        raise RuntimeError("wrong_database")
    if conn.exec_driver_sql(
        "SELECT pg_get_userbyid(relowner) = current_user FROM pg_class WHERE oid=to_regclass(%s)",
        (NODE_TABLE,),
    ).scalar_one_or_none() is not True:
        raise RuntimeError("node_table_owner_changed")
    current = triggers(conn)
    network = current.get(NETWORK_TRIGGER, "")
    opened = current.get(OPEN_TRIGGER, "")
    if (
        "AFTER INSERT OR DELETE OR UPDATE OF typ, topny_okruh, zdroj_tepla_id, otevreno"
        not in network
        or "FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_recompute_topeni_network()" not in network
        or "AFTER UPDATE OF otevreno" not in opened
        or "FOR EACH ROW EXECUTE FUNCTION evidence.trg_update_topeni_potrubi_otevreno_from_uzly()"
        not in opened
        or len(current) != 2
    ):
        raise RuntimeError("unexpected_node_trigger_contract")
    for name in ("trg_fill_topeni_potrubi", "trg_recompute_topeni_from_topeni_potrubi"):
        if not conn.exec_driver_sql(
            "SELECT EXISTS (SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass(%s) AND tgname=%s AND tgenabled='O')",
            (PIPE_TABLE, name),
        ).scalar_one():
            raise RuntimeError("pipe_trigger_missing_or_disabled")
    node_count = conn.exec_driver_sql(f"SELECT count(*) FROM {NODE_TABLE}").scalar_one()
    pipe_count, null_geom = conn.exec_driver_sql(
        f"SELECT count(*), count(*) FILTER (WHERE geom IS NULL) FROM {PIPE_TABLE}"
    ).one()
    if null_geom:
        raise RuntimeError("pipe_geometry_missing")
    return {"node_count": node_count, "pipe_count": pipe_count}


def install(conn) -> None:
    conn.exec_driver_sql(REFRESH_FUNCTION)
    conn.exec_driver_sql(f"DROP TRIGGER {NETWORK_TRIGGER} ON {NODE_TABLE}")
    conn.exec_driver_sql(f"DROP TRIGGER {OPEN_TRIGGER} ON {NODE_TABLE}")
    conn.exec_driver_sql(NEW_TRIGGER)


def verify(conn, database: str) -> dict:
    conn.exec_driver_sql("SET LOCAL search_path=pg_catalog,postgis")
    if conn.exec_driver_sql("SELECT current_database()").scalar_one() != database:
        raise RuntimeError("wrong_database")
    current = triggers(conn)
    definition = current.get(NETWORK_TRIGGER, "")
    if (
        len(current) != 1
        or "AFTER INSERT OR DELETE OR UPDATE ON evidence.topeni_uzly" not in definition
        or "FOR EACH STATEMENT EXECUTE FUNCTION evidence.trg_refresh_topeni_potrubi_from_uzly()"
        not in definition
        or not conn.exec_driver_sql(
            "SELECT tgenabled='O' FROM pg_trigger WHERE tgrelid=to_regclass(%s) AND tgname=%s",
            (NODE_TABLE, NETWORK_TRIGGER),
        ).scalar_one()
    ):
        raise RuntimeError("refresh_trigger_not_installed")
    return {"node_trigger_verified": True}


def prove_unrelated_node_update(conn, pipe_count: int) -> dict:
    # The savepoint keeps the DDL but discards all test writes and heat recomputation.
    conn.exec_driver_sql("SAVEPOINT refresh_proof")
    try:
        before = dict(conn.exec_driver_sql(
            f"SELECT fid, ctid::text FROM {PIPE_TABLE}"
        ).all())
        changed = conn.exec_driver_sql(
            f"UPDATE {NODE_TABLE} SET geom=geom WHERE fid=(SELECT min(fid) FROM {NODE_TABLE})"
        ).rowcount
        if changed != 1:
            raise RuntimeError("proof_node_missing")
        after = dict(conn.exec_driver_sql(
            f"SELECT fid, ctid::text FROM {PIPE_TABLE}"
        ).all())
        refreshed = sum(before.get(fid) != location for fid, location in after.items())
        if refreshed != pipe_count:
            raise RuntimeError("proof_pipe_refresh_incomplete")
        return {"proof_node_updates": changed, "proof_pipe_refreshes": refreshed}
    finally:
        conn.exec_driver_sql("ROLLBACK TO SAVEPOINT refresh_proof")
        conn.exec_driver_sql("RELEASE SAVEPOINT refresh_proof")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "rehearse", "apply", "verify"))
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.action == "apply" and args.confirm != CONFIRMATION:
        raise RuntimeError("confirmation_required")

    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create(
            "postgresql+psycopg2", username=env["USER"], password=env["PASSWORD"],
            host=env["HOST"], port=int(env["PGPORT"]), database=env["PGDATABASE"],
        ),
        connect_args={"connect_timeout": 5}, hide_parameters=True,
    )
    with engine.connect() as conn:
        tx = conn.begin()
        try:
            conn.exec_driver_sql("SET LOCAL lock_timeout='3s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout='120s'")
            if args.action in ("preflight", "verify"):
                conn.exec_driver_sql("SET TRANSACTION READ ONLY")
            if args.action == "verify":
                result = verify(conn, env["PGDATABASE"]) | {"status": "verified"}
            else:
                baseline = preflight(conn, env["PGDATABASE"])
                if args.action == "preflight":
                    result = baseline | {"status": "ready"}
                else:
                    install(conn)
                    result = (baseline | verify(conn, env["PGDATABASE"])
                              | prove_unrelated_node_update(conn, baseline["pipe_count"])
                              | {"status": "rehearsed" if args.action == "rehearse" else "applied"})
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
