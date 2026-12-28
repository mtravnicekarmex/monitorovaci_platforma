from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import smtplib
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine, select

from local_monitoring_agents import water_pilot_email as pilot
from local_monitoring_agents import water_pilot_report as report


@pytest.fixture
def receipt(tmp_path, monkeypatch):
    monkeypatch.setenv("O_EMAIL", "pilot@example.test")
    monkeypatch.setenv("O_APP", "test")
    return tmp_path / "receipts.sqlite3"


def test_concurrent_delivery_sends_only_once_and_only_to_sender(receipt):
    messages = []

    def attempt(_):
        return pilot.deliver_once("daily:test", lambda: ("test", "body", []), database=receipt,
                                  send=lambda **kw: messages.append(kw))

    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(attempt, range(6)))
    assert statuses.count("accepted") == 1
    assert attempt(None) == "already_accepted"
    assert [msg["email_receiver"] for msg in messages] == ["pilot@example.test"]


@pytest.mark.parametrize(("exception", "status", "next_status"), [
    (smtplib.SMTPDataError(450, b"temporary rejection"), "rejected", "accepted"),
    (smtplib.SMTPServerDisconnected(), "unconfirmed", "unconfirmed"),
])
def test_retry_requires_definite_rejection(receipt, exception, status, next_status):
    def failed(**_):
        raise exception

    def build():
        return "test", "body", []

    assert pilot.deliver_once("test", build, database=receipt, send=failed) == status
    assert pilot.deliver_once("test", build, database=receipt, send=lambda **_: None) == next_status


def test_only_approved_sample_and_one_mailbox(receipt, tmp_path, monkeypatch):
    source = tmp_path / "unapproved.json"
    source.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="unexpected_sample"):
        pilot.synthetic_message(source)
    monkeypatch.setenv("O_EMAIL", "a@example.test, b@example.test")
    with pytest.raises(ValueError):
        pilot.deliver_once("test", lambda: pytest.fail("invalid destination"), database=receipt)


def test_source_interval_excludes_other_models_and_midnight_closures():
    with create_engine("sqlite://").connect() as db:
        db.exec_driver_sql("ATTACH ':memory:' AS monitoring")
        db.exec_driver_sql("CREATE TABLE monitoring.vodomery_anomaly_events "
                           "(id INTEGER, model_version INTEGER, start_time TEXT, resolved_at TEXT, is_active BOOLEAN)")
        db.exec_driver_sql("INSERT INTO monitoring.vodomery_anomaly_events VALUES (?,?,?,?,?)", [
            (1, 2, "2026-11-15", None, True), (2, 2, "2026-11-17 02:00", "2026-11-17 05:00", False),
            (3, 2, "2026-11-15", "2026-11-17 00:00:00.000000", False),
            (4, 2, "2026-11-18 00:00:00.000000", None, True), (5, 3, "2026-11-16", None, True),
        ])
        predicate = report._overlap(2, datetime(2026, 11, 17), datetime(2026, 11, 18))
        assert list(db.scalars(select(report.VodomeryAnomalyEvent.id).where(predicate))) == [1, 2]


def test_missed_trigger_before_eight_keeps_todays_report_available():
    assert pilot.due_report_day(datetime(2026, 11, 18, 6, 59, tzinfo=timezone.utc)) == date(2026, 11, 16)
    assert pilot.due_report_day(datetime(2026, 11, 18, 7, 0, tzinfo=timezone.utc)) == date(2026, 11, 17)


def test_digest_distinguishes_source_counts_score_gaps_and_missing_limits():
    now = datetime(2026, 11, 18, 7, tzinfo=timezone.utc)
    event = SimpleNamespace(id=11, start_time=datetime(2026, 11, 16), last_score_time=datetime(2026, 11, 18),
                            resolved_at=None, identifikace="private-meter", event_type="ZERO_FLOW", severity="HIGH")
    body = report.format_daily_report(date(2026, 11, 17), now, 2, {"HIGH": 23}, [event], {},
                                      {"A": "unevaluable"}, {"A", "B"})
    for part in ("1 z 23", "nulový průtok", "chybí ověřené srovnání", "Nevyhodnotitelné: 1", "Chybí výsledek u 1"):
        assert part in body
    assert "private-meter" not in body
