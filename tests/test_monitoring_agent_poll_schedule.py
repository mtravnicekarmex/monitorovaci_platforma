from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from monitoring_agent import __main__ as runtime
from monitoring_agent.audit import _expected_cycle_interval
from monitoring_agent.poll_schedule import next_quarter_hour, wait_for_quarter_hour
from monitoring_agent.settings import RuntimeSettings
from test_monitoring_agent import _write_runtime_env


@pytest.mark.parametrize("stamp, expected", [(0, 900), (899.9, 900), (900, 1800), (-1, 0)])
def test_next_slot_is_strictly_future(stamp, expected):
    assert next_quarter_hour(stamp) == expected


@pytest.mark.parametrize("hour", [0, 1, 2])
def test_prague_autumn_clock_change_keeps_quarter_hour_minutes(hour):
    now = datetime(2026, 10, 25, hour, 14, 59, tzinfo=timezone.utc)
    result = datetime.fromtimestamp(next_quarter_hour(now.timestamp()), ZoneInfo("Europe/Prague"))
    assert result.minute == 15
    assert result.second == 0
    assert result.timestamp() > now.timestamp()


def test_wait_rechecks_clock_and_skips_forward_jump():
    clock_values = iter([899, 899, 1801, 2699, 2700])
    sleeps = []
    wait_for_quarter_hour(clock=lambda: next(clock_values), sleep=sleeps.append)
    assert sleeps == [1, 30, 1]


def test_wait_recalculates_slot_after_backward_clock_jump():
    clock_values = iter([1799, 899, 900])
    sleeps = []
    wait_for_quarter_hour(clock=lambda: next(clock_values), sleep=sleeps.append)
    assert sleeps == [1]


def test_aligned_settings_remain_env_v2_compatible(tmp_path):
    env = tmp_path / ".env"
    _write_runtime_env(env, env_version=2, extra={
        "MONITORING_AGENT_POLL_INTERVAL_SECONDS": "900",
        "MONITORING_AGENT_POLL_JITTER_SECONDS": "0",
        "POLL_ALIGN_QUARTER_HOUR": "true",
    })
    settings = RuntimeSettings.load(env)
    assert settings.poll_align_quarter_hour
    assert settings.env_contract_version == 2
    assert len(settings.endpoint_keys) == 9
    assert not settings.state_dir.exists()


@pytest.mark.parametrize("extra", [
    {"POLL_ALIGN_QUARTER_HOUR": "true"},
    {"POLL_ALIGN_QUARTER_HOUR": "yes"},
])
def test_invalid_alignment_config_is_rejected(tmp_path, extra):
    env = tmp_path / ".env"
    _write_runtime_env(env, extra=extra)
    with pytest.raises(ValueError):
        RuntimeSettings.load(env)


def test_audit_allows_skipped_boundary_after_long_cycle(tmp_path):
    env = tmp_path / ".env"
    _write_runtime_env(env)
    settings = replace(RuntimeSettings.load(env), poll_interval_seconds=900,
                       poll_jitter_seconds=0, poll_align_quarter_hour=True)
    previous = SimpleNamespace(started_at=datetime.fromtimestamp(900, timezone.utc),
                               finished_at=datetime.fromtimestamp(1801, timezone.utc))
    assert _expected_cycle_interval(previous, settings) == 1800


def test_continuous_start_waits_before_first_observation_and_releases_lifecycle(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    _write_runtime_env(env)
    settings = replace(RuntimeSettings.load(env), poll_align_quarter_hour=True)
    events = []
    store = SimpleNamespace(append_lifecycle=lambda **kw: events.append(kw["event"]))

    def wait():
        events.append("wait")

    def observe(**kwargs):
        events.append("observe")
        raise KeyboardInterrupt

    monkeypatch.setattr(runtime, "wait_for_quarter_hour", wait)
    monkeypatch.setattr(runtime, "run_observation_cycle", observe)
    result = runtime._run_polling_process(args=SimpleNamespace(once=False), settings=settings,
                                         client=None, store=store, run_id="test")
    assert result == 130
    assert events == ["process_started", "wait", "observe", "process_stopped"]


def test_once_does_not_wait_for_clock_slot(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    _write_runtime_env(env)
    settings = replace(RuntimeSettings.load(env), poll_align_quarter_hour=True)
    monkeypatch.setattr(runtime, "wait_for_quarter_hour", lambda: pytest.fail("once waited"))
    def observe(**kwargs):
        raise KeyboardInterrupt
    monkeypatch.setattr(runtime, "run_observation_cycle", observe)
    store = SimpleNamespace(append_lifecycle=lambda **kw: None)
    assert runtime._run_polling_process(args=SimpleNamespace(once=True), settings=settings,
                                       client=None, store=store, run_id="test") == 130
