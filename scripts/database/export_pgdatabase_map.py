"""Export a read-only, metadata-only map of the configured PostgreSQL database.

No application modules, data rows, credentials, server options, function bodies,
view SQL, trigger SQL, or default expressions are written to the inventory.
SQL definitions are represented by SHA-256 fingerprints where useful.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "agents/inventories/database.md"
USER_SCHEMA = "n.nspname <> 'information_schema' AND n.nspname !~ '^pg_'"


def fetch(conn, query: str) -> list[dict]:
    return [dict(row) for row in conn.exec_driver_sql(query).mappings()]


def digest(value: str | None) -> str:
    return hashlib.sha256((value or "").encode("utf-8")).hexdigest()[:16]


def code(value: object) -> str:
    return "`" + str(value).replace("`", "'").replace("|", "\\|").replace("\n", " ") + "`"


def cell(value: object) -> str:
    if value is None or value == "":
        return "—"
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(lines: list[str], headers: tuple[str, ...], rows: list[tuple[object, ...]]) -> None:
    lines.extend(("| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"))
    lines.extend("| " + " | ".join(cell(item) for item in row) + " |" for row in rows)
    if not rows:
        lines.append("| " + " | ".join("—" for _ in headers) + " |")
    lines.append("")


def qualified(schema: str, name: str) -> str:
    return f"{schema}.{name}"


def safe_index_key(value: str) -> str:
    # Index expressions can contain operational literals; keep structure only.
    return re.sub(r"'(?:''|[^'])*'", "'<literal>'", value)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace", action="store_true", help="refresh the PostgreSQL section of the inventory")
    args = parser.parse_args()
    if OUTPUT.exists() and not args.replace:
        raise FileExistsError(f"inventory already exists: {OUTPUT.relative_to(ROOT)}; use --replace")
    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create(
            "postgresql+psycopg2",
            username=env["USER"],
            password=env["PASSWORD"],
            host=env["HOST"],
            port=int(env["PGPORT"]),
            database=env["PGDATABASE"],
        ),
        connect_args={"connect_timeout": 5, "options": "-c default_transaction_read_only=on"},
        hide_parameters=True,
    )
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        conn.exec_driver_sql("SET LOCAL statement_timeout = '30s'")
        conn.exec_driver_sql("SET LOCAL lock_timeout = '5s'")
        conn.exec_driver_sql("SET LOCAL search_path = pg_catalog")
        identity = conn.exec_driver_sql(
            "SELECT current_database(), current_setting('server_version'), "
            "transaction_timestamp(), current_user"
        ).one()
        if identity[0] != env["PGDATABASE"]:
            raise RuntimeError("wrong_database")
        schemas = fetch(conn, f"""
            SELECT n.oid, n.nspname AS schema, pg_get_userbyid(n.nspowner) AS owner
            FROM pg_namespace n WHERE {USER_SCHEMA} ORDER BY n.nspname
        """)
        extensions = fetch(conn, """
            SELECT e.extname AS name, e.extversion AS version, n.nspname AS schema
            FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace
            ORDER BY e.extname
        """)
        relations = fetch(conn, f"""
            SELECT c.oid, n.nspname AS schema, c.relname AS name, c.relkind AS kind,
                   c.relpersistence AS persistence, c.relrowsecurity AS rls,
                   c.relforcerowsecurity AS force_rls,
                   pg_get_userbyid(c.relowner) AS owner,
                   c.relispartition AS is_partition,
                   CASE WHEN c.relispartition THEN pg_get_expr(c.relpartbound,c.oid) END AS partition_bound,
                   pn.nspname AS parent_schema, pc.relname AS parent_name,
                   fs.srvname AS foreign_server
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
            LEFT JOIN pg_inherits inh ON inh.inhrelid=c.oid
            LEFT JOIN pg_class pc ON pc.oid=inh.inhparent
            LEFT JOIN pg_namespace pn ON pn.oid=pc.relnamespace
            LEFT JOIN pg_foreign_table ft ON ft.ftrelid=c.oid
            LEFT JOIN pg_foreign_server fs ON fs.oid=ft.ftserver
            WHERE {USER_SCHEMA} AND c.relkind IN ('r','p','f','v','m','S')
            ORDER BY n.nspname,c.relkind,c.relname
        """)
        extension_relations = fetch(conn, """
            SELECT d.objid AS oid,e.extname AS extension FROM pg_depend d
            JOIN pg_extension e ON e.oid=d.refobjid
            WHERE d.classid='pg_class'::regclass AND d.deptype='e'
        """)
        columns = fetch(conn, f"""
            SELECT a.attrelid AS relation_oid, a.attnum, a.attname AS name,
                   format_type(a.atttypid,a.atttypmod) AS data_type,
                   a.attnotnull AS not_null, a.attidentity AS identity,
                   a.attgenerated AS generated,
                   pg_get_expr(ad.adbin,ad.adrelid) AS default_expression
            FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            LEFT JOIN pg_attrdef ad ON ad.adrelid=a.attrelid AND ad.adnum=a.attnum
            WHERE {USER_SCHEMA} AND c.relkind IN ('r','p','f','v','m')
              AND a.attnum>0 AND NOT a.attisdropped
            ORDER BY n.nspname,c.relname,a.attnum
        """)
        constraints = fetch(conn, f"""
            SELECT co.oid, co.conrelid AS relation_oid, co.confrelid AS target_oid,
                   co.conname AS name, co.contype AS kind, co.conkey AS source_nums,
                   co.confkey AS target_nums, co.convalidated AS validated,
                   co.condeferrable AS deferrable, co.condeferred AS initially_deferred,
                   co.confdeltype AS on_delete, co.confupdtype AS on_update,
                   pg_get_constraintdef(co.oid,true) AS definition
            FROM pg_constraint co JOIN pg_class c ON c.oid=co.conrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE {USER_SCHEMA} AND c.relkind IN ('r','p','f','m')
            ORDER BY n.nspname,c.relname,co.conname
        """)
        indexes = fetch(conn, f"""
            SELECT i.indrelid AS relation_oid, ic.relname AS name,
                   am.amname AS method, i.indisunique AS is_unique,
                   i.indisprimary AS is_primary, i.indisvalid AS is_valid,
                   ARRAY(SELECT pg_get_indexdef(i.indexrelid,k,true)
                         FROM generate_series(1,i.indnkeyatts) k ORDER BY k) AS keys,
                   pg_get_expr(i.indpred,i.indrelid) AS predicate,
                   pg_get_indexdef(i.indexrelid) AS definition
            FROM pg_index i JOIN pg_class ic ON ic.oid=i.indexrelid
            JOIN pg_class c ON c.oid=i.indrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            JOIN pg_am am ON am.oid=ic.relam
            WHERE {USER_SCHEMA}
            ORDER BY n.nspname,c.relname,ic.relname
        """)
        triggers = fetch(conn, f"""
            SELECT t.tgrelid AS relation_oid, t.tgname AS name,
                   t.tgisinternal AS internal, t.tgenabled AS enabled,
                   t.tgtype AS type_bits, pn.nspname AS function_schema,
                   p.proname AS function_name,
                   pg_get_function_identity_arguments(p.oid) AS function_arguments,
                   pg_get_triggerdef(t.oid,true) AS definition
            FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            JOIN pg_proc p ON p.oid=t.tgfoid
            JOIN pg_namespace pn ON pn.oid=p.pronamespace
            WHERE {USER_SCHEMA}
            ORDER BY n.nspname,c.relname,t.tgname
        """)
        sequences = fetch(conn, f"""
            SELECT c.oid, format_type(s.seqtypid,NULL) AS data_type,
                   s.seqstart AS start_value, s.seqincrement AS increment,
                   s.seqmin AS minimum, s.seqmax AS maximum,
                   s.seqcache AS cache_size, s.seqcycle AS cycle,
                   rn.nspname AS owned_schema, rc.relname AS owned_table,
                   a.attname AS owned_column
            FROM pg_sequence s JOIN pg_class c ON c.oid=s.seqrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            LEFT JOIN pg_depend d ON d.classid='pg_class'::regclass
              AND d.objid=c.oid AND d.deptype IN ('a','i')
              AND d.refclassid='pg_class'::regclass
            LEFT JOIN pg_class rc ON rc.oid=d.refobjid
            LEFT JOIN pg_namespace rn ON rn.oid=rc.relnamespace
            LEFT JOIN pg_attribute a ON a.attrelid=rc.oid AND a.attnum=d.refobjsubid
            WHERE {USER_SCHEMA} AND c.relkind='S'
            ORDER BY n.nspname,c.relname
        """)
        views = fetch(conn, f"""
            SELECT c.oid, pg_get_viewdef(c.oid,true) AS definition,
                   c.relispopulated AS populated
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE {USER_SCHEMA} AND c.relkind IN ('v','m')
        """)
        view_dependencies = fetch(conn, f"""
            SELECT DISTINCT rw.ev_class AS view_oid, d.refobjid AS target_oid
            FROM pg_rewrite rw JOIN pg_class c ON c.oid=rw.ev_class
            JOIN pg_namespace n ON n.oid=c.relnamespace
            JOIN pg_depend d ON d.classid='pg_rewrite'::regclass AND d.objid=rw.oid
            WHERE {USER_SCHEMA} AND c.relkind IN ('v','m')
              AND d.refclassid='pg_class'::regclass AND d.refobjid<>rw.ev_class
        """)
        functions = fetch(conn, f"""
            SELECT p.oid, n.nspname AS schema, p.proname AS name,
                   pg_get_function_identity_arguments(p.oid) AS arguments,
                   pg_get_function_result(p.oid) AS returns,
                   p.prokind AS kind, l.lanname AS language,
                   p.provolatile AS volatility, p.prosecdef AS security_definer,
                   p.proisstrict AS strict, p.proparallel AS parallel,
                   pg_get_userbyid(p.proowner) AS owner,
                   p.prosrc AS source, p.probin AS binary,
                   e.extname AS extension
            FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
            JOIN pg_language l ON l.oid=p.prolang
            LEFT JOIN pg_depend d ON d.classid='pg_proc'::regclass
              AND d.objid=p.oid AND d.deptype='e'
            LEFT JOIN pg_extension e ON e.oid=d.refobjid
            WHERE {USER_SCHEMA}
            ORDER BY n.nspname,p.proname,pg_get_function_identity_arguments(p.oid)
        """)
        types = fetch(conn, f"""
            SELECT t.oid, n.nspname AS schema, t.typname AS name,
                   t.typtype AS kind, format_type(t.typbasetype,t.typtypmod) AS base_type,
                   ARRAY(SELECT e.enumlabel FROM pg_enum e WHERE e.enumtypid=t.oid
                         ORDER BY e.enumsortorder) AS enum_labels,
                   e.extname AS extension
            FROM pg_type t JOIN pg_namespace n ON n.oid=t.typnamespace
            LEFT JOIN pg_depend d ON d.classid='pg_type'::regclass
              AND d.objid=t.oid AND d.deptype='e'
            LEFT JOIN pg_extension e ON e.oid=d.refobjid
            WHERE {USER_SCHEMA} AND t.typcategory<>'A'
              AND (t.typtype IN ('e','d','r','m')
                   OR (t.typtype='b' AND e.oid IS NOT NULL))
            ORDER BY n.nspname,t.typname
        """)
        policies = fetch(conn, f"""
            SELECT pol.polrelid AS relation_oid, pol.polname AS name,
                   pol.polcmd AS command, pol.polpermissive AS permissive,
                   pg_get_expr(pol.polqual,pol.polrelid) AS using_expr,
                   pg_get_expr(pol.polwithcheck,pol.polrelid) AS check_expr
            FROM pg_policy pol JOIN pg_class c ON c.oid=pol.polrelid
            JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE {USER_SCHEMA} ORDER BY n.nspname,c.relname,pol.polname
        """)
        rules = fetch(conn, f"""
            SELECT rw.ev_class AS relation_oid,rw.rulename AS name,
                   pg_get_ruledef(rw.oid,true) AS definition
            FROM pg_rewrite rw JOIN pg_class c ON c.oid=rw.ev_class
            JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE {USER_SCHEMA} AND rw.rulename<>'_RETURN'
            ORDER BY n.nspname,c.relname,rw.rulename
        """)
        event_triggers = fetch(conn, """
            SELECT et.evtname AS name, et.evtevent AS event, et.evtenabled AS enabled,
                   n.nspname AS function_schema, p.proname AS function_name
            FROM pg_event_trigger et JOIN pg_proc p ON p.oid=et.evtfoid
            JOIN pg_namespace n ON n.oid=p.pronamespace ORDER BY et.evtname
        """)
        foreign_servers = fetch(conn, """
            SELECT s.srvname AS name, f.fdwname AS wrapper,
                   pg_get_userbyid(s.srvowner) AS owner
            FROM pg_foreign_server s JOIN pg_foreign_data_wrapper f ON f.oid=s.srvfdw
            ORDER BY s.srvname
        """)
        publications = fetch(conn, """
            SELECT pubname AS name, puballtables AS all_tables,
                   pubinsert AS publish_insert, pubupdate AS publish_update,
                   pubdelete AS publish_delete, pubtruncate AS publish_truncate
            FROM pg_publication ORDER BY pubname
        """)
        conn.rollback()
    engine.dispose()

    schema_names = {row["schema"] for row in schemas}
    relation_by_oid = {row["oid"]: row for row in relations}
    column_by_number = {(row["relation_oid"], row["attnum"]): row["name"] for row in columns}
    columns_by_relation = defaultdict(list)
    constraints_by_relation = defaultdict(list)
    indexes_by_relation = defaultdict(list)
    triggers_by_relation = defaultdict(list)
    policies_by_relation = defaultdict(list)
    rules_by_relation = defaultdict(list)
    dependencies_by_view = defaultdict(set)
    extension_by_relation = {row["oid"]: row["extension"] for row in extension_relations}
    sequence_by_oid = {row["oid"]: row for row in sequences}
    view_by_oid = {row["oid"]: row for row in views}
    for row in columns:
        columns_by_relation[row["relation_oid"]].append(row)
    for row in constraints:
        constraints_by_relation[row["relation_oid"]].append(row)
    for row in indexes:
        indexes_by_relation[row["relation_oid"]].append(row)
    for row in triggers:
        triggers_by_relation[row["relation_oid"]].append(row)
    for row in policies:
        policies_by_relation[row["relation_oid"]].append(row)
    for row in rules:
        rules_by_relation[row["relation_oid"]].append(row)
    for row in view_dependencies:
        target = relation_by_oid.get(row["target_oid"])
        if target:
            dependencies_by_view[row["view_oid"]].add(qualified(target["schema"], target["name"]))

    kind_names = {"r": "table", "p": "partitioned table", "f": "foreign table",
                  "v": "view", "m": "materialized view", "S": "sequence"}
    constraint_names = {"p": "PK", "f": "FK", "u": "UNIQUE", "c": "CHECK",
                        "x": "EXCLUDE", "n": "NOT NULL"}
    action_names = {"a": "NO ACTION", "r": "RESTRICT", "c": "CASCADE",
                    "n": "SET NULL", "d": "SET DEFAULT"}
    function_kinds = {"f": "function", "p": "procedure", "a": "aggregate", "w": "window"}
    volatility = {"i": "immutable", "s": "stable", "v": "volatile"}
    captured = identity[2].astimezone(timezone.utc).isoformat()
    lines: list[str] = [
        "# Mapa databáze PostgreSQL",
        "",
        f"Databáze: {code(identity[0])}. Stav katalogu: {code(captured)} (UTC). "
        f"PostgreSQL: {code(identity[1])}.",
        "",
        "Tento dokument je čtecí inventář databázových objektů v jednom konzistentním "
        "snímku (`REPEATABLE READ`, `READ ONLY`). Zahrnuje aplikační schémata i "
        "objekty instalovaných rozšíření; systémové katalogy `pg_catalog`, "
        "`information_schema`, dočasná a TOAST schémata jsou mimo rozsah. "
        "Není to záloha ani důkaz obsahu dat či úplnosti práv.",
        "",
        "Pro ochranu provozních údajů nejsou uvedena těla funkcí, SQL pohledů, "
        "výrazy výchozích hodnot, podmínky CHECK/policy/indexů, možnosti "
        "zahraničních serverů ani hodnoty z `.env`. SQL definice mají "
        "zkrácený SHA-256 otisk; u funkcí jde o otisk katalogových polí "
        "zdroje/entrypointu, nikoli celé DDL. Úplné DDL a data "
        "patří do ověřované zálohy PGDATABASE.",
        "",
        "Zdroj: přímý PostgreSQL katalog přes "
        "`scripts/database/export_pgdatabase_map.py`; žádné aplikací vytvářené "
        "objekty, migrace ani zápisy do databáze se nespouštěly.",
        "Část PostgreSQL obnoví `python scripts/database/export_pgdatabase_map.py --replace`. "
        "Část MSSQL obnoví `python scripts/database/export_mssqldatabase_map.py --replace-section`.",
        "",
        "## Souhrn",
        "",
    ]
    counts = Counter(row["kind"] for row in relations)
    table(lines, ("Objekt", "Počet"), [
        ("schémata", len(schemas)), ("běžné tabulky", counts["r"]),
        ("partitioned tabulky", counts["p"]), ("foreign tables", counts["f"]),
        ("views", counts["v"]), ("materialized views", counts["m"]),
        ("sekvence", counts["S"]), ("sloupce", len(columns)),
        ("constraints", len(constraints)), ("indexy", len(indexes)),
        ("triggery (uživatelské / interní)",
         f"{sum(not x['internal'] for x in triggers)} / {sum(x['internal'] for x in triggers)}"),
        ("funkce/procedury/agregáty", len(functions)), ("typy/enum/domény", len(types)),
        ("RLS policies", len(policies)), ("custom rules", len(rules)),
        ("event triggers", len(event_triggers)),
        ("rozšíření", len(extensions)), ("foreign servers", len(foreign_servers)),
        ("publikace", len(publications)),
    ])
    lines.extend(("### Schémata", ""))
    table(lines, ("Schéma", "Vlastník", "Tabulky", "Foreign", "Views", "Matviews", "Sekvence", "Funkce"), [
        (code(row["schema"]), code(row["owner"]),
         sum(r["schema"] == row["schema"] and r["kind"] in ("r", "p") for r in relations),
         sum(r["schema"] == row["schema"] and r["kind"] == "f" for r in relations),
         sum(r["schema"] == row["schema"] and r["kind"] == "v" for r in relations),
         sum(r["schema"] == row["schema"] and r["kind"] == "m" for r in relations),
         sum(r["schema"] == row["schema"] and r["kind"] == "S" for r in relations),
         sum(f["schema"] == row["schema"] for f in functions))
        for row in schemas
    ])
    cross_schema = Counter()
    for c in constraints:
        source = relation_by_oid.get(c["relation_oid"])
        target = relation_by_oid.get(c["target_oid"])
        if c["kind"] == "f" and source and target and source["schema"] != target["schema"]:
            cross_schema[("FK", source["schema"], target["schema"])] += 1
    for dependency in view_dependencies:
        source = relation_by_oid.get(dependency["view_oid"])
        target = relation_by_oid.get(dependency["target_oid"])
        if source and target and source["schema"] != target["schema"]:
            cross_schema[("view", source["schema"], target["schema"])] += 1
    for trigger in triggers:
        source = relation_by_oid.get(trigger["relation_oid"])
        if (source and not trigger["internal"] and trigger["function_schema"] in schema_names
                and source["schema"] != trigger["function_schema"]):
            cross_schema[("trigger", source["schema"], trigger["function_schema"])] += 1
    lines.extend(("### Vazby mezi schématy", ""))
    table(lines, ("Druh", "Ze schématu", "Do schématu", "Počet"), [
        (code(kind), code(source), code(target), count)
        for (kind, source, target), count in sorted(cross_schema.items())
    ])
    lines.extend(("### Rozšíření", ""))
    table(lines, ("Rozšíření", "Verze", "Schéma"), [
        (code(e["name"]), code(e["version"]), code(e["schema"])) for e in extensions
    ])
    lines.extend(("### Foreign servers", ""))
    table(lines, ("Server", "FDW", "Vlastník"), [
        (code(s["name"]), code(s["wrapper"]), code(s["owner"])) for s in foreign_servers
    ])
    lines.extend(("### Přehled pohledů", ""))
    table(lines, ("Pohled", "Závislé relace", "SQL SHA-256"), [
        (code(qualified(r["schema"],r["name"])),
         ", ".join(code(x) for x in sorted(dependencies_by_view[r["oid"]])) or "—",
         code(digest(view_by_oid[r["oid"]]["definition"])))
        for r in relations if r["kind"] in ("v", "m")
    ])
    lines.extend(("### Aplikační funkce bez správy rozšíření", ""))
    table(lines, ("Signatura", "Druh", "Jazyk", "SECURITY DEFINER"), [
        (code(qualified(f["schema"],f["name"]) + "(" + f["arguments"] + ")"),
         function_kinds.get(f["kind"],f["kind"]), code(f["language"]), f["security_definer"])
        for f in functions if not f["extension"]
    ])
    lines.extend(("### Uživatelské triggery", ""))
    table(lines, ("Relace", "Trigger", "Funkce", "Režim"), [
        (code(qualified(relation_by_oid[t["relation_oid"]]["schema"],
                        relation_by_oid[t["relation_oid"]]["name"])),
         code(t["name"]), code(qualified(t["function_schema"],t["function_name"])),
         code(t["enabled"]))
        for t in triggers if not t["internal"]
    ])
    lines.extend(("### Publikace a event triggery", ""))
    table(lines, ("Publikace", "Všechny tabulky", "INSERT", "UPDATE", "DELETE", "TRUNCATE"), [
        (code(p["name"]), p["all_tables"], p["publish_insert"], p["publish_update"],
         p["publish_delete"], p["publish_truncate"]) for p in publications
    ])
    table(lines, ("Event trigger", "Událost", "Režim", "Funkce"), [
        (code(t["name"]), code(t["event"]), code(t["enabled"]),
         code(qualified(t["function_schema"], t["function_name"]))) for t in event_triggers
    ])

    for schema in sorted(schema_names):
        lines.extend((f"## Schéma {code(schema)}", ""))
        relation_order = {"r": 0, "p": 1, "f": 2, "v": 3, "m": 4, "S": 5}
        for rel in sorted((r for r in relations if r["schema"] == schema),
                          key=lambda r: (relation_order[r["kind"]], r["name"])):
            oid = rel["oid"]
            lines.extend((f"### {code(qualified(schema, rel['name']))}", ""))
            info = [f"Typ: **{kind_names[rel['kind']]}**", f"vlastník: {code(rel['owner'])}"]
            if rel["persistence"] != "p":
                info.append(f"persistence: {code(rel['persistence'])}")
            if rel["rls"]:
                info.append("RLS: zapnuto" + (" a vynuceno" if rel["force_rls"] else ""))
            if rel["parent_schema"]:
                info.append(f"rodič: {code(qualified(rel['parent_schema'],rel['parent_name']))}")
            if rel["partition_bound"]:
                info.append(f"hranice partition: SHA-256 {code(digest(rel['partition_bound']))}")
            if rel["foreign_server"]:
                info.append(f"foreign server: {code(rel['foreign_server'])}")
            if oid in extension_by_relation:
                info.append(f"rozšíření: {code(extension_by_relation[oid])}")
            if rel["kind"] in ("v", "m"):
                info.append(f"definice SQL: SHA-256 {code(digest(view_by_oid[oid]['definition']))}")
                if rel["kind"] == "m":
                    info.append(f"naplněný: {view_by_oid[oid]['populated']}")
                if dependencies_by_view[oid]:
                    info.append("zdrojové relace: " + ", ".join(code(x) for x in sorted(dependencies_by_view[oid])))
            lines.extend(("; ".join(info) + ".", ""))
            if rel["kind"] == "S":
                s = sequence_by_oid.get(oid)
                if s:
                    owned = (qualified(s["owned_schema"],s["owned_table"]) + "." + s["owned_column"]
                             if s["owned_schema"] else "—")
                    table(lines, ("Datový typ", "Start", "Krok", "Min", "Max", "Cache", "Cyklus", "Vlastněný sloupec"), [
                        (code(s["data_type"]), s["start_value"], s["increment"], s["minimum"],
                         s["maximum"], s["cache_size"], s["cycle"], code(owned) if owned != "—" else "—")
                    ])
                continue
            table(lines, ("Sloupec", "Typ", "NOT NULL", "Identita", "Generovaný", "Default SHA-256"), [
                (code(c["name"]), code(c["data_type"]), c["not_null"],
                 code(c["identity"]) if c["identity"] else "—",
                 code(c["generated"]) if c["generated"] else "—",
                 code(digest(c["default_expression"])) if c["default_expression"] is not None else "—")
                for c in columns_by_relation[oid]
            ])
            if constraints_by_relation[oid]:
                lines.extend(("Omezení:", ""))
                constraint_rows = []
                for c in constraints_by_relation[oid]:
                    source = ", ".join(column_by_number.get((oid, num), f"#{num}") for num in (c["source_nums"] or []))
                    target = relation_by_oid.get(c["target_oid"])
                    target_text = "—"
                    if target:
                        target_columns = ", ".join(column_by_number.get((c["target_oid"],num), f"#{num}")
                                                   for num in (c["target_nums"] or []))
                        target_text = code(qualified(target["schema"],target["name"]) + "(" + target_columns + ")")
                    actions = (f"DELETE {action_names.get(c['on_delete'],c['on_delete'])}; "
                               f"UPDATE {action_names.get(c['on_update'],c['on_update'])}"
                               if c["kind"] == "f" else "—")
                    constraint_rows.append((code(c["name"]), constraint_names.get(c["kind"],c["kind"]),
                                            code(source) if source else "—", target_text, c["validated"],
                                            actions, code(digest(c["definition"]))))
                table(lines, ("Název", "Typ", "Sloupce", "Odkazuje na", "Validováno", "Akce FK", "DDL SHA-256"), constraint_rows)
                deferred = [c for c in constraints_by_relation[oid] if c["deferrable"]]
                if deferred:
                    lines.extend(("Odložitelná omezení:", ""))
                    table(lines, ("Omezení", "Výchozí okamžik kontroly"), [
                        (code(c["name"]), "konec transakce" if c["initially_deferred"] else "konec příkazu")
                        for c in deferred
                    ])
            if indexes_by_relation[oid]:
                lines.extend(("Indexy:", ""))
                table(lines, ("Název", "Metoda", "Klíče/výrazy", "UNIQUE", "PK", "Platný", "Predikát SHA-256"), [
                    (code(i["name"]), code(i["method"]),
                     code(", ".join(safe_index_key(k) for k in i["keys"])),
                     i["is_unique"], i["is_primary"], i["is_valid"],
                     code(digest(i["predicate"])) if i["predicate"] else "—")
                    for i in indexes_by_relation[oid]
                ])
            if triggers_by_relation[oid]:
                lines.extend(("Triggery včetně interních FK triggerů:", ""))
                trigger_rows = []
                for t in triggers_by_relation[oid]:
                    bits = t["type_bits"]
                    timing = "INSTEAD OF" if bits & 64 else "BEFORE" if bits & 2 else "AFTER"
                    events = ", ".join(name for bit, name in ((4,"INSERT"),(8,"DELETE"),(16,"UPDATE"),(32,"TRUNCATE")) if bits & bit)
                    granularity = "ROW" if bits & 1 else "STATEMENT"
                    trigger_rows.append((code(t["name"]), timing, events, granularity,
                                         code(t["enabled"]), t["internal"],
                                         code(qualified(t["function_schema"],t["function_name"]) +
                                              "(" + t["function_arguments"] + ")"),
                                         code(digest(t["definition"]))))
                table(lines, ("Název", "Čas", "Událost", "Úroveň", "Režim", "Interní", "Funkce", "DDL SHA-256"), trigger_rows)
            if policies_by_relation[oid]:
                lines.extend(("RLS policies:", ""))
                table(lines, ("Název", "Operace", "Permisivní", "USING SHA-256", "CHECK SHA-256"), [
                    (code(p["name"]), code(p["command"]), p["permissive"],
                     code(digest(p["using_expr"])) if p["using_expr"] else "—",
                     code(digest(p["check_expr"])) if p["check_expr"] else "—")
                    for p in policies_by_relation[oid]
                ])
            if rules_by_relation[oid]:
                lines.extend(("Custom rules:", ""))
                table(lines, ("Název", "DDL SHA-256"), [
                    (code(r["name"]), code(digest(r["definition"]))) for r in rules_by_relation[oid]
                ])

        schema_types = [t for t in types if t["schema"] == schema]
        lines.extend(("### Typy, enumy a domény", ""))
        table(lines, ("Název", "Druh", "Základní typ", "Enum hodnoty", "Rozšíření"), [
            (code(t["name"]), code(t["kind"]),
             code(t["base_type"]) if t["kind"] == "d" else "—",
             ", ".join(code(x) for x in t["enum_labels"]) if t["kind"] == "e" else "—",
             code(t["extension"]) if t["extension"] else "—") for t in schema_types
        ])
        schema_functions = [f for f in functions if f["schema"] == schema]
        lines.extend(("### Funkce, procedury a agregáty", ""))
        table(lines, ("Signatura", "Druh", "Vrací", "Jazyk", "Volatilita", "SECURITY DEFINER", "Vlastník", "Rozšíření", "Zdroj SHA-256"), [
            (code(f["name"] + "(" + f["arguments"] + ")"),
             function_kinds.get(f["kind"],f["kind"]),
             code(f["returns"]) if f["returns"] else "—", code(f["language"]),
             volatility.get(f["volatility"],f["volatility"]),
             f["security_definer"], code(f["owner"]),
             code(f["extension"]) if f["extension"] else "—",
             code(digest((f["source"] or "") + "\n" + (f["binary"] or ""))))
            for f in schema_functions
        ])

    metadata = {
        "schemas": len(schemas), "relations": len(relations), "columns": len(columns),
        "constraints": len(constraints), "indexes": len(indexes), "triggers": len(triggers),
        "functions": len(functions), "types": len(types), "policies": len(policies),
        "rules": len(rules), "extensions": len(extensions),
    }
    lines.extend(("## Ověření inventáře", "",
                  "Počty vycházejí z jednoho katalogového snímku. Otisk souhrnných "
                  "počtů: " + code(digest(json.dumps(metadata,sort_keys=True))) + ".",
                  "",
                  "Zkratky režimu triggerů: `O` běžně aktivní, `D` vypnutý, "
                  "`R` jen replica, `A` vždy. Poznámka: zápis `NOT NULL` a "
                  "defaultu u view odráží katalog pohledu, nikoli přímo zdrojovou tabulku.",
                  "",
                  "Zápis `—` u závislostí pohledu znamená žádnou vazbu na "
                  "inventorované nesystémové relace; závislosti na `pg_catalog` "
                  "se zde neuvádějí. Katalog neprokazuje, že dynamické SQL ve funkcích používá "
                  "jen uvedené objekty. Autorizace, role, granty, aktuální "
                  "sekvenční hodnoty, obsah tabulek, externí MSSQL a samotné "
                  "soubory serveru nejsou součástí této mapy.", ""))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document = "\n".join(lines)
    if args.replace and OUTPUT.is_file():
        existing = OUTPUT.read_text(encoding="utf-8")
        _, marker, mssql_section = existing.partition("\n---\n\n# MSSQL: katalogový snímek")
        if marker:
            document = document.rstrip() + "\n" + marker + mssql_section
    OUTPUT.write_text(document, encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT.relative_to(ROOT)), "captured_at_utc": captured,
                      "counts": metadata, "markdown_lines": len(lines)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
