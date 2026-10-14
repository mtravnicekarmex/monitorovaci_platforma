from datetime import datetime, timedelta, timezone
import importlib.util
import json
from pathlib import Path

import pytest

from moduly.mereni.vodomery.reference_plan import (
    ReferenceError, RemovalApproval, State, checked_keys, key_hash,
    migration_candidates, plan_snapshot, require_known_identifiers, simulate_commit,
)

NOW = datetime(2026, 10, 12, 8, tzinfo=timezone.utc)


def accepted(keys=('POINT_A', 'POINT_B')):
    return plan_snapshot(State(), keys, read_complete=True, accepted_at=NOW,
                         initial_baseline_hash=key_hash(keys)).proposed


def plan(state, keys, **kwargs):
    return plan_snapshot(state, keys, read_complete=True,
                         accepted_at=NOW + timedelta(minutes=1), **kwargs)


@pytest.mark.parametrize('keys,code', [
    ([], 'empty_snapshot'), ([None], 'invalid_identifier'), ([''], 'invalid_identifier'),
    ([' A'], 'invalid_identifier'), (['A\t'], 'invalid_identifier'),
    (['\u2003A'], 'invalid_identifier'), (['A\u00a0'], 'invalid_identifier'),
    (['x' * 251], 'invalid_identifier'), (['A\x00B'], 'invalid_identifier'),
    ([123], 'invalid_identifier'), (['A', 'A'], 'duplicate_identifier'),
    (['\ud800'], 'invalid_identifier'),
])
def test_bad_source_preserves_state(keys, code):
    state = accepted()
    result = plan(state, keys)
    assert result.status == 'rejected' and result.error_code == code
    assert result.proposed is state


def test_hash_is_order_independent_and_framed():
    assert key_hash(['A', 'B']) == key_hash(['B', 'A'])
    assert key_hash(['A|B', 'C']) != key_hash(['A', 'B|C'])
    assert key_hash(['A', 'BC']) != key_hash(['AB', 'C'])
    assert len(checked_keys(['a', 'A', 'é', 'e\u0301'])) == 4


def test_initial_snapshot_requires_exact_review_binding():
    for baseline in (None, key_hash(['OTHER'])):
        result = plan(State(), ['A'], initial_baseline_hash=baseline)
        assert result.status == 'review_required' and result.proposed == State()


def test_repeat_and_addition_preserve_first_seen():
    state = accepted()
    result = plan(state, ['POINT_B', 'POINT_C', 'POINT_A'])
    updated = simulate_commit(state, result)
    assert result.added_count == 1 and result.removed_count == 0
    assert updated.revision == 2
    assert updated.references[0].first_seen_at == NOW
    assert updated.references[0].last_seen_at == NOW + timedelta(minutes=1)
    repeated = plan(updated, ['POINT_A', 'POINT_B', 'POINT_C'])
    assert repeated.added_count == 0
    assert repeated.proposed.references == updated.references


def test_equal_count_replacement_still_requires_review():
    state = accepted()
    result = plan(state, ['POINT_A', 'POINT_C'])
    assert result.status == 'review_required' and result.removed_count == 1
    assert result.proposed is state


def test_exact_removal_review_retains_history_and_return_reuses_key():
    state = accepted()
    pending = plan(state, ['POINT_A'])
    approval = RemovalApproval(state.revision, pending.snapshot_hash, pending.removed_hash)
    updated = simulate_commit(state, plan(state, ['POINT_A'], approval=approval))
    absent = next(r for r in updated.references if r.identifikace == 'POINT_B')
    assert not absent.source_present and absent.first_seen_at == absent.last_seen_at == NOW
    require_known_identifiers(updated, ['POINT_B', 'POINT_B'])
    returned = plan(updated, ['POINT_A', 'POINT_B']).proposed
    row = next(r for r in returned.references if r.identifikace == 'POINT_B')
    assert row.source_present and row.first_seen_at == NOW


@pytest.mark.parametrize('changed', ['revision', 'snapshot', 'removed'])
def test_removal_approval_cannot_be_reused_for_changed_facts(changed):
    state = accepted()
    pending = plan(state, ['POINT_A'])
    args = dict(revision=1, snapshot_hash=pending.snapshot_hash, removed_hash=pending.removed_hash)
    args[{'revision': 'revision', 'snapshot': 'snapshot_hash', 'removed': 'removed_hash'}[changed]] = 99 if changed == 'revision' else '0' * 64
    assert plan(state, ['POINT_A'], approval=RemovalApproval(**args)).status == 'review_required'


