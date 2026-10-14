"""Pure reference planning. No engines, environment reads, writes or delivery.

Returned states are simulations, never proof of a committed database operation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
from typing import Iterable

SOURCE = "mssql.Zarizeni_vodomery"


class ReferenceError(ValueError):
    """Safe bounded error code, without source keys or payloads."""


def utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ReferenceError("aware_timestamp_required")
    return value.astimezone(timezone.utc)


def checked_keys(values: Iterable[str], *, allow_empty: bool = False) -> tuple[str, ...]:
    if isinstance(values, (str, bytes, dict)):
        raise ReferenceError("key_collection_required")
    result = []
    seen = set()
    for value in values:
        if not isinstance(value, str) or not value or len(value) > 250:
            raise ReferenceError("invalid_identifier")
        if value != value.strip() or "\x00" in value:
            raise ReferenceError("invalid_identifier")
        try:
            value.encode("utf-8")
        except UnicodeError:
            raise ReferenceError("invalid_identifier") from None
        if value in seen:
            raise ReferenceError("duplicate_identifier")
        seen.add(value)
        result.append(value)
    if not result and not allow_empty:
        raise ReferenceError("empty_snapshot")
    return tuple(sorted(result, key=lambda key: key.encode("utf-8")))


def key_hash(keys: Iterable[str]) -> str:
    digest = hashlib.sha256(b"vodomery-reference-keys-v1\x00")
    for key in checked_keys(keys, allow_empty=True):
        encoded = key.encode("utf-8")
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    return digest.hexdigest()


@dataclass(frozen=True)
class Reference:
    identifikace: str = field(repr=False)
    first_seen_at: datetime
    last_seen_at: datetime | None
    source_present: bool


@dataclass(frozen=True)
class State:
    revision: int = 0
    references: tuple[Reference, ...] = field(default=(), repr=False)
    last_success_at: datetime | None = None


def validate_state(state: State) -> None:
    if type(state.revision) is not int or state.revision < 0:
        raise ReferenceError("invalid_revision")
    checked_keys((r.identifikace for r in state.references), allow_empty=True)
    if state.revision == 0 and (state.references or state.last_success_at is not None):
        raise ReferenceError("invalid_initial_state")
    if state.revision > 0 and (not state.references or state.last_success_at is None):
        raise ReferenceError("invalid_accepted_state")
    success = utc(state.last_success_at) if state.last_success_at is not None else None
    for row in state.references:
        first = utc(row.first_seen_at)
        last = utc(row.last_seen_at) if row.last_seen_at is not None else None
        if type(row.source_present) is not bool or (row.source_present and last is None):
            raise ReferenceError("invalid_reference_state")
        if (last is not None and last < first) or (success is not None and first > success):
            raise ReferenceError("invalid_reference_time")
        if last is not None and success is not None and last > success:
            raise ReferenceError("invalid_reference_time")


def state_hash(state: State) -> str:
    validate_state(state)
    rows = [[r.identifikace, utc(r.first_seen_at).isoformat(),
             utc(r.last_seen_at).isoformat() if r.last_seen_at else None, r.source_present]
            for r in sorted(state.references, key=lambda r: r.identifikace.encode("utf-8"))]
    encoded = json.dumps([state.revision, rows,
                          utc(state.last_success_at).isoformat() if state.last_success_at else None],
                         ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class RemovalApproval:
    revision: int
    snapshot_hash: str
    removed_hash: str


@dataclass(frozen=True)
class Decision:
    status: str
    error_code: str | None
    base_revision: int
    base_hash: str
    snapshot_hash: str | None
    added_count: int
    removed_count: int
    removed_hash: str | None
    proposed: State = field(repr=False)

    def summary(self) -> dict:
        return dict(mode="dry_run", status=self.status, error_code=self.error_code,
                    base_revision=self.base_revision, snapshot_hash=self.snapshot_hash,
                    added_count=self.added_count, removed_count=self.removed_count,
                    removed_hash=self.removed_hash,
                    proposed_revision=self.proposed.revision,
                    retained_key_count=len(self.proposed.references), database_changed=False)


def plan_snapshot(state: State, keys: Iterable[str] | None, *, source: str = SOURCE,
                  read_complete: bool, accepted_at: datetime,
                  initial_baseline_hash: str | None = None,
                  approval: RemovalApproval | None = None) -> Decision:
    """Validate supplied facts and propose a new immutable state.

    initial_baseline_hash is a review binding, not authorization to write.
    read_complete must come from the future source adapter, not inference from count.
    """
    base_hash = state_hash(state)
    now = utc(accepted_at)

    def failure(status, code, snapshot=None, added=0, removed=0, removed_digest=None):
        return Decision(status, code, state.revision, base_hash, snapshot,
                        added, removed, removed_digest, state)

    if source != SOURCE:
        return failure("rejected", "unexpected_source")
    if keys is None:
        return failure("unavailable", "source_unavailable")
    if read_complete is not True:
        return failure("rejected", "incomplete_snapshot")
    try:
        incoming = checked_keys(keys)
    except ReferenceError as exc:
        return failure("rejected", str(exc))
    fingerprint = key_hash(incoming)
    if state.last_success_at is not None and now < utc(state.last_success_at):
        return failure("rejected", "stale_snapshot_time", fingerprint)
    if state.revision == 0 and initial_baseline_hash != fingerprint:
        return failure("review_required", "initial_baseline_required", fingerprint)
    old = {r.identifikace: r for r in state.references}
    incoming_set = set(incoming)
    removed = tuple(r.identifikace for r in state.references
                    if r.source_present and r.identifikace not in incoming_set)
    added = len(incoming_set - old.keys())
    removed_digest = key_hash(removed)
    if approval is not None and (type(approval.revision) is not int or
                                approval.revision < 0 or
                                not all(isinstance(value, str) and len(value) == 64 and
                                        all(c in '0123456789abcdef' for c in value)
                                        for value in (approval.snapshot_hash, approval.removed_hash))):
        return failure("rejected", "invalid_removal_approval", fingerprint)
    if removed and approval != RemovalApproval(state.revision, fingerprint, removed_digest):
        return failure("review_required", "removed_keys_require_review", fingerprint,
                       added, len(removed), removed_digest)
    next_rows = []
    for key in checked_keys(old.keys() | incoming_set):
        previous = old.get(key)
        present = key in incoming_set
        next_rows.append(Reference(key, previous.first_seen_at if previous else now,
                                   now if present else previous.last_seen_at, present))
    proposed = State(state.revision + 1, tuple(next_rows), now)
    validate_state(proposed)
    return Decision("accepted", None, state.revision, base_hash, fingerprint,
                    added, len(removed), removed_digest, proposed)


def simulate_commit(current: State, decision: Decision) -> State:
    """In-memory revision guard; a DB adapter must still serialize atomically."""
    if decision.status != "accepted":
        raise ReferenceError("snapshot_not_accepted")
    if current.revision != decision.base_revision or state_hash(current) != decision.base_hash:
        raise ReferenceError("revision_conflict")
    return decision.proposed


def require_known_identifiers(state: State, keys: Iterable[str]) -> None:
    """Call before filters/inserts; NULL alert rules use their separate nullable path."""
    validate_state(state)
    if isinstance(keys, (str, bytes, dict)):
        raise ReferenceError("key_collection_required")
    candidates = {checked_keys([key])[0] for key in keys}
    if set(candidates) - {r.identifikace for r in state.references}:
        raise ReferenceError("unknown_measurement_identifier")


FK_TABLES = (
    ("Mereni_vodomery_vse", "fk_vodomery_mereni_ident_reference",
     "Mereni_vodomery_vse_identifikace_fkey", "CASCADE", "RESTRICT"),
    ("vodomery_anomaly_profiles", "fk_vodomery_profiles_ident_reference",
     "vodomery_anomaly_profiles_identifikace_fkey", "NO ACTION", "CASCADE"),
    ("vodomery_anomaly_events", "fk_vodomery_events_ident_reference",
     "vodomery_anomaly_events_identifikace_fkey", "NO ACTION", "CASCADE"),
    ("vodomery_expected_zero", "fk_vodomery_expected_zero_ident_reference",
     "vodomery_expected_zero_identifikace_fkey", "NO ACTION", "CASCADE"),
    ("vodomery_alert_rules", "fk_vodomery_alert_rules_ident_reference",
     "vodomery_alert_rules_identifikace_fkey", "NO ACTION", "CASCADE"),
)


def migration_candidates() -> dict[str, str]:
    """Non-executed SQL candidates with a deliberately closed execution guard.

    Filling, privileges, definition comparison and backup/apply gates remain
    future work; these files are not a production apply runner.
    """
    guard = """-- REVIEW ONLY: no authorization, data load or automatic execution.
