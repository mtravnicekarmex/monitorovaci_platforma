from __future__ import annotations

import datetime
import sys
from pathlib import Path
from types import SimpleNamespace


sys.path.append(str(Path(__file__).resolve().parents[1]))

from moduly.mereni.vodomery.alerting.service import _build_html_body, _rule_matches_event
from moduly.mereni.vodomery.vodomery_events import EVENT_SUSTAINED_HIGH_USAGE


def _rule(*, min_duration_minutes: int) -> SimpleNamespace:
    return SimpleNamespace(
        enabled=True,
        identifikace=None,
        event_type=EVENT_SUSTAINED_HIGH_USAGE,
        severity_min="HIGH",
        min_duration_minutes=min_duration_minutes,
        send_on="ACTIVE",
    )


def _event(*, duration_minutes: int) -> SimpleNamespace:
    return SimpleNamespace(
        identifikace="E_V1",
        event_type=EVENT_SUSTAINED_HIGH_USAGE,
        severity="HIGH",
        duration_minutes=duration_minutes,
        is_active=True,
        resolved=False,
    )


def test_rule_matches_event_allows_zero_min_duration_after_event_opens():
    assert _rule_matches_event(
        rule=_rule(min_duration_minutes=0),
        event=_event(duration_minutes=0),
        alert_state="ACTIVE_THRESHOLD",
    )


def test_rule_matches_event_duration_threshold_is_inclusive():
    rule = _rule(min_duration_minutes=60)

    assert not _rule_matches_event(
        rule=rule,
        event=_event(duration_minutes=59),
        alert_state="ACTIVE_THRESHOLD",
    )
    assert _rule_matches_event(
        rule=rule,
        event=_event(duration_minutes=60),
        alert_state="ACTIVE_THRESHOLD",
    )


def test_alert_email_formats_naive_event_times_without_utc_shift():
    body = _build_html_body(
        [
            {
                "rule_name": "High usage",
                "identifikace": "E_V1",
                "event_type": EVENT_SUSTAINED_HIGH_USAGE,
                "severity": "HIGH",
                "start_time": datetime.datetime(2026, 4, 13, 8, 15, 0),
                "end_time": datetime.datetime(2026, 4, 13, 9, 15, 0),
                "duration_minutes": 60,
                "alert_state": "ACTIVE_THRESHOLD",
            }
        ]
    )

    assert "13.04.2026 08:15" in body
    assert "13.04.2026 09:15" in body
    assert "13.04.2026 10:15" not in body
