from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from core.db.connect import ENGINE_PG
from moduly.mereni.vodomery.database.models import VodomeryExpectedZero
from moduly.mereni.vodomery.database.runtime_schema import drop_legacy_identifikace_fk
from moduly.mereni.vodomery.reference_runtime import (
    reference_enabled, guard_identifiers, prepare_manual_identifiers, require_initialized_reference,
)
from sqlalchemy import inspect


def ensure_expected_zero_table() -> None:
    if not inspect(ENGINE_PG).has_table(VodomeryExpectedZero.__tablename__, schema="monitoring"):
        require_initialized_reference(ENGINE_PG)
    with ENGINE_PG.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS monitoring"))
        VodomeryExpectedZero.__table__.create(bind=conn, checkfirst=True)
    drop_legacy_identifikace_fk(VodomeryExpectedZero.__tablename__)


def list_expected_zero_devices() -> list[dict[str, object]]:
    ensure_expected_zero_table()
    with Session(ENGINE_PG, autoflush=False, expire_on_commit=False) as session:
        rows = session.execute(
            select(VodomeryExpectedZero).order_by(VodomeryExpectedZero.identifikace)
        ).scalars().all()
        return [
            {
                "identifikace": row.identifikace,
                "updated_by": row.updated_by,
                "created_at": row.created_at,
                "updated_at": row.updated_at,
            }
            for row in rows
        ]


def get_expected_zero_device_set(session: Session | None = None) -> set[str]:
    ensure_expected_zero_table()
    owns_session = session is None
    db_session = session or Session(ENGINE_PG, autoflush=False, expire_on_commit=False)
    try:
        rows = db_session.execute(select(VodomeryExpectedZero.identifikace)).all()
        return {row[0] for row in rows}
    finally:
        if owns_session:
            db_session.close()


def replace_expected_zero_devices(identifikace_list: Iterable[str], updated_by: str | None = None) -> None:
    requested = list(identifikace_list)
    prepare_manual_identifiers(requested)
    ensure_expected_zero_table()
    desired = set(requested) if reference_enabled() else {ident.strip() for ident in requested if ident and ident.strip()}
    with Session(ENGINE_PG, autoflush=False, expire_on_commit=False) as session:
        guard_identifiers(session, desired)
        existing_rows = session.execute(select(VodomeryExpectedZero)).scalars().all()
        existing_by_ident = {row.identifikace: row for row in existing_rows}
        existing_idents = set(existing_by_ident)

        for ident in existing_idents - desired:
            session.delete(existing_by_ident[ident])

        for ident in desired - existing_idents:
            session.add(VodomeryExpectedZero(identifikace=ident, updated_by=updated_by))

        for ident in desired & existing_idents:
            existing_by_ident[ident].updated_by = updated_by

        session.commit()
