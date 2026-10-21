"""Append a metadata-only map of the configured MSSQL database to database.md.

Reads SQL Server catalogs only. Never exports row data, SQL bodies, defaults,
computed expressions, credentials, connection details, or permissions.
"""

from __future__ import annotations

import argparse
import hashlib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "agents/inventories/database.md"
MARKER = "# MSSQL: katalogový snímek"


def fetch(conn, sql: str) -> list[dict]:
    return [dict(row) for row in conn.exec_driver_sql(sql).mappings()]


def digest(value: object) -> str:
    return hashlib.sha256(str(value or "").encode("utf-8")).hexdigest()[:16]


def cell(value: object) -> str:
    if value is None or value == "":
        return "—"
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ").replace("`", "'")


def grid(lines: list[str], headers: tuple[str, ...], rows: list[tuple]) -> None:
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        lines.append("| " + " | ".join(cell(value) for value in row) + " |")
    if not rows:
        lines.append("| " + " | ".join("—" for _ in headers) + " |")
    lines.append("")


def qualified(row: dict) -> str:
    return f"{row['schema_name']}.{row['object_name']}"


def dependency_rows(items: list[dict]) -> list[tuple[str, str]]:
    result = []
    for dep in items:
        if dep["referenced_database_name"] or dep["referenced_server_name"]:
            target = ".".join(str(dep[key] or "") for key in (
                "referenced_server_name", "referenced_database_name",
                "referenced_schema_name", "referenced_entity_name"))
            result.append(("externí cíl SHA-256: " + digest(target), "externí"))
        else:
            result.append((f"{dep['referenced_schema_name'] or '?'}.{dep['referenced_entity_name']}",
                           "místní" if dep["referenced_id"] else "nerozlišená"))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace-section", action="store_true")
    args = parser.parse_args()
    if not OUTPUT.is_file():
        raise FileNotFoundError("PostgreSQL inventory must exist before MSSQL append")
    previous = OUTPUT.read_text(encoding="utf-8")
    if MARKER in previous:
        if not args.replace_section:
            raise FileExistsError("MSSQL section already exists; use --replace-section")
        previous = previous.split("\n---\n\n" + MARKER, 1)[0].rstrip() + "\n"

    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create(
            "mssql+pyodbc", username=env["USER"], password=env["PASSWORD"],
            host=env["HOST"], port=int(env["MSPORT"]), database=env["MSDATABASE"],
            query={"driver": "ODBC Driver 18 for SQL Server", "Encrypt": "no", "ApplicationIntent": "ReadOnly"},
        ), connect_args={"timeout": 5}, hide_parameters=True,
    )
    try:
        with engine.connect() as conn:
            conn.connection.driver_connection.timeout = 30
            conn.exec_driver_sql("SET LOCK_TIMEOUT 5000")
            conn.exec_driver_sql("SET DEADLOCK_PRIORITY LOW")
            identity = conn.exec_driver_sql(
                "SELECT DB_NAME(), CONVERT(varchar(60),SERVERPROPERTY('ProductVersion')), "
                "CONVERT(varchar(128),SERVERPROPERTY('Edition'))"
            ).one()
            if identity[0] != env["MSDATABASE"]:
                raise RuntimeError("wrong_database")

            schemas = fetch(conn, """
                SELECT DISTINCT s.name AS schema_name
                FROM sys.objects o JOIN sys.schemas s ON s.schema_id=o.schema_id
                WHERE o.is_ms_shipped=0 ORDER BY s.name
            """)
            objects = fetch(conn, """
                SELECT o.object_id, s.name AS schema_name, o.name AS object_name,
                       o.type, o.type_desc, o.create_date, o.modify_date
                FROM sys.objects o JOIN sys.schemas s ON s.schema_id=o.schema_id
                WHERE o.is_ms_shipped=0
                ORDER BY s.name,o.name,o.type
            """)
            columns = fetch(conn, """
                SELECT c.object_id,c.column_id,c.name AS column_name,
                       ty.name AS type_name, SCHEMA_NAME(ty.schema_id) AS type_schema,
                       c.max_length,c.precision,c.scale,c.is_nullable,c.is_computed,
                       c.is_identity,CONVERT(varchar(40),ic.seed_value) AS seed_value,
                       CONVERT(varchar(40),ic.increment_value) AS increment_value,
                       dc.name AS default_name,dc.definition AS default_definition,
                       cc.definition AS computed_definition
                FROM sys.columns c JOIN sys.types ty ON ty.user_type_id=c.user_type_id
                JOIN sys.objects o ON o.object_id=c.object_id AND o.is_ms_shipped=0
                LEFT JOIN sys.identity_columns ic ON ic.object_id=c.object_id AND ic.column_id=c.column_id
                LEFT JOIN sys.default_constraints dc ON dc.object_id=c.default_object_id
                LEFT JOIN sys.computed_columns cc ON cc.object_id=c.object_id AND cc.column_id=c.column_id
                ORDER BY c.object_id,c.column_id
            """)
            indexes = fetch(conn, """
                SELECT i.object_id,i.index_id,i.name AS index_name,i.type_desc,
                       i.is_unique,i.is_primary_key,i.is_unique_constraint,
                       i.has_filter,i.filter_definition,
                       ic.key_ordinal,ic.is_included_column,ic.is_descending_key,
                       c.name AS column_name
                FROM sys.indexes i JOIN sys.tables t ON t.object_id=i.object_id AND t.is_ms_shipped=0
                LEFT JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id
                LEFT JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                WHERE i.is_hypothetical=0
                ORDER BY i.object_id,i.index_id,ic.key_ordinal,ic.index_column_id
            """)
            keys = fetch(conn, """
                SELECT kc.parent_object_id AS object_id,kc.name,kc.type_desc,
                       ic.key_ordinal,c.name AS column_name
                FROM sys.key_constraints kc
                JOIN sys.index_columns ic ON ic.object_id=kc.parent_object_id
                   AND ic.index_id=kc.unique_index_id AND ic.key_ordinal>0
                JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                ORDER BY kc.parent_object_id,kc.name,ic.key_ordinal
            """)
            foreign_keys = fetch(conn, """
                SELECT fk.parent_object_id AS object_id,fk.name,
                       SCHEMA_NAME(rt.schema_id) AS target_schema,rt.name AS target_table,
                       pc.name AS parent_column,rc.name AS target_column,
                       fkc.constraint_column_id,fk.delete_referential_action_desc,
                       fk.update_referential_action_desc,fk.is_disabled,fk.is_not_trusted
                FROM sys.foreign_keys fk JOIN sys.foreign_key_columns fkc ON fkc.constraint_object_id=fk.object_id
                JOIN sys.tables rt ON rt.object_id=fk.referenced_object_id
                JOIN sys.columns pc ON pc.object_id=fkc.parent_object_id AND pc.column_id=fkc.parent_column_id
                JOIN sys.columns rc ON rc.object_id=fkc.referenced_object_id AND rc.column_id=fkc.referenced_column_id
                ORDER BY fk.parent_object_id,fk.name,fkc.constraint_column_id
            """)
            checks = fetch(conn, """
                SELECT parent_object_id AS object_id,name,definition,is_disabled,is_not_trusted
                FROM sys.check_constraints ORDER BY parent_object_id,name
            """)
            deps = fetch(conn, """
                SELECT d.referencing_id AS object_id,d.referenced_schema_name,d.referenced_entity_name,
                       d.referenced_database_name,d.referenced_server_name,
                       d.referenced_id
                FROM sys.sql_expression_dependencies d
                JOIN sys.objects o ON o.object_id=d.referencing_id AND o.is_ms_shipped=0
                WHERE d.referenced_entity_name IS NOT NULL
                ORDER BY d.referencing_id,d.referenced_schema_name,d.referenced_entity_name
            """)
            modules = fetch(conn, """
                SELECT o.object_id,m.definition,m.execute_as_principal_id
                FROM sys.sql_modules m JOIN sys.objects o ON o.object_id=m.object_id
                WHERE o.is_ms_shipped=0
            """)
            params = fetch(conn, """
                SELECT p.object_id,p.parameter_id,p.name AS parameter_name,
                       t.name AS type_name,p.max_length,p.precision,p.scale,p.is_output
                FROM sys.parameters p JOIN sys.objects o ON o.object_id=p.object_id AND o.is_ms_shipped=0
                JOIN sys.types t ON t.user_type_id=p.user_type_id
                ORDER BY p.object_id,p.parameter_id
            """)
            table_meta = fetch(conn, """
                SELECT object_id,temporal_type_desc,is_memory_optimized,
                       is_filetable,lock_escalation_desc
                FROM sys.tables WHERE is_ms_shipped=0
            """)
            conn.rollback()
    finally:
        engine.dispose()

    by_column: dict[int, list[dict]] = defaultdict(list)
    by_index: dict[tuple[int, int], list[dict]] = defaultdict(list)
    by_key: dict[tuple[int, str], list[dict]] = defaultdict(list)
    by_fk: dict[tuple[int, str], list[dict]] = defaultdict(list)
    by_check: dict[int, list[dict]] = defaultdict(list)
    by_dep: dict[int, list[dict]] = defaultdict(list)
    by_param: dict[int, list[dict]] = defaultdict(list)
    for row in columns: by_column[row["object_id"]].append(row)
    for row in indexes: by_index[(row["object_id"], row["index_id"])].append(row)
    for row in keys: by_key[(row["object_id"], row["name"])].append(row)
    for row in foreign_keys: by_fk[(row["object_id"], row["name"])].append(row)
    for row in checks: by_check[row["object_id"]].append(row)
    for row in deps: by_dep[row["object_id"]].append(row)
    for row in params: by_param[row["object_id"]].append(row)
    by_module = {row["object_id"]: row for row in modules}
    by_table_meta = {row["object_id"]: row for row in table_meta}

    lines = [
        "---", "", MARKER, "",
        f"Katalogový snímek: {datetime.now(timezone.utc).isoformat(timespec='seconds')}; "
        f"databáze: `{identity[0]}`; SQL Server `{identity[1]}` ({identity[2]}).",
        "", "Zdroj: systémové katalogy SQL Serveru, jen čtení. Neobsahuje řádky tabulek, "
        "hesla, připojení, texty SQL modulů, výrazy defaultů ani oprávnění. "
        "Otisky SHA-256 slouží k rozpoznání změny definice, ne k její obnově.", "",
        "## Rozsah MSSQL", "",
    ]
    kinds = defaultdict(list)
    for obj in objects:
        obj["type"] = obj["type"].strip()
        kinds[obj["type"]].append(obj)
    grid(lines, ("Schéma",), [(x["schema_name"],) for x in schemas])
    grid(lines, ("Druh", "Počet"), [
        (name, len(kinds[code])) for code, name in
        (("U", "Tabulky"), ("V", "Views"), ("FN", "Skalární funkce"),
         ("IF", "Inline funkce"), ("TF", "Tabulkové funkce"),
         ("P", "Procedury"), ("TR", "Triggery"), ("SO", "Sekvence"),
         ("SN", "Synonyma"), ("PK", "Primární klíče"),
         ("UQ", "Jedinečná omezení"), ("F", "Cizí klíče"),
         ("C", "CHECK omezení"), ("D", "DEFAULT omezení"))
    ])
    other = [o for o in objects if o["type"] not in {"U", "V", "FN", "IF", "TF", "P", "TR", "SO", "SN", "PK", "UQ", "F", "D", "C"}]
    if other:
        grid(lines, ("Další katalogový objekt", "Druh"), [(qualified(o), o["type_desc"]) for o in other])

    for kind, heading in (("U", "Tabulky MSSQL"), ("V", "Views MSSQL")):
        lines.extend((f"## {heading}", ""))
        for obj in kinds[kind]:
            oid = obj["object_id"]
            lines.extend((f"### `{qualified(obj)}`", ""))
            if kind == "U":
                meta = by_table_meta[oid]
                lines.append(f"Temporal: `{meta['temporal_type_desc']}`; memory optimized: "
                             f"`{bool(meta['is_memory_optimized'])}`; FileTable: `{bool(meta['is_filetable'])}`.")
                lines.append("")
            grid(lines, ("Sloupec", "Typ", "NULL", "IDENTITY", "DEFAULT jméno", "Výchozí SHA-256", "Výpočet SHA-256"), [
                (c["column_name"],
                 f"{c['type_schema']}.{c['type_name']}" if c["type_schema"] != "sys" else c["type_name"],
                 "ano" if c["is_nullable"] else "ne",
                 f"({c['seed_value']},{c['increment_value']})" if c["is_identity"] else "—",
                 c["default_name"] or "—",
                 digest(c["default_definition"]) if c["default_definition"] else "—",
                 digest(c["computed_definition"]) if c["computed_definition"] else "—")
                for c in by_column[oid]
            ])
            if kind == "V":
                mod = by_module.get(oid)
                lines.append(f"Definice view SHA-256: `{digest(mod['definition']) if mod else 'nepřístupná'}`.")
                lines.append("")
            else:
                grid(lines, ("Klíč", "Druh", "Sloupce"), [
                    (name, rows[0]["type_desc"], ", ".join(r["column_name"] for r in rows))
                    for (object_id, name), rows in by_key.items() if object_id == oid
                ])
                grid(lines, ("FK", "Sloupce", "Cíl", "ON DELETE", "ON UPDATE", "Disabled", "Untrusted"), [
                    (name, ", ".join(r["parent_column"] for r in rows),
                     f"{rows[0]['target_schema']}.{rows[0]['target_table']}"
                     + "(" + ", ".join(r["target_column"] for r in rows) + ")",
                     rows[0]["delete_referential_action_desc"], rows[0]["update_referential_action_desc"],
                     bool(rows[0]["is_disabled"]), bool(rows[0]["is_not_trusted"]))
                    for (object_id, name), rows in by_fk.items() if object_id == oid
                ])
                grid(lines, ("CHECK", "Definice SHA-256", "Disabled", "Untrusted"), [
                    (r["name"], digest(r["definition"]), bool(r["is_disabled"]), bool(r["is_not_trusted"]))
                    for r in by_check[oid]
                ])
                grid(lines, ("Index", "Druh", "Jedinečný", "PK", "UQ", "Klíčové sloupce", "INCLUDE", "Filtr SHA-256"), [
                    (rows[0]["index_name"] or "[heap]", rows[0]["type_desc"], bool(rows[0]["is_unique"]),
                     bool(rows[0]["is_primary_key"]), bool(rows[0]["is_unique_constraint"]),
                     ", ".join((r["column_name"] or "") + (" DESC" if r["is_descending_key"] else "")
                               for r in rows if r["key_ordinal"]),
                     ", ".join(r["column_name"] or "" for r in rows if r["is_included_column"]),
                     digest(rows[0]["filter_definition"]) if rows[0]["has_filter"] else "—")
                    for (object_id, _), rows in by_index.items() if object_id == oid
                ])
            grid(lines, ("Závislost", "Rozlišení"), dependency_rows(by_dep[oid]))

    lines.extend(("## Funkce, procedury a ostatní objekty MSSQL", ""))
    for obj in objects:
        if obj["type"] in {"U", "V", "PK", "UQ", "F", "D", "C"}:
            continue
        oid = obj["object_id"]
        mod = by_module.get(oid)
        lines.extend((f"### `{qualified(obj)}`", ""))
        lines.append(f"Druh: `{obj['type_desc']}`; definice SHA-256: "
                     f"`{digest(mod['definition']) if mod and mod['definition'] else 'nepřístupná'}`.")
        lines.append("")
        grid(lines, ("Parametr", "Typ", "Výstup"), [
            (p["parameter_name"] or "[návrat]", p["type_name"], bool(p["is_output"]))
            for p in by_param[oid]
        ])
        grid(lines, ("Závislost", "Rozlišení"), dependency_rows(by_dep[oid]))

    lines.extend(("## Vědomé výjimky ORM identit", "",
                  "`dbo.Mereni_vodomery.recid` a `dbo.Mereni_Kalorimetr.recid` jsou `int NOT NULL "
                  "IDENTITY(1,1)`. ORM je používá jako identitu mapperu, ale databáze na nich "
                  "nemá PK ani UNIQUE. Čtecí kontrola z 2026-10-20 zjistila u obou tabulek "
                  "jedinečné současné hodnoty (`scripts/database/check_mssql_measurement_identity.py`). "
                  "Jde o přijatou katalogovou odchylku podle DEC-220, nikoli o databázově "
                  "vynucenou integritu. Audit je musí nadále viditelně uvádět; fyzický klíč "
                  "vyžaduje samostatnou migraci zdrojové MSSQL databáze.", ""))

    lines.extend(("## Omezení mapy MSSQL", "",
                  "Katalogová vazba zachytí statické závislosti; dynamické SQL a externí databáze "
                  "z ní nelze bezpečně úplně vyvodit. Datové typy uvádějí katalogový název; "
                  "délka a přesnost jsou uvedeny níže u všech sloupců, kde jsou relevantní.", ""))
    grid(lines, ("Objekt", "Sloupec", "Max délka (bajty)", "Přesnost", "Měřítko"), [
        (qualified(next(o for o in objects if o["object_id"] == c["object_id"])),
         c["column_name"], c["max_length"], c["precision"], c["scale"])
        for c in columns
    ])
    OUTPUT.write_text(previous.rstrip() + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"MSSQL inventory added: tables={len(kinds['U'])}, views={len(kinds['V'])}, "
          f"functions={len(kinds['FN']) + len(kinds['IF']) + len(kinds['TF'])}, "
          f"procedures={len(kinds['P'])}, columns={len(columns)}")


if __name__ == "__main__":
    main()
