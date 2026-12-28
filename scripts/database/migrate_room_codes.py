"""Migrate room codes on PostgreSQL 18. Default mode is a read-only audit."""

import argparse
from pathlib import Path

import psycopg2
from decouple import RepositoryEnv
from psycopg2 import sql


MASTER = "MÍSTNOSTI"
SERVED = "vzt_rozvody_uzly"
STRICT = (
    "BOJLERY", "DVEŘE", "HASÍCÍ PŘÍSTROJE", "KLIMATIZACE", "MAR SKŘÍNĚ",
    "PLYNOVÁ ZAŘÍZENÍ", "POSUVNÉ DVEŘE", "POŽÁRNÍ ROLETY", "RADIÁTORY",
    "ROZVODOVÉ SKŘÍNĚ", "RYCHLOBĚŽNÉ ROLETY", "SEKČNÍ VRATA", "SPALINOVÉ CESTY",
    "TLAKOVÉ NÁDOBY", "VZT", "VZT ROZVODY", SERVED,
)
ALREADY_PAIRED = ("RACKY", "plynovodni_uzly", "vodovodni_uzly")
NEWLY_PAIRED = (
    "ELEKTRICKÉ KOTLE", "HYDRANTY", "chladivove_potrubi", "chladivove_uzly",
    "plynovod", "plynovodni_potrubi", "topeni_potrubi", "vodovodni_potrubi",
)
PAIRED = ALREADY_PAIRED + NEWLY_PAIRED
CODE_TABLES = (MASTER,) + STRICT + PAIRED
HEATING = "topeni_uzly"
LIFTS = "ZDVIHACÍ PLOŠINY"


def execute(cur, query, *identifiers, params=None):
    cur.execute(sql.SQL(query).format(*(sql.Identifier(*parts) for parts in identifiers)), params)


def generated_tables(cur, schema):
    cur.execute("""
        SELECT t.relname, a.attgenerated, pg_get_expr(d.adbin,d.adrelid)
        FROM pg_class t JOIN pg_namespace n ON n.oid=t.relnamespace
        JOIN pg_attribute a ON a.attrelid=t.oid AND a.attname='mistnost_id' AND NOT a.attisdropped
        LEFT JOIN pg_attrdef d ON d.adrelid=t.oid AND d.adnum=a.attnum
        WHERE n.nspname=%s AND t.relkind='r'
    """, (schema,))
    rows = cur.fetchall()
    if {r[0] for r in rows} != set(CODE_TABLES):
        raise ValueError("unexpected_room_table_inventory")
    return {name: expr for name, generated, expr in rows if generated == 's'}


def snapshot(cur, schema):
    """Compare physical/served room identities and every unrelated field by feature PK."""
    state = {}
    for name in CODE_TABLES + (HEATING, LIFTS, "OPTICKÉ VANY", "SWITCHE", "MAR CPU a převodníky"):
        room = "mistnost" if name == HEATING else "místnost"
        served = 's.fid' if name == SERVED else 'NULL::bigint'
        extra = sql.SQL('LEFT JOIN {} s ON s.mistnost_id=z.obsluhovana_mistnost_id').format(
            sql.Identifier(schema, MASTER)) if name == SERVED else sql.SQL('')
        cur.execute("""SELECT attname FROM pg_attribute WHERE attrelid=%s::regclass AND attnum>0
                       AND NOT attisdropped AND attname <> ALL(%s) ORDER BY attnum""",
                    (sql.Identifier(schema,name).as_string(cur),["mistnost_id","obsluhovana_mistnost_id",room]))
        fields = sql.SQL(",").join(sql.Identifier("z",col) for col, in cur.fetchall())
        room_match = sql.SQL('m."místnost"=z.{}').format(sql.Identifier(room))
        if name == LIFTS:
            # This layer already calls the outdoor room "venku".
            room_match = sql.SQL("""(CASE WHEN m."místnost"='_venku' THEN 'venku' ELSE m."místnost" END)
                                    =(CASE WHEN z."místnost"='_venku' THEN 'venku' ELSE z."místnost" END)""")
        cur.execute(sql.SQL("""
            SELECT z.fid, md5(ROW({fields})::text),
                   CASE WHEN z.{room}='_venku' THEN 'venku' ELSE z.{room} END, m.fid, {served}
            FROM {layer} z LEFT JOIN {master} m ON z.budova=m.budova AND {room_match}
            {extra} ORDER BY z.fid
        """).format(room=sql.Identifier(room), served=sql.SQL(served), extra=extra, fields=fields,room_match=room_match,
                    layer=sql.Identifier(schema,name), master=sql.Identifier(schema,MASTER)))
        state[name] = cur.fetchall()
    return state