def test_unavailable_partial_wrong_source_and_time_do_not_modify_reference():
    state = accepted()
    for keys, complete, source, time in [
        (None, True, 'mssql.Zarizeni_vodomery', NOW),
        (['POINT_A'], False, 'mssql.Zarizeni_vodomery', NOW),
        (['POINT_A'], True, 'unexpected', NOW),
        (['POINT_A'], True, 'mssql.Zarizeni_vodomery', NOW - timedelta(seconds=1)),
    ]:
        result = plan_snapshot(state, keys, read_complete=complete, source=source, accepted_at=time)
        assert result.status != 'accepted' and result.proposed is state


def test_boolean_revision_cannot_approve_removal():
    state = accepted()
    pending = plan(state, ['POINT_A'])
    result = plan(state, ['POINT_A'], approval=RemovalApproval(
        True, pending.snapshot_hash, pending.removed_hash))
    assert result.status == 'rejected' and result.error_code == 'invalid_removal_approval'
    assert result.proposed is state


def test_naive_time_and_corrupt_state_refused():
    with pytest.raises(ReferenceError, match='aware_timestamp_required'):
        plan_snapshot(State(), ['A'], read_complete=True, accepted_at=NOW.replace(tzinfo=None))
    with pytest.raises(ReferenceError, match='invalid_accepted_state'):
        plan(State(revision=1), ['A'])


def test_stale_concurrent_decision_cannot_commit():
    state = accepted()
    first = plan(state, ['POINT_A', 'POINT_B', 'POINT_C'])
    second = plan(state, ['POINT_A', 'POINT_B', 'POINT_D'])
    current = simulate_commit(state, first)
    with pytest.raises(ReferenceError, match='revision_conflict'):
        simulate_commit(current, second)
    assert {r.identifikace for r in current.references} == {'POINT_A', 'POINT_B', 'POINT_C'}


def test_unknown_measurement_blocks_before_advancing_progress():
    state = accepted()
    candidates = [{'identifikace': 'UNKNOWN', 'recid': 10},
                  {'identifikace': 'POINT_A', 'recid': 11}]
    progress = 9
    with pytest.raises(ReferenceError, match='unknown_measurement_identifier'):
        require_known_identifiers(state, [r['identifikace'] for r in candidates])
        progress = max(r['recid'] for r in candidates)
    assert progress == 9


def test_rejected_decision_cannot_be_committed():
    state = accepted()
    with pytest.raises(ReferenceError, match='snapshot_not_accepted'):
        simulate_commit(state, plan(state, []))


def test_summary_and_repr_do_not_expose_identifiers():
    state = accepted(('PRIVATE_POINT',))
    result = plan(state, ['PRIVATE_POINT'])
    assert 'PRIVATE_POINT' not in json.dumps(result.summary()) + repr(result) + repr(state)


def test_candidate_stages_guarded_and_non_destructive_rollback():
    stages = migration_candidates()
    for sql in stages.values():
        assert sql.startswith('BEGIN')
        assert sql.index('RAISE EXCEPTION') < sql.index('COMMIT' if 'COMMIT' in sql else 'ROLLBACK')
        assert 'DROP SCHEMA' not in sql and 'TRUNCATE' not in sql
    assert stages['02_add_fk.sql'].count('ON DELETE RESTRICT ON UPDATE RESTRICT') == 5
    assert stages['03_validate_fk.sql'].count('VALIDATE CONSTRAINT') == 5
    rollback = stages['06_rollback_after_switch.sql']
    assert rollback.rindex('VALIDATE CONSTRAINT') < rollback.index('DROP CONSTRAINT')
    assert 'DROP TABLE' not in rollback


