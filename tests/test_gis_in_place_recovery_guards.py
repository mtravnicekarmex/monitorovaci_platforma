"""Operator gates must reject execution before opening a production connection."""
import hashlib
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from argparse import Namespace
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    'geometry_recovery', Path(__file__).resolve().parents[1] / 'scripts/database/restore_in_place_geometry.py')
recovery = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(recovery)


def args_for(**overrides):
    args = dict(confirm=None, plan=None, plan_sha256=None, stop_evidence=None,
                backup_manifest=None, schema='evidence', table='vodovodni_potrubi')
    args.update(overrides)
    return Namespace(**args)


def test_missing_confirmation_refuses_before_file_access():
    with pytest.raises(RuntimeError, match='explicit_confirmation_required'):
        recovery.approved_inputs(args_for(), {})


def test_confirmation_does_not_replace_stop_and_backup_proof():
    with pytest.raises(RuntimeError, match='reviewed_plan_stop_and_backup_required'):
        recovery.approved_inputs(args_for(confirm='RESTORE_GEOMETRY'), {})


def reviewed_args(tmp_path, **overrides):
    path = tmp_path / 'plan.json'
    path.write_text(json.dumps({'batch_groups': {'group': [
        {'schema':'evidence','table':'vodovodni_potrubi'}]}}), encoding='utf-8')
    return args_for(confirm='RESTORE_GEOMETRY', plan=str(path),
                    plan_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    stop_evidence=str(tmp_path/'stop.json'),
                    backup_manifest=str(tmp_path/'backup.json'), **overrides)


def test_modified_reviewed_plan_refuses_before_stop_or_backup_access(tmp_path):
    args = reviewed_args(tmp_path)
    Path(args.plan).write_text('{}', encoding='utf-8')
    with pytest.raises(RuntimeError, match='reviewed_plan_hash_mismatch'):
        recovery.approved_inputs(args, {})


def test_unreviewed_table_cannot_be_added_to_command(tmp_path):
    args = reviewed_args(tmp_path, table='other_table')
    with pytest.raises(RuntimeError, match='table_not_in_reviewed_plan'):
        recovery.approved_inputs(args, {})


@pytest.mark.parametrize('evidence', [
    {'operation':'application_stop','stopped':True,'restarted':False},
    {'operation':'scheduler_only_stop','stopped':False,'restarted':False},
    {'operation':'scheduler_only_stop','stopped':True,'restarted':True},
    {'operation':'scheduler_only_stop','stopped':True},
])
def test_failed_or_wrong_stop_evidence_is_rejected(tmp_path, evidence):
    args = reviewed_args(tmp_path)
    Path(args.stop_evidence).write_text(json.dumps(evidence), encoding='utf-8')
    with pytest.raises(RuntimeError, match='scheduler_stop_not_proven'):
        recovery.approved_inputs(args, {})


def test_already_restored_batch_cannot_enter_write_path():
    with pytest.raises(RuntimeError, match='already_restored_no_write_needed'):
        recovery.restore_table(None, {'already_restored':True}, None)


def test_trigger_approval_is_exactly_the_four_reviewed_objects():
    assert len(recovery.APPROVED_TRIGGERS)==4
    assert ('evidence','vodovodni_potrubi','trg_set_nodes') in recovery.APPROVED_TRIGGERS
    assert ('qgis','vodovodni_potrubi','trg_set_nodes') not in recovery.APPROVED_TRIGGERS


def test_empty_unkeyed_table_needs_only_column_restore():
    assert recovery.recovery_primary_key([], [], 0) == []


def test_nonempty_unkeyed_table_cannot_be_updated():
    with pytest.raises(RuntimeError, match='nonempty_table_without_primary_key'):
        recovery.recovery_primary_key([], [], 1)


def test_changed_primary_key_cannot_match_source_rows():
    with pytest.raises(RuntimeError, match='primary_key_changed'):
        recovery.recovery_primary_key([['id']], [['other_id']], 1)


