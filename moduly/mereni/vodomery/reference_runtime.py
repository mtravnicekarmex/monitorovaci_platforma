"""Opt-in integration candidate; activation/deployment is a separate operation."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import text

from moduly.mereni.vodomery.reference_plan import (
    ReferenceError, SOURCE, checked_keys, plan_snapshot, require_known_identifiers,
)
from moduly.mereni.vodomery.reference_store import apply_decision, load_state, record_failed_attempt
from moduly.mereni.vodomery.reference_plan import FK_TABLES


def reference_enabled() -> bool:
    from decouple import config
    try:
        return config('VODOMERY_REFERENCE_ENABLED', default=False, cast=bool)
    except ValueError:
        raise ReferenceError('invalid_reference_activation') from None


def fetch_source_keys(engine_ms) -> tuple:
    """One full MSSQL read, no DISTINCT/filter/limit; caller validates duplicates."""
    with engine_ms.connect() as conn:
        # pyodbc per-connection query timeout, not an engine execution hint.
        conn.connection.driver_connection.timeout = 20
        return tuple(conn.execute(text('SELECT identifikace FROM dbo.Zarizeni_vodomery')).scalars().all())


def synchronize_reference(engine_pg, engine_ms):
    """Read local revision, release PG transaction, then fetch remote snapshot.

    Runtime cannot initialize reference/approve removals. Only already migrated
    and initialized state can be synchronized. No remote read under write locks.
    """
    if not reference_enabled():
        return None
    with engine_pg.connect() as conn, conn.begin():
        base = load_state(conn)
        if base.revision == 0:
            raise ReferenceError('reference_migration_required')
        validate_live_fk_contract(conn)
    try:
        keys = fetch_source_keys(engine_ms)
    except Exception:
        keys = None
    attempted = datetime.now(timezone.utc)
    decision = plan_snapshot(base, keys, source=SOURCE, read_complete=keys is not None,
                             accepted_at=attempted)
    with engine_pg.connect() as conn, conn.begin():
        if decision.status != 'accepted':
            record_failed_attempt(conn, decision, at=attempted)
        else:
            state = apply_decision(conn, decision)
    # Failure metadata commits before reporting refusal; successful keys are
    # legitimate source references even if the later measurement transaction fails.
    if decision.status != 'accepted':
        raise ReferenceError(decision.error_code)
    return state


def guard_identifiers(session, keys) -> None:
    if reference_enabled():
        require_known_identifiers(load_state(session.connection()), keys)


def prepare_manual_identifiers(keys) -> None:
    """Before opening a writer transaction; synchronize only for unknown keys."""
    if not reference_enabled():
        return
    candidates = checked_keys(set(keys), allow_empty=True)
    from core.db.connect import ENGINE_MS, ENGINE_PG
    with ENGINE_PG.connect() as conn, conn.begin():
        current = load_state(conn)
    if set(candidates) - {r.identifikace for r in current.references}:
        current = synchronize_reference(ENGINE_PG, ENGINE_MS)
    require_known_identifiers(current, candidates)


def guard_measurement_coverage(session) -> None:
    """Derived profile writers cannot invent reference keys from measurement history."""
    if not reference_enabled():
        return
    load_state(session.connection())
    missing = session.execute(text('''SELECT EXISTS (
        SELECT 1 FROM monitoring."Mereni_vodomery_vse" m
        WHERE m.identifikace IS NOT NULL AND NOT EXISTS (
            SELECT 1 FROM evidence.vodomery_identifikace r WHERE r.identifikace=m.identifikace))''')).scalar_one()
    if missing:
        raise ReferenceError('unknown_measurement_identifier')


def require_initialized_reference(engine) -> None:
    """No auto-DDL. Also required before recreating a consumer with the new FK."""
    with engine.connect() as conn, conn.begin():
        state = load_state(conn)
        if state.revision == 0:
            raise ReferenceError('reference_migration_required')


def validate_live_fk_contract(conn) -> None:
    rows = conn.execute(text('''SELECT t.relname,c.conname,c.confdeltype,c.confupdtype,
        c.convalidated,c.condeferrable,n2.nspname AS target_schema,t2.relname AS target_table
        FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid
        JOIN pg_namespace n ON n.oid=t.relnamespace JOIN pg_class t2 ON t2.oid=c.confrelid
        JOIN pg_namespace n2 ON n2.oid=t2.relnamespace
        WHERE n.nspname='monitoring' AND c.contype='f' ''')).mappings().all()
    by_name = {r['conname']: r for r in rows}
    for table, name, *_ in FK_TABLES:
        row = by_name.get(name)
        if row is None or (row['relname'], row['confdeltype'], row['confupdtype'],
                           row['convalidated'], row['condeferrable'], row['target_schema'], row['target_table']) != (
                table, 'r', 'r', True, False, 'evidence', 'vodomery_identifikace'):
            raise ReferenceError('reference_fk_migration_required')
    tables = {item[0] for item in FK_TABLES}
    if any(r['relname'] in tables and r['target_schema'] == 'qgis' for r in rows):
        raise ReferenceError('legacy_fk_still_present')