def verify(cur, schema):
    generated = generated_tables(cur, schema)
    if set(generated) != {MASTER, *STRICT} or not all("kod_mistnosti(" in x for x in generated.values()):
        raise ValueError("unexpected_target_expressions")
    for name in CODE_TABLES:
        execute(cur, """
            SELECT count(*) FROM {} z LEFT JOIN {} m
              ON (z.budova,z."místnost")=(m.budova,m."místnost")
            WHERE z.mistnost_id IS DISTINCT FROM m.mistnost_id OR z."místnost"='_venku'
               OR (m.mistnost_id IS NOT NULL AND m.mistnost_id <> m.budova || '_' || m."místnost")
        """, (schema,name), (schema,MASTER))
        if cur.fetchone()[0]:
            raise ValueError("room_code_mismatch:" + name)
    cur.execute("""
        SELECT ns.nspname, t.relname, ARRAY(
            SELECT a.attname FROM unnest(f.conkey) WITH ORDINALITY k(num, i)
            JOIN pg_attribute a ON a.attrelid=t.oid AND a.attnum=k.num ORDER BY k.i)
        FROM pg_constraint f JOIN pg_class t ON t.oid=f.conrelid
        JOIN pg_namespace ns ON ns.oid=t.relnamespace
        WHERE f.confrelid=%s::regclass AND f.contype='f' AND f.convalidated AND f.confupdtype='c'
    """, (sql.Identifier(schema, MASTER).as_string(cur),))
    cascades = {(ns, name, tuple(columns)) for ns, name, columns in cur.fetchall()}
    expected = {(schema, name, ("budova", "místnost")) for name in STRICT}
    expected.update((schema, name, ("budova", "místnost", "mistnost_id")) for name in PAIRED)
    expected.update(((schema, HEATING, ("budova", "mistnost")), (schema, SERVED, ("obsluhovana_mistnost_id",))))
    if cascades != expected:
        raise ValueError("room_cascade_inventory_mismatch")
    cur.execute("""
        SELECT t.relname, g.tgname FROM pg_trigger g JOIN pg_class t ON t.oid=g.tgrelid
        JOIN pg_namespace n ON n.oid=t.relnamespace WHERE n.nspname=%s
        AND NOT g.tgisinternal AND g.tgenabled IN ('O','A')
    """, (schema,))
    triggers = set(cur.fetchall())
    required = {(t, name) for t in PAIRED for name in ("umisteni_zamkni_parovani", "umisteni_dopln_mistnost_id")}
    required.update((MASTER, name) for name in ("mistnosti_zamkni_parovani", "mistnosti_prirad_cekajici", "prejmenuj_mistnost_plosiny"))
    required.update((t, "prazdne_umisteni_na_null") for t in (MASTER, HEATING) + STRICT)
    if not required <= triggers:
        raise ValueError("room_trigger_inventory_mismatch")


