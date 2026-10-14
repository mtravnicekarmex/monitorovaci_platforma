"""Caller-owned PostgreSQL transactions for the local reference contract.

No engine, environment, source query, automatic DDL, checkpoint or delivery.
Not wired into application runtime. Default schema is the future evidence target.
"""
from __future__ import annotations

import re

from sqlalchemy import text

from moduly.mereni.vodomery.reference_plan import (
    Decision, Reference, ReferenceError, SOURCE, State, state_hash, utc, validate_state,
)


def relations(schema: str) -> tuple[str, str]:
    if not isinstance(schema, str) or not re.fullmatch(r'[a-z_][a-z0-9_]{0,62}', schema):
        raise ReferenceError('invalid_reference_schema')
    return (f'"{schema}".vodomery_identifikace', f'"{schema}".vodomery_identifikace_sync')


def require_transaction(conn) -> None:
    if not conn.in_transaction():
        raise ReferenceError('caller_transaction_required')


def initialize_state(conn, *, at, schema='evidence') -> None:
    """Explicit migration/rehearsal initialization, never a runtime ensure path."""
    require_transaction(conn)
    _, sync = relations(schema)
    conn.execute(text(f"""INSERT INTO {sync}
        (source_name,revision,last_attempt_at,last_success_at,status,last_error_code,
         accepted_key_count,accepted_key_hash)
        VALUES (:source,0,:at,NULL,'never_synced',NULL,0,NULL)"""),
                 {'source': SOURCE, 'at': utc(at)})


def load_state(conn, *, schema='evidence') -> State:
    require_transaction(conn)
    ref, sync = relations(schema)
    # One statement: metadata and keys share a statement snapshot under READ COMMITTED.
    rows = conn.execute(text(f"""SELECT s.revision,s.last_success_at,
        s.accepted_key_count,s.accepted_key_hash,r.identifikace,r.first_seen_at,
        r.last_seen_at,r.source_present
        FROM {sync} s LEFT JOIN {ref} r ON true WHERE s.source_name=:source
        ORDER BY r.identifikace"""), {'source': SOURCE}).mappings().all()
    if not rows:
        raise ReferenceError('reference_not_initialized')
    refs = tuple(Reference(row['identifikace'], row['first_seen_at'], row['last_seen_at'],
                           row['source_present']) for row in rows if row['identifikace'] is not None)
    state = State(rows[0]['revision'], refs, rows[0]['last_success_at'])
    validate_state(state)
    if state.revision > 0:
        from moduly.mereni.vodomery.reference_plan import key_hash
        present = [r.identifikace for r in refs if r.source_present]
        if rows[0]['accepted_key_count'] != len(present) or rows[0]['accepted_key_hash'] != key_hash(present):
            raise ReferenceError('reference_metadata_mismatch')
    return state


def apply_decision(conn, decision: Decision, *, schema='evidence') -> State:
    """Atomically apply an accepted proposal inside the caller's transaction.

    CAS on revision takes the ordinary PostgreSQL row lock. A concurrent winner
    causes RETURNING to be empty after waiting, never a stale overwrite.
    Savepoint rolls back metadata and all keys on any failure. No outer commit.
    """
    require_transaction(conn)
    ref, sync = relations(schema)
    if decision.status != 'accepted':
        raise ReferenceError('snapshot_not_accepted')
    validate_state(decision.proposed)
    if decision.proposed.revision != decision.base_revision + 1:
        raise ReferenceError('invalid_proposed_revision')
    with conn.begin_nested():
        current = load_state(conn, schema=schema)
        if current.revision != decision.base_revision or state_hash(current) != decision.base_hash:
            raise ReferenceError('revision_conflict')
        params = dict(source=SOURCE, base=decision.base_revision,
                      revision=decision.proposed.revision, at=utc(decision.proposed.last_success_at),
                      count=sum(row.source_present for row in decision.proposed.references),
                      digest=decision.snapshot_hash)
        advanced = conn.execute(text(f"""UPDATE {sync} SET revision=:revision,
            last_attempt_at=:at,last_success_at=:at,status='accepted',last_error_code=NULL,
            accepted_key_count=:count,accepted_key_hash=:digest
            WHERE source_name=:source AND revision=:base AND last_attempt_at<=:at
            RETURNING revision"""), params).scalar_one_or_none()
        if advanced is None:
            raise ReferenceError('revision_conflict')
        values = [dict(key=row.identifikace, first=utc(row.first_seen_at),
                       last=utc(row.last_seen_at) if row.last_seen_at else None,
                       present=row.source_present) for row in decision.proposed.references]
        conn.execute(text(f"""INSERT INTO {ref}
            (identifikace,first_seen_at,last_seen_at,source_present)
            VALUES (:key,:first,:last,:present)
            ON CONFLICT (identifikace) DO UPDATE SET
              last_seen_at=EXCLUDED.last_seen_at,source_present=EXCLUDED.source_present"""), values)
        result = load_state(conn, schema=schema)
        if state_hash(result) != state_hash(decision.proposed):
            raise ReferenceError('reference_postwrite_mismatch')
        return result


def record_failed_attempt(conn, decision: Decision, *, at, schema='evidence') -> None:
    """Only attempt metadata changes; successful snapshot/revision/keys stay intact."""
    require_transaction(conn)
    _, sync = relations(schema)
    if decision.status not in ('review_required', 'rejected', 'unavailable'):
        raise ReferenceError('failed_decision_required')
    if not isinstance(decision.error_code, str) or not re.fullmatch(r'[a-z_]{1,64}', decision.error_code):
        raise ReferenceError('invalid_error_code')
    with conn.begin_nested():
        current = load_state(conn, schema=schema)
        if current.revision != decision.base_revision or state_hash(current) != decision.base_hash:
            raise ReferenceError('revision_conflict')
        attempted = utc(at)
        if current.last_success_at is not None and attempted < utc(current.last_success_at):
            raise ReferenceError('stale_attempt_time')
        updated = conn.execute(text(f"""UPDATE {sync} SET last_attempt_at=:at,status=:status,
            last_error_code=:error WHERE source_name=:source AND revision=:revision
            AND last_attempt_at<=:at RETURNING revision"""),
                               dict(at=attempted, status=decision.status, error=decision.error_code,
                                    source=SOURCE, revision=decision.base_revision)).scalar_one_or_none()
        if updated is None:
            raise ReferenceError('revision_or_attempt_conflict')
