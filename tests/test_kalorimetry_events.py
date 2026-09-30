from datetime import datetime, timedelta
from types import SimpleNamespace

from moduly.mereni.kalorimetry.events import (
    EVENT_SPIKE,
    EVENT_SUSTAINED_HIGH_USAGE,
    KalorimetryEventTransition,
    build_alert_transition_plan,
    evaluate_event_transitions,
    _persist_event_transitions,
)
from moduly.mereni.kalorimetry.database.models import KalorimetryAnomalyEvent


def _score(row_id: int, timestamp: datetime, z_score: float):
    return SimpleNamespace(
        id=row_id,
        identifikace="KAL-01",
        date=timestamp,
        z_score=z_score,
    )


class _FakeScalarResult:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return list(self._rows)


class _FakeExecuteResult:
    def __init__(self, rows):
        self._rows = rows

    def scalars(self):
        return _FakeScalarResult(self._rows)


class _FakeSession:
    def __init__(self, active_events=()):
        self._active_events = list(active_events)
        self.added = []

    def execute(self, _statement):
        return _FakeExecuteResult(self._active_events)

    def add(self, row):
        self.added.append(row)


def test_spike_creates_and_resolves_deterministically():
    start = datetime(2026, 4, 22, 12)
    states, transitions = evaluate_event_transitions(
        [
            _score(1, start, 6.0),
            _score(2, start + timedelta(minutes=15), 0.0),
        ]
    )

    spike_transitions = [
        row for row in transitions if row.event_type == EVENT_SPIKE
    ]
    assert [row.transition for row in spike_transitions] == [
        "CREATED",
        "RESOLVED",
    ]
    assert spike_transitions[0].severity == "HIGH"
    spike_state = next(
        state for state in states if state.event_type == EVENT_SPIKE
    )
    assert spike_state.is_active is False
    assert spike_state.consecutive_count == 0


def test_sustained_event_requires_eight_consecutive_scores():
    start = datetime(2026, 4, 22, 12)
    scores = [
        _score(index, start + timedelta(minutes=15 * index), 3.5)
        for index in range(1, 9)
    ]

    states, transitions = evaluate_event_transitions(scores)

    sustained = [
        row
        for row in transitions
        if row.event_type == EVENT_SUSTAINED_HIGH_USAGE
    ]
    assert len(sustained) == 1
    assert sustained[0].transition == "CREATED"
    state = next(
        state
        for state in states
        if state.event_type == EVENT_SUSTAINED_HIGH_USAGE
    )
    assert state.is_active is True
    assert state.consecutive_count == 8


def test_interrupted_high_usage_does_not_create_sustained_event():
    start = datetime(2026, 4, 22, 12)
    scores = [
        _score(index, start + timedelta(minutes=15 * index), 3.5)
        for index in range(1, 8)
    ]
    scores.append(_score(8, start + timedelta(hours=2), 0.0))

    states, transitions = evaluate_event_transitions(scores)

    assert all(
        row.event_type != EVENT_SUSTAINED_HIGH_USAGE
        for row in transitions
    )
    state = next(
        state
        for state in states
        if state.event_type == EVENT_SUSTAINED_HIGH_USAGE
    )
    assert state.consecutive_count == 0
    assert state.is_active is False


def test_alert_plan_is_delivery_disabled():
    start = datetime(2026, 4, 22, 12)
    _, transitions = evaluate_event_transitions([_score(1, start, 6.0)])

    plan = build_alert_transition_plan(transitions)

    assert plan
    assert all(item.delivery_enabled is False for item in plan)


def test_persist_created_transition_updates_existing_active_event():
    start = datetime(2026, 9, 28, 9, 45)
    active = KalorimetryAnomalyEvent(
        identifikace="Gmt7",
        event_type=EVENT_SPIKE,
        model_version=1,
        start_time=start,
        end_time=None,
        duration_minutes=0,
        max_z_score=5.5,
        severity="HIGH",
        is_active=True,
        resolved=False,
        resolved_at=None,
        last_score_time=start,
    )
    transition_time = datetime(2026, 9, 28, 10, 15)
    session = _FakeSession(active_events=[active])

    _persist_event_transitions(
        session,
        transitions=(
            KalorimetryEventTransition(
                identifier="Gmt7",
                event_type=EVENT_SPIKE,
                transition="CREATED",
                transition_time=transition_time,
                severity="HIGH",
                max_z_score=6.0,
                duration_minutes=0,
            ),
        ),
        model_version=1,
    )

    assert session.added == []
    assert active.is_active is True
    assert active.max_z_score == 6.0
    assert active.duration_minutes == 30
    assert active.last_score_time == transition_time


def test_persist_transitions_resolves_unflushed_created_event():
    start = datetime(2026, 9, 28, 9, 45)
    session = _FakeSession()

    _persist_event_transitions(
        session,
        transitions=(
            KalorimetryEventTransition(
                identifier="Gmt7",
                event_type=EVENT_SPIKE,
                transition="CREATED",
                transition_time=start,
                severity="HIGH",
                max_z_score=6.0,
                duration_minutes=0,
            ),
            KalorimetryEventTransition(
                identifier="Gmt7",
                event_type=EVENT_SPIKE,
                transition="RESOLVED",
                transition_time=start + timedelta(minutes=15),
                severity="HIGH",
                max_z_score=6.0,
                duration_minutes=15,
            ),
            KalorimetryEventTransition(
                identifier="Gmt7",
                event_type=EVENT_SPIKE,
                transition="CREATED",
                transition_time=start + timedelta(minutes=30),
                severity="HIGH",
                max_z_score=5.8,
                duration_minutes=0,
            ),
        ),
        model_version=1,
    )

    assert len(session.added) == 2
    assert session.added[0].is_active is False
    assert session.added[0].resolved is True
    assert session.added[0].end_time == start + timedelta(minutes=15)
    assert session.added[1].is_active is True
    assert session.added[1].resolved is False
