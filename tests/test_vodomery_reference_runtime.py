from contextlib import contextmanager
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from moduly.mereni.vodomery import reference_runtime as runtime
from moduly.mereni.vodomery.reference_plan import State, ReferenceError, key_hash, plan_snapshot


def initial():
    return plan_snapshot(State(), ['A'], read_complete=True,
                         accepted_at=datetime(2026, 10, 12, tzinfo=timezone.utc),
                         initial_baseline_hash=key_hash(['A'])).proposed


class FakeEngine:
    def __init__(self, events):
        self.events = events

    @contextmanager
    def connect(self):
        self.events.append('open')
        yield self
        self.events.append('closed')

    @contextmanager
    def begin(self):
        yield self
        self.events.append('commit')


def test_disabled_integration_does_not_connect_or_read_source(monkeypatch):
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: False)
    assert runtime.synchronize_reference(None, None) is None
    runtime.guard_identifiers(None, [None])
    runtime.prepare_manual_identifiers([None])


def test_sync_releases_read_transaction_before_source_and_commits_reference(monkeypatch):
    events = []
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: True)
    monkeypatch.setattr(runtime, 'load_state', lambda c: initial())
    monkeypatch.setattr(runtime, 'validate_live_fk_contract', lambda c: events.append('fk_valid'))

    def fetch(engine):
        assert events[-1] == 'closed'
        events.append('source_read')
        return ('A', 'B')

    monkeypatch.setattr(runtime, 'fetch_source_keys', fetch)
    monkeypatch.setattr(runtime, 'apply_decision', lambda c, d: events.append('apply') or d.proposed)
    updated = runtime.synchronize_reference(FakeEngine(events), object())
    assert updated.revision == 2 and events[-3:] == ['apply', 'commit', 'closed']


def test_rejected_sync_commits_failure_metadata_then_refuses(monkeypatch):
    events = []
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: True)
    monkeypatch.setattr(runtime, 'load_state', lambda c: initial())
    monkeypatch.setattr(runtime, 'validate_live_fk_contract', lambda c: None)
    monkeypatch.setattr(runtime, 'fetch_source_keys', lambda e: [])
    monkeypatch.setattr(runtime, 'record_failed_attempt', lambda c, d, **kw: events.append('failed_metadata'))
    monkeypatch.setattr(runtime, 'apply_decision', lambda *a: pytest.fail('rejected snapshot applied'))
    with pytest.raises(ReferenceError, match='empty_snapshot'):
        runtime.synchronize_reference(FakeEngine(events), object())
    assert events[-3:] == ['failed_metadata', 'commit', 'closed']


def test_source_adapter_reads_without_distinct_or_filter_and_sets_timeout():
    captured = []

    class Conn:
        connection = SimpleNamespace(driver_connection=SimpleNamespace(timeout=0))

        def execute(self, sql):
            captured.append(str(sql))
            return SimpleNamespace(scalars=lambda: SimpleNamespace(all=lambda: ['A', 'A']))

    conn = Conn()

    @contextmanager
    def connect():
        yield conn

    assert runtime.fetch_source_keys(SimpleNamespace(connect=connect)) == ('A', 'A')
    assert conn.connection.driver_connection.timeout == 20
    assert captured == ['SELECT identifikace FROM dbo.Zarizeni_vodomery']


def test_unknown_import_key_refuses_before_filters_or_inserts(monkeypatch):
    from moduly.mereni.vodomery.database import vodomery_db_vse as importer
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: True)
    monkeypatch.setattr(runtime, 'load_state', lambda c: initial())
    monkeypatch.setattr(importer, 'filter_valid_rows', lambda *a: pytest.fail('filtered unknown key'))
    session = SimpleNamespace(connection=lambda: None, execute=lambda *a: pytest.fail('insert before validation'))
    with pytest.raises(ReferenceError, match='unknown_measurement_identifier'):
        importer.import_measurements(session, 'AREAL', [{'identifikace': 'UNKNOWN', 'recid': 10},
                                                        {'identifikace': 'A', 'recid': 11}])


