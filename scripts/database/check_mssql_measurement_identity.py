"""Read-only integrity check for the two MSSQL measurement ORM identities.

Scans current recid values but prints aggregate counts and catalog facts only.
No table locks or schema changes are requested; live writers may continue.
"""

from __future__ import annotations

import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine


ROOT = Path(__file__).resolve().parents[2]
TABLES = ("Mereni_vodomery", "Mereni_Kalorimetr")


def main() -> None:
    env = RepositoryEnv(str(ROOT / ".env"))
    engine = create_engine(
        URL.create("mssql+pyodbc", username=env["USER"], password=env["PASSWORD"],
                   host=env["HOST"], port=int(env["MSPORT"]), database=env["MSDATABASE"],
                   query={"driver": "ODBC Driver 18 for SQL Server", "Encrypt": "no",
                          "ApplicationIntent": "ReadOnly"}),
        connect_args={"timeout": 5}, hide_parameters=True,
    )
    results = []
    try:
        with engine.connect() as conn:
            conn.connection.driver_connection.timeout = 120
            conn.exec_driver_sql("SET LOCK_TIMEOUT 5000")
            conn.exec_driver_sql("SET DEADLOCK_PRIORITY LOW")
            if conn.exec_driver_sql("SELECT DB_NAME()").scalar_one() != env["MSDATABASE"]:
                raise RuntimeError("wrong_database")
            for name in TABLES:
                object_name = "dbo." + name
                catalog = conn.exec_driver_sql("""
                    SELECT t.name AS type_name,c.is_nullable,c.is_identity,
                           CONVERT(varchar(40),ic.seed_value) AS seed_value,
                           CONVERT(varchar(40),ic.increment_value) AS increment_value,
                           (SELECT COUNT(*) FROM sys.key_constraints kc
                            WHERE kc.parent_object_id=c.object_id AND kc.type='PK') AS pk_count,
                           (SELECT COUNT(*) FROM sys.indexes i
                            JOIN sys.index_columns ix ON ix.object_id=i.object_id AND ix.index_id=i.index_id
                            WHERE i.object_id=c.object_id AND i.is_unique=1 AND i.has_filter=0
                              AND ix.key_ordinal=1 AND ix.column_id=c.column_id
                              AND NOT EXISTS (SELECT 1 FROM sys.index_columns ix2
                                              WHERE ix2.object_id=i.object_id AND ix2.index_id=i.index_id
                                                AND ix2.key_ordinal>1)) AS recid_unique_index_count
                    FROM sys.columns c JOIN sys.types t ON t.user_type_id=c.user_type_id
                    LEFT JOIN sys.identity_columns ic ON ic.object_id=c.object_id AND ic.column_id=c.column_id
                    WHERE c.object_id=OBJECT_ID(?) AND c.name='recid'
                """, (object_name,)).mappings().one()
                # Exact counts are useful here because IDENTITY alone does not enforce uniqueness.
                counts = conn.exec_driver_sql(
                    f"SELECT COUNT_BIG(*) AS rows, COUNT_BIG(recid) AS nonnull, "
                    f"COUNT_BIG(DISTINCT recid) AS distinct_values FROM dbo.{name} OPTION (MAXDOP 1)"
                ).mappings().one()
                consistent = (catalog["type_name"] == "int" and not catalog["is_nullable"]
                              and catalog["is_identity"] and catalog["seed_value"] == "1"
                              and catalog["increment_value"] == "1"
                              and counts["rows"] == counts["nonnull"] == counts["distinct_values"])
                results.append({"table": object_name, "rows": counts["rows"],
                                "recid_nonnull": counts["nonnull"],
                                "recid_distinct": counts["distinct_values"],
                                "identity_int_1_1_and_current_data_unique": bool(consistent),
                                "pk_count": catalog["pk_count"],
                                "recid_unique_index_count": catalog["recid_unique_index_count"]})
            conn.rollback()
    finally:
        engine.dispose()
    print(json.dumps({"database": env["MSDATABASE"], "checks": results}, ensure_ascii=False))
    if not all(row["identity_int_1_1_and_current_data_unique"] for row in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