@pytest.fixture
def cli():
    path = Path(__file__).resolve().parents[1] / 'scripts/database/vodomery_reference_dry_run.py'
    spec = importlib.util.spec_from_file_location('reference_dry_run', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_cli_refuses_env_and_existing_or_outside_output(cli, tmp_path):
    with pytest.raises(ReferenceError, match='no_env'):
        cli.read_input(tmp_path / '.env.json')
    with pytest.raises(ReferenceError, match='new_artifact'):
        cli.output_path(tmp_path / 'report.json')
    with pytest.raises(ReferenceError, match='new_artifact'):
        cli.output_path(cli.ROOT / 'artifacts')


def test_sql_whitespace_check_uses_the_same_boundary_characters_as_validator():
    sql = migration_candidates()['01_create.sql']
    whitespace = sql.split("btrim(identifikace, '", 1)[1].split("'", 1)[0]
    # Python's entire Unicode whitespace set, not just ASCII space or tabs.
    assert set(whitespace) == {chr(i) for i in range(0x110000) if chr(i).isspace()}


def test_cli_malformed_input_errors_are_sanitized(cli, tmp_path, capsys, monkeypatch):
    root = tmp_path / 'workspace'
    monkeypatch.setattr(cli, 'ROOT', root)
    payload = tmp_path / 'input.json'
    payload.write_text('{"accepted_at":"SECRET_DATA"}', encoding='utf-8')
    assert cli.main(['--input', str(payload), '--output', str(root / 'artifacts/report.json')]) == 2
    assert 'SECRET_DATA' not in capsys.readouterr().out
    assert not (root / 'artifacts/report.json').exists()


def test_cli_file_only_success_outputs_aggregates_and_guarded_sql(cli, tmp_path, monkeypatch):
    root = tmp_path / 'workspace'
    monkeypatch.setattr(cli, 'ROOT', root)
    path = tmp_path / 'input.json'
    path.write_text(json.dumps(dict(source_name='mssql.Zarizeni_vodomery', read_complete=True,
                                   accepted_at=NOW.isoformat(), keys=['PRIVATE_POINT'])), encoding='utf-8')
    out = root / 'artifacts/report.json'
    assert cli.main(['--input', str(path), '--output', str(out),
                     '--initial-baseline-sha256', key_hash(['PRIVATE_POINT']),
                     '--sql-dir', str(root / 'artifacts/sql')]) == 0
    assert 'PRIVATE_POINT' not in out.read_text()
    assert json.loads(out.read_text())['database_changed'] is False
    assert len(list((root / 'artifacts/sql').glob('*.sql'))) == 6


def rehearsal_module():
    path = Path(__file__).resolve().parents[1] / 'scripts/database/rehearse_vodomery_reference.py'
    spec = importlib.util.spec_from_file_location('reference_rehearsal', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_rehearsal_missing_confirmation_refuses_before_env_or_connection(tmp_path, capsys):
    rehearsal = rehearsal_module()
    with pytest.raises(RuntimeError, match='explicit_rehearsal_confirmation_required'):
        rehearsal.check_confirmation(None)
    assert rehearsal.main(['--output', str(tmp_path / 'proof.json')]) == 2
    assert 'refused_or_failed' in capsys.readouterr().out
    assert not (tmp_path / 'proof.json').exists()


def test_rehearsal_sql_stays_in_test_schema_and_cannot_commit():
    rehearsal = rehearsal_module()
    for name in migration_candidates():
        if name == '05_verify.sql':
            continue
        body = rehearsal.stage_body(name)
        assert 'COMMIT;' not in body and 'BEGIN;' not in body
        assert 'evidence.' not in body and 'monitoring.' not in body and 'qgis.' not in body
        assert f'"{rehearsal.SCHEMA}".' in body


@pytest.mark.parametrize('schema', ['evidence; DROP SCHEMA x', 'a.b', 'UPPER', '', None])
def test_store_refuses_dynamic_identifier_injection(schema):
    from moduly.mereni.vodomery.reference_store import relations
    with pytest.raises(ReferenceError, match='invalid_reference_schema'):
        relations(schema)


def test_store_requires_caller_transaction_before_sql():
    from moduly.mereni.vodomery.reference_store import apply_decision, initialize_state, load_state

    class UnstartedConnection:
        def in_transaction(self):
            return False

        def execute(self, *args):
            pytest.fail('SQL before transaction guard')

    conn = UnstartedConnection()
    for call in (lambda: initialize_state(conn, at=NOW), lambda: load_state(conn),
                 lambda: apply_decision(conn, plan(accepted(), ['POINT_A', 'POINT_B']))):
        with pytest.raises(ReferenceError, match='caller_transaction_required'):
            call()


def test_concurrency_mode_requires_separate_confirmation_before_connection(tmp_path, capsys):
    rehearsal = rehearsal_module()
    assert rehearsal.main(['--concurrency', '--confirm', 'REHEARSE_VODOMERY_REFERENCE',
                           '--output', str(tmp_path / 'proof.json')]) == 2
    assert 'refused_or_failed' in capsys.readouterr().out
    assert not (tmp_path / 'proof.json').exists()
