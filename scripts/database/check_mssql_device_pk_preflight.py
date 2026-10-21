"""Read-only preflight for changing source MSSQL device primary keys to fid.

Prints aggregate/catalog facts only; never prints credentials or row values.
"""

from __future__ import annotations

import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
TABLES = (
    "Zarizeni_elektromery",
    "Zarizeni_kalorimetry",
    "Zarizeni_plynomery",
    "Zarizeni_vodomery",
)


def main() -> None:
    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create(
            "mssql+pyodbc", username=env["USER"], password=env["PASSWORD"],
            host=env["HOST"], port=int(env["MSPORT"]), database=env["MSDATABASE"],
            query={"driver": "ODBC Driver 18 for SQL Server", "Encrypt": "no",
                   "ApplicationIntent": "ReadOnly"},
        ),
        connect_args={"timeout": 5}, hide_parameters=True,
    )
    result = []
    try:
        with engine.connect() as conn:
            conn.connection.driver_connection.timeout = 120
            conn.exec_driver_sql("SET LOCK_TIMEOUT 5000")
            conn.exec_driver_sql("SET DEADLOCK_PRIORITY LOW")
            if conn.exec_driver_sql("SELECT DB_NAME()").scalar_one() != env["MSDATABASE"]:
                raise RuntimeError("wrong_database")
            restore_prereqs = conn.exec_driver_sql("""
                SELECT CASE WHEN SERVERPROPERTY('InstanceDefaultDataPath') IS NOT NULL
                            AND SERVERPROPERTY('InstanceDefaultLogPath') IS NOT NULL
                            THEN 1 ELSE 0 END AS default_paths_available,
                       (SELECT COUNT(*) FROM sys.database_files WHERE type=0) AS data_files,
                       (SELECT COUNT(*) FROM sys.database_files WHERE type=1) AS log_files,
                       (SELECT COUNT(*) FROM sys.database_files WHERE type NOT IN (0,1)) AS other_files
            """).mappings().one()
            for name in TABLES:
                full_name = "dbo." + name
                columns = conn.exec_driver_sql("""
                    SELECT c.name, t.name AS type_name, c.is_nullable, c.is_identity
                    FROM sys.columns c JOIN sys.types t ON t.user_type_id=c.user_type_id
                    WHERE c.object_id=OBJECT_ID(?) AND c.name IN ('fid','identifikace')
                """, (full_name,)).mappings().all()
                pk = conn.exec_driver_sql("""
                    SELECT kc.name AS constraint_name, i.type_desc AS index_type,
                           STRING_AGG(c.name, ',') WITHIN GROUP (ORDER BY ic.key_ordinal) AS columns
                    FROM sys.key_constraints kc
                    JOIN sys.indexes i ON i.object_id=kc.parent_object_id
                                      AND i.index_id=kc.unique_index_id
                    JOIN sys.index_columns ic ON ic.object_id=i.object_id
                                             AND ic.index_id=i.index_id AND ic.key_ordinal>0
                    JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                    WHERE kc.parent_object_id=OBJECT_ID(?) AND kc.type='PK'
                    GROUP BY kc.name,i.type_desc
                """, (full_name,)).mappings().all()
                fid_indexes = conn.exec_driver_sql("""
                    SELECT i.name, i.is_unique, i.has_filter, i.is_primary_key,
                           i.is_unique_constraint, i.type_desc,
                           COUNT(*) AS key_column_count
                    FROM sys.indexes i
                    JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id
                    JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                    WHERE i.object_id=OBJECT_ID(?) AND ic.key_ordinal>0
                    GROUP BY i.object_id,i.index_id,i.name,i.is_unique,i.has_filter,
                             i.is_primary_key,i.is_unique_constraint,i.type_desc
                    HAVING SUM(CASE WHEN ic.key_ordinal=1 AND c.name='fid' THEN 1 ELSE 0 END)=1
                """, (full_name,)).mappings().all()
                identifikace_uq = conn.exec_driver_sql("""
                    SELECT kc.name
                    FROM sys.key_constraints kc
                    JOIN sys.index_columns ic ON ic.object_id=kc.parent_object_id
                                             AND ic.index_id=kc.unique_index_id
                                             AND ic.key_ordinal=1
                    JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id
                    WHERE kc.parent_object_id=OBJECT_ID(?) AND kc.type='UQ'
                      AND c.name='identifikace'
                      AND NOT EXISTS (
                          SELECT 1 FROM sys.index_columns other
                          WHERE other.object_id=ic.object_id AND other.index_id=ic.index_id
                            AND other.key_ordinal>1
                      )
                """, (full_name,)).scalars().all()
                references = conn.exec_driver_sql("""
                    SELECT fk.name, OBJECT_SCHEMA_NAME(fk.parent_object_id) AS source_schema,
                           OBJECT_NAME(fk.parent_object_id) AS source_table,
                           i.name AS referenced_index, fk.is_disabled, fk.is_not_trusted
                    FROM sys.foreign_keys fk
                    LEFT JOIN sys.indexes i ON i.object_id=fk.referenced_object_id
                                           AND i.index_id=fk.key_index_id
                    WHERE fk.referenced_object_id=OBJECT_ID(?)
                """, (full_name,)).mappings().all()
                bound = conn.exec_driver_sql("""
                    SELECT OBJECT_SCHEMA_NAME(d.referencing_id) AS source_schema,
                           OBJECT_NAME(d.referencing_id) AS source_object
                    FROM sys.sql_expression_dependencies d
                    JOIN sys.sql_modules m ON m.object_id=d.referencing_id
                    WHERE d.referenced_id=OBJECT_ID(?) AND m.is_schema_bound=1
                """, (full_name,)).mappings().all()
                counts = conn.exec_driver_sql(
                    f"SELECT COUNT_BIG(*) AS rows, COUNT_BIG(fid) AS nonnull, "
                    f"COUNT_BIG(DISTINCT fid) AS distinct_values "
                    f"FROM dbo.[{name}] OPTION (MAXDOP 1)"
                ).mappings().one()
                can_alter = conn.exec_driver_sql(
                    "SELECT HAS_PERMS_BY_NAME(?, 'OBJECT', 'ALTER')", (full_name,)
                ).scalar_one()
                result.append({
                    "table": full_name,
                    "columns": [dict(row) for row in columns],
                    "primary_keys": [dict(row) for row in pk],
                    "identifikace_unique_constraints": identifikace_uq,
                    "fid_first_indexes": [dict(row) for row in fid_indexes],
                    "referencing_foreign_keys": [dict(row) for row in references],
                    "schema_bound_dependents": [dict(row) for row in bound],
                    "fid_counts": dict(counts),
                    "fid_current_data_unique_nonnull": (
                        counts["rows"] == counts["nonnull"] == counts["distinct_values"]
                    ),
                    "can_alter_table": can_alter == 1,
                })
            conn.rollback()
    finally:
        engine.dispose()
    print(json.dumps({"restore_prerequisites": dict(restore_prereqs),
                      "checks": result}, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
