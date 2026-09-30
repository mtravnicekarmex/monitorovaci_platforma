from __future__ import annotations

import argparse
import hashlib
import sys
from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy import text

sys.path.append(str(Path(__file__).resolve().parents[1]))

from core.db.connect import ENGINE_PG
from moduly.mereni.vodomery.branch_history import (
    BRANCH_HISTORY_DEFINITIONS,
    iter_legacy_membership_intervals,
)


SOURCE = "historie_vetve_migration"
SOURCE_TABLE = "moduly/mereni/vodomery/SCVK/historie_vetve.py"
OPEN_SENTINEL_YEAR = 2099
ONE_SECOND = timedelta(seconds=1)


def _source_fingerprint(
    *,
    branch_key: str,
    identifikace: str,
    valid_from: datetime,
    valid_to_exclusive: datetime | None,
    position: int,
) -> str:
    raw = "|".join(
        (
            branch_key,
            identifikace,
            valid_from.isoformat(),
            valid_to_exclusive.isoformat() if valid_to_exclusive else "open",
            str(position),
        )
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _open_or_exclusive_end(valid_to_exclusive: datetime) -> datetime | None:
    if valid_to_exclusive.year > OPEN_SENTINEL_YEAR:
        return None
    return valid_to_exclusive


def _definition_title_by_branch() -> dict[str, str]:
    return {
        definition.branch_key: definition.title
        for definition in BRANCH_HISTORY_DEFINITIONS
    }


def _load_ddl() -> str:
    return (
        Path(__file__)
        .with_name("postgres_historie_vetvi_scvk.sql")
        .read_text(encoding="utf-8")
    )


def build_rows() -> list[dict[str, object]]:
    title_by_branch = _definition_title_by_branch()
    rows = []
    for index, item in enumerate(iter_legacy_membership_intervals(), start=1):
        valid_to_exclusive = _open_or_exclusive_end(item.valid_to_exclusive)
        rows.append(
            {
                "branch_key": item.branch_key,
                "branch_title": title_by_branch[item.branch_key],
                "identifikace": item.identifikace,
                "valid_from": item.valid_from,
                "valid_to_exclusive": valid_to_exclusive,
                "source_valid_to_inclusive": item.valid_to_exclusive - ONE_SECOND,
                "position": item.position,
                "source": SOURCE,
                "source_table": SOURCE_TABLE,
                "source_row_id": None,
                "source_node_id": None,
                "source_interval_index": index,
                "source_fingerprint": _source_fingerprint(
                    branch_key=item.branch_key,
                    identifikace=item.identifikace,
                    valid_from=item.valid_from,
                    valid_to_exclusive=valid_to_exclusive,
                    position=item.position,
                ),
                "note": "Initial deterministic migration from historie_vetve.py.",
            }
        )
    return rows


def apply_backfill(*, dry_run: bool) -> dict[str, object]:
    rows = build_rows()
    summary = {
        "dry_run": dry_run,
        "row_count": len(rows),
        "branch_counts": {},
        "earliest_valid_from": min(row["valid_from"] for row in rows),
        "open_row_count": sum(1 for row in rows if row["valid_to_exclusive"] is None),
    }
    for row in rows:
        branch_counts = summary["branch_counts"]
        branch_counts[row["branch_key"]] = branch_counts.get(row["branch_key"], 0) + 1

    if dry_run:
        return summary

    insert_sql = text(
        """
        INSERT INTO monitoring.historie_vetvi_scvk (
            branch_key,
            branch_title,
            identifikace,
            valid_from,
            valid_to_exclusive,
            source_valid_to_inclusive,
            position,
            source,
            source_table,
            source_row_id,
            source_node_id,
            source_interval_index,
            source_fingerprint,
            note
        )
        VALUES (
            :branch_key,
            :branch_title,
            :identifikace,
            :valid_from,
            :valid_to_exclusive,
            :source_valid_to_inclusive,
            :position,
            :source,
            :source_table,
            :source_row_id,
            :source_node_id,
            :source_interval_index,
            :source_fingerprint,
            :note
        )
        """
    )
    with ENGINE_PG.begin() as conn:
        for statement in _load_ddl().split(";"):
            if statement.strip():
                conn.execute(text(statement))
        conn.execute(
            text("DELETE FROM monitoring.historie_vetvi_scvk WHERE source = :source"),
            {"source": SOURCE},
        )
        conn.execute(insert_sql, rows)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    summary = apply_backfill(dry_run=args.dry_run)
    print(summary)


if __name__ == "__main__":
    main()
