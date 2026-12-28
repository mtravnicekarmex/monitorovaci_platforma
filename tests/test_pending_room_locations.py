"""Exercise the room migration in session-local PostgreSQL tables."""

import os
from pathlib import Path

import psycopg2
import pytest
from psycopg2 import sql


MIGRATION = Path(__file__).resolve().parents[1] / "scripts/database/resolve_pending_room_locations.sql"
LAYERS = ("RACKY", "plynovodni_uzly", "vodovodni_uzly")


@pytest.mark.parametrize("separator", ["", "_"])
def test_location_can_precede_room_and_follow_renumbering(separator):
    dsn = os.getenv("TEST_ROOM_PAIRING_DSN")
    if not dsn:
        pytest.skip("Set TEST_ROOM_PAIRING_DSN to run the PostgreSQL test in temporary tables")
    with psycopg2.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(sql.SQL("""
            CREATE TEMP TABLE "MÍSTNOSTI" (
                budova text, "místnost" text,
                mistnost_id text GENERATED ALWAYS AS (budova || {} || "místnost") STORED UNIQUE
            )
        """).format(sql.Literal(separator)))
        layers = [sql.Identifier("pg_temp", name) for name in LAYERS]
        for layer in layers:
            cur.execute(sql.SQL("""
                CREATE TEMP TABLE {} (budova text, "místnost" text,
                    mistnost_id text GENERATED ALWAYS AS (budova || "místnost") STORED)
            """).format(layer))
            cur.execute(sql.SQL("INSERT INTO {} VALUES ('A','1'),('B','1'),('A','')").format(layer))
        script = MIGRATION.read_text(encoding="utf-8").strip()
        assert script.startswith("BEGIN;") and script.endswith("COMMIT;")
        cur.execute(script[len("BEGIN;"):-len("COMMIT;")].replace("evidence.", "pg_temp."))
        for layer in layers:
            cur.execute(sql.SQL("SELECT count(mistnost_id) FROM {}").format(layer))
            assert cur.fetchone() == (0,)
        cur.execute("""INSERT INTO pg_temp."MÍSTNOSTI" VALUES ('A','1')""")
        for layer in layers:
            cur.execute(sql.SQL("SELECT mistnost_id FROM {} ORDER BY budova, \"místnost\"").format(layer))
            assert cur.fetchall() == [(None,), (f"A{separator}1",), (None,)]
        cur.execute("""UPDATE pg_temp."MÍSTNOSTI" SET "místnost"='2' WHERE budova='A'""")
        for layer in layers:
            cur.execute(sql.SQL("""
                SELECT "místnost",mistnost_id FROM {} WHERE mistnost_id IS NOT NULL
            """).format(layer))
            assert cur.fetchall() == [("2", f"A{separator}2")]
            cur.execute(sql.SQL("""
                INSERT INTO {} (budova,"místnost") VALUES ('A','2') RETURNING mistnost_id
            """).format(layer))
            assert cur.fetchone() == (f"A{separator}2",)
            cur.execute(sql.SQL("""
                UPDATE {} SET "místnost"='3' WHERE mistnost_id IS NOT NULL RETURNING mistnost_id
            """).format(layer))
            assert cur.fetchall() == [(None,), (None,)]
        conn.rollback()


def test_room_format_preserves_both_room_links_and_pending_equipment():
    from scripts.database.migrate_room_codes import CODE_TABLES, HEATING, LIFTS, MASTER, SERVED, STRICT, migrate

    dsn = os.getenv("TEST_ROOM_PAIRING_DSN")
    if not dsn:
        pytest.skip("Set TEST_ROOM_PAIRING_DSN to run the PostgreSQL test in temporary tables")
    with psycopg2.connect(dsn) as conn, conn.cursor() as cur:
        for name in CODE_TABLES + (HEATING, LIFTS, "OPTICKÉ VANY", "SWITCHE", "MAR CPU a převodníky"):
            room = sql.Identifier("mistnost" if name == HEATING else "místnost")
            columns = sql.SQL("fid bigint primary key, budova varchar, {} varchar").format(room)
            if name in CODE_TABLES:
                columns += sql.SQL(', mistnost_id text generated always as (budova || "místnost") stored')
            if name == MASTER:
                columns += sql.SQL(" unique")
            if name == SERVED:
                columns += sql.SQL(", obsluhovana_mistnost_id text")
            cur.execute(sql.SQL("CREATE TEMP TABLE {} ({})").format(sql.Identifier(name), columns))

        for name in STRICT:
            cur.execute(sql.SQL('ALTER TABLE {} ADD FOREIGN KEY (mistnost_id) REFERENCES pg_temp."MÍSTNOSTI"(mistnost_id)').format(sql.Identifier("pg_temp", name)))
        cur.execute('ALTER TABLE pg_temp.vzt_rozvody_uzly ADD FOREIGN KEY (obsluhovana_mistnost_id) REFERENCES pg_temp."MÍSTNOSTI"(mistnost_id)')
        cur.execute("""INSERT INTO pg_temp."MÍSTNOSTI" VALUES (1,'S1','1.01'),(2,'S1','_venku')""")
        cur.execute("""INSERT INTO pg_temp.vzt_rozvody_uzly (fid,budova,"místnost",obsluhovana_mistnost_id)
                       VALUES (3,'S1','1.01','S1_venku')""")
        cur.execute("""INSERT INTO pg_temp."RACKY" VALUES (4,'S1','2.02')""")
        script = MIGRATION.read_text(encoding="utf-8").strip()
        cur.execute(script.removeprefix("BEGIN;").removesuffix("COMMIT;").replace("evidence.", "pg_temp."))

        cur.execute("SELECT pg_my_temp_schema()::regnamespace::text")
        schema = cur.fetchone()[0]
        assert migrate(cur, schema) == "converted"
        cur.execute('SELECT mistnost_id, obsluhovana_mistnost_id FROM pg_temp.vzt_rozvody_uzly')
        assert cur.fetchone() == ("S1_1.01", "S1_venku")
        cur.execute('SELECT "místnost" FROM pg_temp."MÍSTNOSTI" WHERE fid=2')
        assert cur.fetchone() == ("venku",)
        cur.execute('SELECT mistnost_id FROM pg_temp."RACKY"')
        assert cur.fetchone() == (None,)
        cur.execute("""INSERT INTO pg_temp."MÍSTNOSTI" VALUES (5,'S1','2.02')""")
        cur.execute('SELECT mistnost_id FROM pg_temp."RACKY"')
        assert cur.fetchone() == ("S1_2.02",)
        cur.execute("""UPDATE pg_temp."MÍSTNOSTI" SET "místnost"='1.09' WHERE fid=1""")
        cur.execute("""UPDATE pg_temp."MÍSTNOSTI" SET "místnost"='dvur' WHERE fid=2""")
        cur.execute('SELECT "místnost", mistnost_id, obsluhovana_mistnost_id FROM pg_temp.vzt_rozvody_uzly')
        assert cur.fetchone() == ("1.09", "S1_1.09", "S1_dvur")
        assert migrate(cur, schema) == "already_applied"
        conn.rollback()