def backup_fixture(tmp_path):
    env={'HOST':'test.invalid','PGPORT':'5432','PGDATABASE':'synthetic_db'}
    stopped=datetime.now(timezone.utc)-timedelta(minutes=5)
    dump=tmp_path/'synthetic.dump';dump.write_bytes(b'synthetic archive')
    manifest={'database':env['PGDATABASE'],'status':'verified',
        'connection_fingerprint':recovery.connection_fingerprint(env),
        'completed_at':(stopped+timedelta(minutes=1)).isoformat(),
        'dump_file':str(dump),'size_bytes':dump.stat().st_size,'sha256':recovery.file_hash(dump)}
    return env,stopped,dump,manifest


def verify_fixture(tmp_path, env, stopped, manifest):
    path=tmp_path/'manifest.json';path.write_text(json.dumps(manifest),encoding='utf-8')
    recovery.verify_backup(path,env,stopped)


def test_correct_fresh_backup_passes(tmp_path):
    env,stopped,dump,manifest=backup_fixture(tmp_path)
    verify_fixture(tmp_path,env,stopped,manifest)


def test_backup_from_other_host_is_rejected(tmp_path):
    env,stopped,dump,manifest=backup_fixture(tmp_path)
    env['HOST']='different.invalid'
    with pytest.raises(RuntimeError,match='backup_wrong_connection'):
        verify_fixture(tmp_path,env,stopped,manifest)


def test_backup_before_scheduler_stop_is_rejected(tmp_path):
    env,stopped,dump,manifest=backup_fixture(tmp_path)
    manifest['completed_at']=(stopped-timedelta(seconds=1)).isoformat()
    with pytest.raises(RuntimeError,match='backup_not_after_stop'):
        verify_fixture(tmp_path,env,stopped,manifest)


def test_modified_backup_with_same_size_is_rejected(tmp_path):
    env,stopped,dump,manifest=backup_fixture(tmp_path)
    dump.write_bytes(b'X'*manifest['size_bytes'])
    with pytest.raises(RuntimeError,match='backup_checksum_mismatch'):
        verify_fixture(tmp_path,env,stopped,manifest)


def test_backup_with_wrong_size_is_rejected(tmp_path):
    env,stopped,dump,manifest=backup_fixture(tmp_path)
    dump.write_bytes(b'X')
    with pytest.raises(RuntimeError,match='backup_file_or_size_mismatch'):
        verify_fixture(tmp_path,env,stopped,manifest)


def test_backup_arguments_keep_owner_acl_and_sequence_data():
    spec=importlib.util.spec_from_file_location('backup',Path(__file__).resolve().parents[1]/'scripts/database/backup_gis_production.py')
    backup=importlib.util.module_from_spec(spec);spec.loader.exec_module(backup)
    args=backup.backup_arguments(Path('synthetic.dump'))
    assert '--no-owner' not in args and '--no-acl' not in args
    assert '--schema-only' not in args and '--data-only' not in args
    assert not any(a.startswith('--table') or a.startswith('--exclude') for a in args)
    assert '--no-password' in args and '--lock-wait-timeout=2s' in args


def objects_module():
    spec=importlib.util.spec_from_file_location('objects',Path(__file__).resolve().parents[1]/'scripts/database/restore_in_place_gis_objects.py')
    objects=importlib.util.module_from_spec(spec);spec.loader.exec_module(objects)
    return objects


def test_cyclic_view_dependencies_are_rejected():
    objects=objects_module()
    rows=[{'schema':'evidence','name':'a'},{'schema':'evidence','name':'b'}]
    src={'view_dependencies':[
        {'schema':'evidence','name':'a','target_schema':'evidence','target_name':'b'},
        {'schema':'evidence','name':'b','target_schema':'evidence','target_name':'a'}]}
    with pytest.raises(RuntimeError,match='view_dependency_cycle'):
        objects.ordered_views({'views':rows},src,recovery)


def test_view_order_resolves_prerequisite_before_dependent():
    objects=objects_module()
    rows=[{'schema':'evidence','name':'a'},{'schema':'evidence','name':'b'}]
    src={'view_dependencies':[{'schema':'evidence','name':'a','target_schema':'evidence','target_name':'b'}]}
    assert [r['name'] for r in objects.ordered_views({'views':rows},src,recovery)]==['b','a']
