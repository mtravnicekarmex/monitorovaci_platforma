"""Guarded one-time PostgreSQL FK repair for water outlier email deliveries."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text


CONSTRAINT = "vodomery_outlier_email_deliveries_rule_id_fkey"
DELIVERY = "monitoring.vodomery_outlier_email_deliveries"
RULES = "monitoring.vodomery_alert_rules"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    if args.apply != (args.confirm == "ADD_VODOMERY_OUTLIER_RULE_FK"):
        raise RuntimeError("apply_confirmation_required")
    if args.confirm and not args.apply:
        raise RuntimeError("unexpected_confirmation")

    root = Path(__file__).resolve().parents[2]
    env = RepositoryEnv(str(root / ".env"))
    engine = create_engine(
        URL.create(
            "postgresql+psycopg2",
            username=env["USER"], password=env["PASSWORD"],
            host=env["HOST"], port=int(env["PGPORT"]), database=env["PGDATABASE"],
        ),
        connect_args={
            "connect_timeout": 5,
            "options": "-c default_transaction_read_only=on" if not args.apply else "",
        },
        hide_parameters=True,
    )
    try:
        with engine.begin() as conn:
            conn.exec_driver_sql("SET LOCAL lock_timeout = '2s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout = '15s'")
            if conn.exec_driver_sql("SELECT current_database()").scalar_one() != env["PGDATABASE"]:
                raise RuntimeError("wrong_database")

            preconditions = conn.execute(text("""
                SELECT
                    (SELECT relowner = (SELECT oid FROM pg_roles WHERE rolname = current_user)
                     FROM pg_class WHERE oid = CAST(:delivery AS regclass)) AS owns_delivery,
                    has_table_privilege(current_user, :rules, 'REFERENCES') AS may_reference_rules,
                    EXISTS (
                        SELECT 1 FROM pg_constraint
                        WHERE conrelid = CAST(:rules AS regclass) AND contype = 'p'
                          AND pg_get_constraintdef(oid) = 'PRIMARY KEY (id)'
                    ) AS rules_id_is_pk
            """),
               {"delivery": DELIVERY, "rules": RULES}).mappings().one()
            if not all(preconditions.values()):
                raise RuntimeError("fk_preconditions_not_met")

            orphan_count = conn.execute(text("""
                SELECT COUNT(*) FROM monitoring.vodomery_outlier_email_deliveries AS d
                WHERE d.rule_id IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM monitoring.vodomery_alert_rules AS r WHERE r.id = d.rule_id
                )
            """)).scalar_one()
            if orphan_count:
                raise RuntimeError("orphan_rule_references_present")

            existing = conn.execute(text("""
                SELECT conname, convalidated, confdeltype,
                       confrelid = CAST(:rules AS regclass) AS correct_target,
                       pg_get_constraintdef(oid) AS definition
                FROM pg_constraint
                WHERE conrelid = CAST(:delivery AS regclass) AND contype = 'f'
                  AND conkey = ARRAY[
                      (SELECT attnum FROM pg_attribute
                       WHERE attrelid = CAST(:delivery AS regclass) AND attname = 'rule_id')
                  ]::smallint[]
            """), {"delivery": DELIVERY, "rules": RULES}).mappings().all()
            if existing:
                if len(existing) != 1 or not _correct_constraint(existing[0]):
                    raise RuntimeError("different_rule_fk_already_present")
                status = "already_present"
            elif not args.apply:
                status = "ready"
            else:
                conn.exec_driver_sql(f"""
                    ALTER TABLE {DELIVERY}
                    ADD CONSTRAINT {CONSTRAINT}
                    FOREIGN KEY (rule_id) REFERENCES {RULES}(id)
                    ON DELETE SET NULL
                """)
                created = conn.execute(text("""
                    SELECT conname, convalidated, confdeltype,
                           confrelid = CAST(:rules AS regclass) AS correct_target,
                           pg_get_constraintdef(oid) AS definition
                    FROM pg_constraint
                    WHERE conrelid = CAST(:delivery AS regclass) AND conname = :constraint
                """), {"delivery": DELIVERY, "rules": RULES, "constraint": CONSTRAINT}).mappings().one()
                if not _correct_constraint(created):
                    raise RuntimeError("fk_verification_failed")
                status = "applied"
        print(json.dumps({
            "operation": "add_vodomery_outlier_rule_fk",
            "mode": "apply" if args.apply else "dry_run",
            "status": status,
            "orphan_count": orphan_count,
            "database_changed": status == "applied",
        }))
    finally:
        engine.dispose()


def _correct_constraint(row) -> bool:
    return (
        row["conname"] == CONSTRAINT
        and row["convalidated"] is True
        and row["confdeltype"] == "n"
        and row["correct_target"] is True
        and row["definition"].startswith("FOREIGN KEY (rule_id)")
        and "ON DELETE SET NULL" in row["definition"]
    )


if __name__ == "__main__":
    main()