def migrate(cur, schema="evidence"):
    cur.execute("SET LOCAL lock_timeout='4s'")
    cur.execute("SET LOCAL statement_timeout='120s'")
    locked = CODE_TABLES + (HEATING, LIFTS, "OPTICKÉ VANY", "SWITCHE", "MAR CPU a převodníky")
    cur.execute(sql.SQL("LOCK TABLE {} IN ACCESS EXCLUSIVE MODE").format(sql.SQL(", ").join(
        sql.Identifier(schema,t) for t in sorted(locked))))
    generated = generated_tables(cur, schema)
    if set(generated) == {MASTER, *STRICT}:
        verify(cur,schema)
        return "already_applied"
    if set(generated) != {MASTER, *STRICT, *NEWLY_PAIRED} or any(
        x != '((budova)::text || ("místnost")::text)' for x in generated.values()
    ):
        raise ValueError("unexpected_source_expressions")
    before = snapshot(cur,schema)
    master = (schema,MASTER)
    execute(cur, """CREATE TEMP TABLE room_code_served ON COMMIT DROP AS
                    SELECT z.fid AS device,m.fid AS room FROM {} z JOIN {} m
                    ON z.obsluhovana_mistnost_id=m.mistnost_id""", (schema,SERVED),master)
    cur.execute("""
        SELECT n.nspname,t.relname,f.conname,ARRAY(
            SELECT a.attname FROM unnest(f.conkey) WITH ORDINALITY k(num,i)
            JOIN pg_attribute a ON a.attrelid=t.oid AND a.attnum=k.num ORDER BY k.i)
        FROM pg_constraint f JOIN pg_class t ON t.oid=f.conrelid
        JOIN pg_namespace n ON n.oid=t.relnamespace WHERE f.contype='f' AND f.confrelid=%s::regclass
    """,(sql.Identifier(*master).as_string(cur),))
    fks = cur.fetchall()
    expected = {(n,("mistnost_id",)) for n in STRICT} | {
        (n,("budova","místnost","mistnost_id")) for n in ALREADY_PAIRED}
    expected.add((SERVED,("obsluhovana_mistnost_id",)))
    if {(t,tuple(keys)) for ns,t,_,keys in fks if ns==schema} != expected or len(fks)!=len(expected):
        raise ValueError("unexpected_source_foreign_keys")
    for ns,t,fk,keys in fks:
        execute(cur,"ALTER TABLE {} DROP CONSTRAINT {}",(ns,t),(fk,))

    execute(cur, """CREATE FUNCTION {}(b text, r text) RETURNS text LANGUAGE sql
                    IMMUTABLE STRICT PARALLEL SAFE RETURN CASE WHEN btrim(b)<>'' AND btrim(r)<>''
                    THEN b || '_' || r END""",(schema,"kod_mistnosti"))
    for t in (MASTER,) + STRICT:
        execute(cur,'ALTER TABLE {} ALTER COLUMN mistnost_id SET EXPRESSION AS ({}(budova,"místnost"))',
                (schema,t),(schema,"kod_mistnosti"))
    for t in NEWLY_PAIRED:
        execute(cur,"ALTER TABLE {} ALTER COLUMN mistnost_id DROP EXPRESSION",(schema,t))
        execute(cur,'CREATE TRIGGER umisteni_zamkni_parovani BEFORE INSERT OR UPDATE OF budova,"místnost",mistnost_id ON {} FOR EACH STATEMENT EXECUTE FUNCTION {}()',
                (schema,t),(schema,"trg_zamkni_parovani_mistnosti"))
        execute(cur,'CREATE TRIGGER umisteni_dopln_mistnost_id BEFORE INSERT OR UPDATE OF budova,"místnost",mistnost_id ON {} FOR EACH ROW EXECUTE FUNCTION {}()',
                (schema,t),(schema,"trg_dopln_mistnost_id"))

    # Keep the room-side trigger's layer list identical to the device-side list.
    cur.execute(sql.SQL("""
        CREATE OR REPLACE FUNCTION {}() RETURNS trigger LANGUAGE plpgsql AS $fn$
        DECLARE layer regclass; waiting boolean;
        BEGIN
          IF NEW.mistnost_id IS NULL THEN RETURN NULL; END IF;
          IF TG_OP='UPDATE' AND (NEW.budova,NEW."místnost") IS NOT DISTINCT FROM
                                (OLD.budova,OLD."místnost") THEN RETURN NULL; END IF;
          FOREACH layer IN ARRAY ARRAY[{}] LOOP
            EXECUTE format('SELECT EXISTS(SELECT FROM %s WHERE mistnost_id IS NULL
                           AND budova=$1 AND "místnost"=$2)',layer)
              INTO waiting USING NEW.budova,NEW."místnost";
            IF waiting THEN
              EXECUTE format('UPDATE %s SET mistnost_id=$3 WHERE mistnost_id IS NULL
                             AND budova=$1 AND "místnost"=$2',layer)
                USING NEW.budova,NEW."místnost",NEW.mistnost_id;
            END IF;
          END LOOP;
          RETURN NULL;
        END $fn$
    """).format(sql.Identifier(schema,"trg_prirad_cekajici_umisteni"),sql.SQL(", ").join(
        sql.SQL("{}::regclass").format(sql.Literal(sql.Identifier(schema,t).as_string(cur))) for t in PAIRED)))

    for t in (MASTER,) + STRICT + PAIRED + (HEATING, LIFTS):
        room = ("mistnost" if t == HEATING else "místnost",)
        execute(cur,"SELECT EXISTS (SELECT FROM {} WHERE {}='_venku')",(schema,t),room)
        if cur.fetchone()[0]:
            execute(cur,"UPDATE {} SET {}='venku' WHERE {}='_venku'",(schema,t),room,room)
    execute(cur,"""ALTER TABLE {} ADD CONSTRAINT mistnosti_oznaceni_bez_oddelovace
                   CHECK (strpos(budova,'_')=0 AND strpos("místnost",'_')=0),
                   ADD CONSTRAINT mistnosti_budova_oznaceni UNIQUE (budova,"místnost")""",master)
    execute(cur,"""CREATE FUNCTION {}() RETURNS trigger LANGUAGE plpgsql AS $fn$
                   BEGIN
                     IF btrim(NEW.budova)='' THEN NEW.budova:=NULL; END IF;
                     IF TG_TABLE_NAME='topeni_uzly' THEN
                       IF btrim(NEW.mistnost)='' THEN NEW.mistnost:=NULL; END IF;
                     ELSIF btrim(NEW."místnost")='' THEN NEW."místnost":=NULL;
                     END IF;
                     RETURN NEW;
                   END $fn$""",(schema,"trg_prazdne_umisteni_na_null"))
    for t in (MASTER,) + STRICT + (HEATING,):
        room = ("mistnost" if t == HEATING else "místnost",)
        execute(cur,"CREATE TRIGGER prazdne_umisteni_na_null BEFORE INSERT OR UPDATE OF budova,{} ON {} FOR EACH ROW EXECUTE FUNCTION {}()",
                room,(schema,t),(schema,"trg_prazdne_umisteni_na_null"))
    for t in PAIRED:
        execute(cur,"""UPDATE {} z SET mistnost_id=m.mistnost_id FROM {} m
                       WHERE (z.budova,z."místnost")=(m.budova,m."místnost")
                       AND z.mistnost_id IS DISTINCT FROM m.mistnost_id""",(schema,t),master)
        execute(cur,"""ALTER TABLE {} ADD CONSTRAINT umisteni_mistnosti_fk
                       FOREIGN KEY (budova,"místnost",mistnost_id) REFERENCES {}
                       (budova,"místnost",mistnost_id) ON UPDATE CASCADE""",(schema,t),master)
    for t in STRICT + (HEATING,):
        room = ("mistnost" if t == HEATING else "místnost",)
        execute(cur,'ALTER TABLE {} ADD CONSTRAINT fyzicka_mistnost_fk FOREIGN KEY (budova,{}) REFERENCES {} (budova,"místnost") ON UPDATE CASCADE',
                (schema,t),room,master)
    execute(cur,"""UPDATE {} z SET obsluhovana_mistnost_id=m.mistnost_id
                   FROM pg_temp.room_code_served p JOIN {} m ON m.fid=p.room
                   WHERE z.fid=p.device AND z.obsluhovana_mistnost_id IS DISTINCT FROM m.mistnost_id""",
            (schema,SERVED),master)
    execute(cur,"""ALTER TABLE {} ADD CONSTRAINT obsluhovana_mistnost_fk FOREIGN KEY (obsluhovana_mistnost_id)
                   REFERENCES {} (mistnost_id) ON UPDATE CASCADE""",(schema,SERVED),master)
    # A platform may have a free-text outdoor location outside the room catalog.
    execute(cur,"""CREATE FUNCTION {}() RETURNS trigger LANGUAGE plpgsql AS $fn$
                   BEGIN UPDATE {} SET budova=NEW.budova,"místnost"=NEW."místnost"
                     WHERE budova=OLD.budova AND "místnost"=OLD."místnost"; RETURN NULL; END $fn$""",
            (schema,"trg_prejmenuj_mistnost_plosiny"),(schema,LIFTS))
    execute(cur,"""CREATE TRIGGER prejmenuj_mistnost_plosiny AFTER UPDATE OF budova,"místnost" ON {}
                   FOR EACH ROW WHEN ((NEW.budova,NEW."místnost") IS DISTINCT FROM (OLD.budova,OLD."místnost"))
                   EXECUTE FUNCTION {}()""",master,(schema,"trg_prejmenuj_mistnost_plosiny"))
    verify(cur,schema)
    after = snapshot(cur,schema)
    for name,rows in before.items():
        if rows != after[name]:
            raise ValueError("device_data_or_room_identity_changed:" + name)
    return "converted"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",nargs="?",choices=("audit","rehearse","apply","verify"),default="audit")
    args = parser.parse_args()
    env = RepositoryEnv(str(Path(__file__).resolve().parents[2]/".env"))
    with psycopg2.connect(host=env["HOST"],port=env["PGPORT"],dbname=env["PGDATABASE"],
                          user=env["USER"],password=env["PASSWORD"],connect_timeout=5) as conn, conn.cursor() as cur:
        if args.action in ("audit","verify"):
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            if args.action=="verify":
                verify(cur,"evidence")
            print("Generated room code columns:",len(generated_tables(cur,"evidence")))
        else:
            result = migrate(cur)
            if args.action=="rehearse":
                conn.rollback()
    if args.action in ("apply", "rehearse"):
        print(args.action, result)


if __name__ == "__main__":
    try:
        main()
    except psycopg2.Error as error:
        raise SystemExit(f"PostgreSQL error {error.pgcode or type(error).__name__}") from None