def test_whitespace_rejected_before_filter_can_mutate_input(monkeypatch):
    from moduly.mereni.vodomery.database import vodomery_db_vse as importer
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: True)
    monkeypatch.setattr(runtime, 'load_state', lambda c: initial())
    rows = [{'identifikace': ' A ', 'date': None, 'objem': None}]
    with pytest.raises(ReferenceError, match='invalid_identifier'):
        importer.filter_valid_rows(SimpleNamespace(connection=lambda: None), rows, 'AREAL')
    assert rows[0]['identifikace'] == ' A '


def test_orm_reference_targets_and_map_relationship_cannot_delete_orphan():
    from sqlalchemy.orm import configure_mappers
    from moduly.mereni.vodomery.database import models
    configure_mappers()
    tables = ['Mereni_vodomery', 'VodomeryProfilesAnomaly', 'VodomeryExpectedZero',
              'VodomeryAnomalyEvent', 'VodomeryAlertRule']
    for name in tables:
        fk, = getattr(models, name).__table__.c.identifikace.foreign_keys
        assert fk.target_fullname == 'evidence.vodomery_identifikace.identifikace'
        assert (fk.ondelete, fk.onupdate) == ('RESTRICT', 'RESTRICT')
    relationship = models.Vodomer_areal_Zarizeni_QGIS.__mapper__.relationships['mereni']
    assert relationship.viewonly and 'delete-orphan' not in relationship.cascade
    assert models.Mereni_vodomery.__mapper__.relationships['odberne_misto'].viewonly


def test_active_fk_contract_requires_all_five_new_validated_targets():
    from moduly.mereni.vodomery.reference_plan import FK_TABLES
    rows = [dict(relname=table, conname=name, confdeltype='r', confupdtype='r', convalidated=True,
                 condeferrable=False, target_schema='evidence', target_table='vodomery_identifikace')
            for table, name, *_ in FK_TABLES]
    conn = SimpleNamespace(execute=lambda sql: SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: rows)))
    runtime.validate_live_fk_contract(conn)
    rows[0]['convalidated'] = False
    with pytest.raises(ReferenceError, match='reference_fk_migration_required'):
        runtime.validate_live_fk_contract(conn)


def test_active_fk_contract_rejects_retained_qgis_fk():
    from moduly.mereni.vodomery.reference_plan import FK_TABLES
    rows = [dict(relname=table, conname=name, confdeltype='r', confupdtype='r', convalidated=True,
                 condeferrable=False, target_schema='evidence', target_table='vodomery_identifikace')
            for table, name, *_ in FK_TABLES]
    rows.append(dict(rows[0], conname='old', target_schema='qgis', target_table='vodoměry'))
    conn = SimpleNamespace(execute=lambda sql: SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: rows)))
    with pytest.raises(ReferenceError, match='legacy_fk_still_present'):
        runtime.validate_live_fk_contract(conn)


def test_manual_unknown_is_not_created_when_missing_from_accepted_source(monkeypatch):
    from core.db import connect
    events = []
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: True)
    monkeypatch.setattr(connect, 'ENGINE_PG', FakeEngine(events))
    monkeypatch.setattr(runtime, 'load_state', lambda c: initial())
    monkeypatch.setattr(runtime, 'synchronize_reference', lambda *a: initial())
    with pytest.raises(ReferenceError, match='unknown_measurement_identifier'):
        runtime.prepare_manual_identifiers(['UNKNOWN'])


def test_manual_historical_known_identifier_does_not_fetch_source(monkeypatch):
    from core.db import connect
    from dataclasses import replace
    events = []
    state = initial()
    historical = replace(state, references=tuple(replace(r, source_present=False) for r in state.references))
    monkeypatch.setattr(runtime, 'reference_enabled', lambda: True)
    monkeypatch.setattr(connect, 'ENGINE_PG', FakeEngine(events))
    monkeypatch.setattr(runtime, 'load_state', lambda c: historical)
    monkeypatch.setattr(runtime, 'synchronize_reference', lambda *a: pytest.fail('historical key forced source read'))
    runtime.prepare_manual_identifiers(['A'])
