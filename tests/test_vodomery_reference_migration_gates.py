import hashlib
import importlib.util
import json
from argparse import Namespace
from pathlib import Path

import pytest


def module():
    path = Path(__file__).resolve().parents[1] / 'scripts/database/migrate_vodomery_reference.py'
    spec = importlib.util.spec_from_file_location('reference_migration', path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def args(**overrides):
    result = dict(action='create-fill', confirm=None, plan=None, plan_sha256=None,
                  stop_evidence=None, backup_manifest=None, table=None)
    result.update(overrides)
    return Namespace(**result)


def test_confirmation_refused_before_any_file_read(monkeypatch):
    m = module()
    monkeypatch.setattr(m, 'sha', lambda *a: pytest.fail('file read before confirmation'))
    with pytest.raises(RuntimeError, match='explicit_operation_confirmation_required'):
        m.reviewed_plan(args())


@pytest.mark.parametrize('action', ['create-fill', 'add-fk', 'validate-fk', 'drop-old-fk',
                                    'restore-old-fk', 'remove-new-fk'])
def test_each_operation_needs_plan_stop_and_backup(action):
    m = module()
    with pytest.raises(RuntimeError, match='plan_stop_and_backup_required'):
        m.reviewed_plan(args(action=action, confirm=m.CONFIRMATIONS[action]))


def test_modified_plan_is_refused(tmp_path):
    m = module()
    path = tmp_path / 'plan.json'
    path.write_text('{}', encoding='utf-8')
    with pytest.raises(RuntimeError, match='reviewed_plan_hash_mismatch'):
        m.reviewed_plan(args(confirm=m.CONFIRMATIONS['create-fill'], plan=path,
                             plan_sha256='0' * 64, stop_evidence='stop', backup_manifest='backup'))


def test_table_outside_reviewed_five_is_refused(tmp_path):
    m = module()
    path = tmp_path / 'plan.json'
    path.write_text(json.dumps(dict(operation='vodomery_reference_preflight', apply_ready=True,
                                   runner_sha256=m.sha(m.__file__))), encoding='utf-8')
    with pytest.raises(RuntimeError, match='unreviewed_table'):
        m.reviewed_plan(args(action='add-fk', confirm=m.CONFIRMATIONS['add-fk'], plan=path,
                             plan_sha256=m.sha(path), stop_evidence='stop', backup_manifest='backup',
                             table='vodomery_alert_subscriptions'))


@pytest.mark.parametrize('field,value', [('target_schema','qgis'), ('columns',['other']),
                                       ('confdeltype','c'), ('confupdtype','c'), ('condeferrable',True)])
def test_new_fk_requires_exact_integrity_contract(field, value):
    m = module()
    row = dict(target_schema='evidence', target_table='vodomery_identifikace', columns=['identifikace'],
               confdeltype='r', confupdtype='r', condeferrable=False)
    assert m.reference_fk(row)
    row[field] = value
    assert not m.reference_fk(row)


def test_cli_without_confirmation_never_loads_env_or_connects(tmp_path, capsys):
    m = module()
    assert m.main(['create-fill', '--output', str(tmp_path / 'out.json')]) == 2
    assert 'explicit_operation_confirmation_required' in capsys.readouterr().out
    assert not (tmp_path / 'out.json').exists()


def test_rehearsal_remaps_quoted_relations_but_preserves_source_identity():
    path = Path(__file__).resolve().parents[1] / 'scripts/database/rehearse_vodomery_migration_runner.py'
    spec = importlib.util.spec_from_file_location('migration_rehearsal', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sql = '''INSERT INTO "evidence".vodomery_identifikace_sync
        SELECT * FROM mssql."Zarizeni_vodomery" WHERE source_name='mssql.Zarizeni_vodomery' '''
    transformed = m.remap_sql(sql, 'test_only')
    assert '"evidence".' not in transformed
    assert 'FROM "test_only"."Zarizeni_vodomery"' in transformed
    assert "source_name='mssql.Zarizeni_vodomery'" in transformed
