import datetime
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from moduly.mereni.vodomery.branch_history import (
    BRANCH_HISTORY_DEFINITIONS,
    BranchHistoryDefinition,
    BranchMembershipInterval,
    iter_legacy_membership_intervals,
    iter_legacy_parity_probe_times,
    resolve_membership_from_intervals,
)


def test_legacy_membership_intervals_preserve_inclusive_end_as_exclusive_boundary():
    interval_start = datetime.datetime(2026, 1, 1, 0, 0, 0)
    interval_end = datetime.datetime(2026, 1, 1, 0, 59, 59)
    first_identifier = "A_V1"
    definition = BranchHistoryDefinition(
        branch_key="TEST",
        title="Test",
        intervals=((interval_start, interval_end, [first_identifier]),),
        legacy_resolver=lambda moment: [first_identifier]
        if interval_start <= moment <= interval_end
        else [],
    )

    rows = iter_legacy_membership_intervals([definition])

    first_row = next(row for row in rows if row.identifikace == first_identifier)
    assert first_row == BranchMembershipInterval(
        branch_key="TEST",
        identifikace=first_identifier,
        valid_from=interval_start,
        valid_to_exclusive=interval_end + datetime.timedelta(seconds=1),
        position=1,
        source="historie_vetve_migration",
    )

    assert first_identifier in resolve_membership_from_intervals(
        "TEST",
        interval_end,
        rows,
    )
    assert first_identifier not in resolve_membership_from_intervals(
        "TEST",
        interval_end + datetime.timedelta(seconds=1),
        rows,
    )


def test_legacy_membership_interval_rows_are_deterministic_and_deduplicated_per_source_interval():
    rows = iter_legacy_membership_intervals()
    keys = [
        (
            row.branch_key,
            row.identifikace,
            row.valid_from,
            row.valid_to_exclusive,
            row.position,
        )
        for row in rows
    ]

    assert len(rows) == len(keys)
    assert len(keys) == len(set(keys))
    assert rows == iter_legacy_membership_intervals()


def test_legacy_membership_intervals_match_resolvers_at_boundaries_and_midpoints():
    rows = iter_legacy_membership_intervals()
    probe_times = iter_legacy_parity_probe_times()

    assert probe_times
    for definition in BRANCH_HISTORY_DEFINITIONS:
        for moment in probe_times:
            assert resolve_membership_from_intervals(
                definition.branch_key,
                moment,
                rows,
            ) == tuple(dict.fromkeys(definition.legacy_resolver(moment)))