DO $$ BEGIN RAISE EXCEPTION 'review_only_not_executable'; END $$;
"""
    # Explicit Python whitespace characters, shared with str.strip validation.
    whitespace = "".join(chr(i) for i in list(range(9, 14)) + list(range(28, 33)) +
                         [133, 160, 5760] + list(range(8192, 8203)) +
                         [8232, 8233, 8239, 8287, 12288])
    literal = whitespace.replace("'", "''")
    create = f"""CREATE TABLE evidence.vodomery_identifikace (
 identifikace varchar(250) PRIMARY KEY,
 first_seen_at timestamptz NOT NULL,
 last_seen_at timestamptz,
 source_present boolean NOT NULL,
 CHECK (identifikace <> '' AND identifikace = btrim(identifikace, '{literal}')),
 CHECK (last_seen_at IS NULL OR last_seen_at >= first_seen_at),
 CHECK (NOT source_present OR last_seen_at IS NOT NULL)
);
CREATE TABLE evidence.vodomery_identifikace_sync (
 source_name varchar(64) PRIMARY KEY CHECK (source_name = 'mssql.Zarizeni_vodomery'),
 revision bigint NOT NULL CHECK (revision >= 0),
 last_attempt_at timestamptz NOT NULL,
 last_success_at timestamptz,
 status varchar(24) NOT NULL CHECK (status IN
   ('never_synced','accepted','review_required','rejected','unavailable')),
 last_error_code varchar(64),
 accepted_key_count bigint NOT NULL CHECK (accepted_key_count >= 0),
 accepted_key_hash varchar(64),
 CHECK (accepted_key_hash IS NULL OR accepted_key_hash ~ '^[0-9a-f]{{64}}$'),
 CHECK (last_error_code IS NULL OR last_error_code ~ '^[a-z_]+$'),
 CHECK (last_success_at IS NULL OR last_attempt_at >= last_success_at),
 CHECK ((revision = 0 AND last_success_at IS NULL AND accepted_key_hash IS NULL
         AND accepted_key_count = 0 AND status <> 'accepted') OR
        (revision > 0 AND last_success_at IS NOT NULL AND accepted_key_hash IS NOT NULL
         AND accepted_key_count > 0 AND status <> 'never_synced')),
 CHECK ((status IN ('accepted','never_synced') AND last_error_code IS NULL) OR
        (status IN ('review_required','rejected','unavailable') AND last_error_code IS NOT NULL))
);
-- No fill, role grants or reference DROP: require reviewed separate steps.
"""
    add, validate, remove, verify, restore, drop_new = [], [], [], [], [], []
    for table, new, old, update, delete in FK_TABLES:
        relation = f'monitoring."{table}"'
        add.append(f'ALTER TABLE {relation} ADD CONSTRAINT "{new}" '
                   'FOREIGN KEY (identifikace) REFERENCES evidence.vodomery_identifikace '
                   '(identifikace) ON DELETE RESTRICT ON UPDATE RESTRICT NOT DEFERRABLE NOT VALID;')
        validate.append(f'ALTER TABLE {relation} VALIDATE CONSTRAINT "{new}";')
        remove.append(f'ALTER TABLE {relation} DROP CONSTRAINT "{old}";')
        verify.append(f"SELECT '{table}' AS relation, count(*) AS missing_rows FROM {relation} t "
                      'WHERE t.identifikace IS NOT NULL AND NOT EXISTS '
                      '(SELECT 1 FROM evidence.vodomery_identifikace r '
                      'WHERE r.identifikace=t.identifikace);')
        restore.append(f'ALTER TABLE {relation} ADD CONSTRAINT "{old}" FOREIGN KEY (identifikace) '
                       'REFERENCES qgis."vodoměry" (identifikace) '
                       f'ON UPDATE {update} ON DELETE {delete} NOT DEFERRABLE NOT VALID;\n'
                       f'ALTER TABLE {relation} VALIDATE CONSTRAINT "{old}";')
        drop_new.append(f'ALTER TABLE {relation} DROP CONSTRAINT "{new}";')
    wrap = lambda statements: "BEGIN;\n" + guard + "SET LOCAL lock_timeout='2s';\n" + \
        "SET LOCAL statement_timeout='20s';\n" + "\n".join(statements) + "\nCOMMIT;\n"
    verify.append("""SELECT c.conname, c.convalidated, c.confdeltype, c.confupdtype,
 c.condeferrable, c.confrelid = 'evidence.vodomery_identifikace'::regclass AS correct_target
 FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid
 JOIN pg_namespace n ON n.oid=t.relnamespace
 WHERE n.nspname='monitoring' AND c.conname IN (
 'fk_vodomery_mereni_ident_reference','fk_vodomery_profiles_ident_reference',
 'fk_vodomery_events_ident_reference','fk_vodomery_expected_zero_ident_reference',
 'fk_vodomery_alert_rules_ident_reference') ORDER BY c.conname;
-- Expected: exactly five validated/non-deferrable rows, both action codes 'r'.
""")
    return {"01_create.sql": wrap([create]), "02_add_fk.sql": wrap(add),
            "03_validate_fk.sql": wrap(validate), "04_remove_legacy_fk.sql": wrap(remove),
            "05_verify.sql": "BEGIN READ ONLY;\n" + guard + "\n".join(verify) + "\nROLLBACK;\n",
            "06_rollback_after_switch.sql": wrap(restore + drop_new)}
