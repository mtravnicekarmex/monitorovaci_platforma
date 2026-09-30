from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, Iterable, Sequence

from moduly.mereni.vodomery.SCVK.historie_vetve import (
    INTERVALY_vetev_L,
    INTERVALY_vetev_dok_poz_voda,
    INTERVALY_vetev_dok_voda,
    INTERVALY_vetev_grobar,
    ziskej_vetev_L,
    ziskej_vetev_dok_poz_voda,
    ziskej_vetev_dok_voda,
    ziskej_vetev_grobar,
)


_ONE_SECOND = timedelta(seconds=1)


@dataclass(frozen=True)
class BranchHistoryDefinition:
    branch_key: str
    title: str
    intervals: tuple[tuple[datetime, datetime, list[str]], ...]
    legacy_resolver: Callable[[datetime], list[str]]


@dataclass(frozen=True)
class BranchMembershipInterval:
    branch_key: str
    identifikace: str
    valid_from: datetime
    valid_to_exclusive: datetime
    position: int
    source: str


BRANCH_HISTORY_DEFINITIONS: tuple[BranchHistoryDefinition, ...] = (
    BranchHistoryDefinition(
        branch_key="SCVK_HE",
        title="HECHT",
        intervals=tuple(INTERVALY_vetev_L),
        legacy_resolver=ziskej_vetev_L,
    ),
    BranchHistoryDefinition(
        branch_key="SCVK_DV",
        title="DOKTOR voda",
        intervals=tuple(INTERVALY_vetev_dok_voda),
        legacy_resolver=ziskej_vetev_dok_voda,
    ),
    BranchHistoryDefinition(
        branch_key="SCVK_DP",
        title="DOKTOR pozarni voda",
        intervals=tuple(INTERVALY_vetev_dok_poz_voda),
        legacy_resolver=ziskej_vetev_dok_poz_voda,
    ),
    BranchHistoryDefinition(
        branch_key="SCVK_GR",
        title="GROBAR",
        intervals=tuple(INTERVALY_vetev_grobar),
        legacy_resolver=ziskej_vetev_grobar,
    ),
)


def iter_legacy_membership_intervals(
    definitions: Sequence[BranchHistoryDefinition] = BRANCH_HISTORY_DEFINITIONS,
    *,
    source: str = "historie_vetve_migration",
) -> tuple[BranchMembershipInterval, ...]:
    rows: list[BranchMembershipInterval] = []
    for definition in definitions:
        boundaries = _collect_definition_boundaries(definition)
        for segment_start, segment_end in zip(boundaries, boundaries[1:]):
            if segment_start >= segment_end:
                continue
            active_identifiers = tuple(dict.fromkeys(definition.legacy_resolver(segment_start)))
            for position, identifikace in enumerate(active_identifiers, start=1):
                rows.append(
                    BranchMembershipInterval(
                        branch_key=definition.branch_key,
                        identifikace=identifikace,
                        valid_from=segment_start,
                        valid_to_exclusive=segment_end,
                        position=position,
                        source=source,
                    )
                )
    return tuple(rows)


def resolve_membership_from_intervals(
    branch_key: str,
    moment: datetime,
    intervals: Iterable[BranchMembershipInterval],
) -> tuple[str, ...]:
    return tuple(
        row.identifikace
        for row in sorted(
            (
                row
                for row in intervals
                if row.branch_key == branch_key
                and row.valid_from <= moment < row.valid_to_exclusive
            ),
            key=lambda row: (row.valid_from, row.position, row.identifikace),
        )
    )


def iter_legacy_parity_probe_times(
    definitions: Sequence[BranchHistoryDefinition] = BRANCH_HISTORY_DEFINITIONS,
) -> tuple[datetime, ...]:
    probe_times: set[datetime] = set()
    for definition in definitions:
        for valid_from, valid_to_inclusive, _ in definition.intervals:
            midpoint = valid_from + (valid_to_inclusive - valid_from) / 2
            probe_times.add(valid_from)
            probe_times.add(midpoint)
            probe_times.add(valid_to_inclusive)
            probe_times.add(valid_to_inclusive + _ONE_SECOND)
    return tuple(sorted(probe_times))


def _collect_definition_boundaries(definition: BranchHistoryDefinition) -> tuple[datetime, ...]:
    boundaries: set[datetime] = set()
    for valid_from, valid_to_inclusive, _ in definition.intervals:
        boundaries.add(valid_from)
        boundaries.add(valid_to_inclusive + _ONE_SECOND)
    return tuple(sorted(boundaries))
