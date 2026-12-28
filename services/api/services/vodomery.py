from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

import pandas as pd
from sqlalchemy import bindparam, func, text

from app.metrics_utils import calculate_percentage_deviation
from app.time_utils import prague_now_naive, utc_now_naive
from core.db.connect import ENGINE_PG, get_session_ms, get_session_pg
from moduly.apps.dashboard.time_semantics import local_date_range_to_utc, local_datetime_range_to_utc
from moduly.mereni.vodomery.SCVK.SCVK_data_z_dotazu import paths as SCVK_PATHS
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
from moduly.mereni.vodomery.database.expected_zero import get_expected_zero_device_set
from moduly.mereni.vodomery.branch_meter_check import (
    REPORT_READINGS, check_report_readings, report_allocation_segments,
)
from moduly.mereni.vodomery.database.model_validation import get_active_vodomery_model_version
from moduly.mereni.vodomery.database.models import (
    Mereni_vodomery,
    Vodomer_areal_Zarizeni,
    VodomeryAnomalyEvent,
    VodomeryProfilesAnomaly,
    VodomeryAnomalyScore,
)
from services.api.services.dashboard_auth import (
    AuthorizationError,
    DashboardUserContext,
    require_device_access,
    require_section_access,
)


VALID_SOURCE_FILTERS = {"VSE", "AREAL", "SCVK"}
MIN_VISIBLE_EVENT_DURATION_MINUTES = 120
BRANCH_OVERVIEW_COMPUTE_INTERVAL_MINUTES = 5
BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES = 15


@dataclass(frozen=True)
class BranchDashboardConfig:
    key: str
    title: str
    billing_ident: str
    daily_limit: float | None
    intervals: tuple[tuple[datetime, datetime, list[str]], ...]
    membership_resolver: Callable[[datetime], list[str]]
    comparison_meter_ident: str | None = None


@dataclass(frozen=True)
class BranchLimitProjectionAlert:
    key: str
    title: str
    billing_ident: str
    target_date: date
    daily_limit: float
    expected_end_of_day: float
    expected_vs_limit: float
    actual_total: float
    last_actual_timestamp: datetime | None


@dataclass(frozen=True)
class BranchHistoryMembershipRow:
    branch_key: str
    identifikace: str
    valid_from: datetime
    valid_to_exclusive: datetime | None
    position: int


BRANCH_DASHBOARD_CONFIGS: tuple[BranchDashboardConfig, ...] = (
    BranchDashboardConfig(
        key="SCVK_HE",
        title="HECHT",
        billing_ident="SCVK_HE",
        daily_limit=float(SCVK_PATHS["SCVK_HE"]["denni limit"]),
        intervals=tuple(INTERVALY_vetev_L),
        membership_resolver=ziskej_vetev_L,
        comparison_meter_ident="L_V1",
    ),
    BranchDashboardConfig(
        key="SCVK_DV",
        title="DOKTOR voda",
        billing_ident="SCVK_DV",
        daily_limit=float(SCVK_PATHS["SCVK_DV"]["denni limit"]),
        intervals=tuple(INTERVALY_vetev_dok_voda),
        membership_resolver=ziskej_vetev_dok_voda,
    ),
    BranchDashboardConfig(
        key="SCVK_DP",
        title="DOKTOR požární voda",
        billing_ident="SCVK_DP",
        daily_limit=float(SCVK_PATHS["SCVK_DP"]["denni limit"]),
        intervals=tuple(INTERVALY_vetev_dok_poz_voda),
        membership_resolver=ziskej_vetev_dok_poz_voda,
    ),
    BranchDashboardConfig(
        key="SCVK_GR",
        title="GROBÁR",
        billing_ident="SCVK_GR",
        daily_limit=float(SCVK_PATHS["SCVK_GR"]["denni limit"]),
        intervals=tuple(INTERVALY_vetev_grobar),
        membership_resolver=ziskej_vetev_grobar,
    ),
)

BRANCH_DASHBOARD_CONFIG_BY_BILLING_IDENT = {
    config_item.billing_ident: config_item for config_item in BRANCH_DASHBOARD_CONFIGS
}


def _normalize_source_filter(source_filter: str) -> str:
    normalized = (source_filter or "VSE").strip().upper()
    if normalized not in VALID_SOURCE_FILTERS:
        raise ValueError(
            f"Neznamy source filter '{source_filter}'. Povolené hodnoty: {', '.join(sorted(VALID_SOURCE_FILTERS))}."
        )
    return normalized


def _build_datetime_range(start_date: date, end_date: date) -> tuple[datetime, datetime]:
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    start_dt = datetime.combine(start_date, time.min)
    end_dt = datetime.combine(end_date, time.max)
    return start_dt, end_dt


def _build_exclusive_datetime_range(start_date: date, end_date: date) -> tuple[datetime, datetime]:
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    start_dt = datetime.combine(start_date, time.min)
    end_dt = datetime.combine(end_date, time.min) + timedelta(days=1)
    return start_dt, end_dt


def _to_rounded_float(value: object) -> float | None:
    if value is None:
        return None
    numeric_value = float(value)
    if pd.isna(numeric_value):
        return None
    return round(numeric_value, 3)


def _compute_consumption_between_values(start_value: float | None, end_value: float | None) -> float | None:
    if start_value is None or end_value is None or end_value < start_value:
        return None
    return round(end_value - start_value, 3)


def _normalize_branch_billing_ident(billing_ident: str) -> BranchDashboardConfig:
    normalized = (billing_ident or "").strip().upper()
    config_item = BRANCH_DASHBOARD_CONFIG_BY_BILLING_IDENT.get(normalized)
    if config_item is None:
        allowed_values = ", ".join(sorted(BRANCH_DASHBOARD_CONFIG_BY_BILLING_IDENT))
        raise ValueError(
            f"Neznamy fakturacni vodomer '{billing_ident}'. Povolené hodnoty: {allowed_values}."
        )
    return config_item


def _source_ident_subquery(session, source_filter: str):
    return (
        session.query(Mereni_vodomery.identifikace)
        .filter(Mereni_vodomery.zdroj == source_filter)
        .distinct()
    )


def _get_active_model_version(session) -> int:
    return get_active_vodomery_model_version(session=session, default=1)


def _apply_expected_zero_event_filter(query, expected_zero_idents: set[str]):
    if not expected_zero_idents:
        return query
    return query.filter(
        ~(
            (VodomeryAnomalyEvent.event_type == "ZERO_FLOW")
            & (VodomeryAnomalyEvent.identifikace.in_(tuple(sorted(expected_zero_idents))))
        )
    )


def _resolve_branch_segments(
    config_item: BranchDashboardConfig,
    start_dt: datetime,
    end_dt: datetime,
    additional_boundaries: Iterable[datetime] = (),
    merge_adjacent: bool = True,
) -> list[tuple[datetime, datetime, tuple[str, ...]]]:
    boundaries = {start_dt, end_dt}
    one_second = timedelta(seconds=1)

    for interval_start, interval_end, _ in config_item.intervals:
        effective_start = max(start_dt, interval_start)
        effective_end = min(end_dt, interval_end + one_second)
        if effective_start >= effective_end:
            continue
        boundaries.add(effective_start)
        boundaries.add(effective_end)

    for boundary in additional_boundaries:
        if start_dt < boundary < end_dt:
            boundaries.add(boundary)

    sorted_boundaries = sorted(boundaries)
    segments: list[tuple[datetime, datetime, tuple[str, ...]]] = []

    for index in range(len(sorted_boundaries) - 1):
        segment_start = sorted_boundaries[index]
        segment_end = sorted_boundaries[index + 1]
        if segment_start >= segment_end:
            continue

        probe_time = segment_start + (segment_end - segment_start) / 2
        identifiers = tuple(dict.fromkeys(config_item.membership_resolver(probe_time)))
        if not identifiers:
            continue

        if merge_adjacent and segments and segments[-1][2] == identifiers and segments[-1][1] == segment_start:
            previous_start, _, previous_identifiers = segments[-1]
            segments[-1] = (previous_start, segment_end, previous_identifiers)
            continue

        segments.append((segment_start, segment_end, identifiers))

    return segments


def _load_branch_history_membership_rows(
    connection,
    *,
    branch_keys: Iterable[str],
    start_dt: datetime,
    end_dt: datetime,
) -> tuple[BranchHistoryMembershipRow, ...]:
    unique_branch_keys = tuple(dict.fromkeys(str(branch_key) for branch_key in branch_keys if branch_key))
    if not unique_branch_keys:
        return ()

    statement = text(
        """
        SELECT
            branch_key,
            identifikace,
            valid_from,
            valid_to_exclusive,
            position
        FROM monitoring.historie_vetvi_scvk
        WHERE branch_key IN :branch_keys
          AND valid_from < :end_dt
          AND (
              valid_to_exclusive IS NULL
              OR valid_to_exclusive > :start_dt
          )
        ORDER BY branch_key ASC, valid_from ASC, position ASC, identifikace ASC
        """
    ).bindparams(bindparam("branch_keys", expanding=True))

    rows = connection.execute(
        statement,
        {
            "branch_keys": list(unique_branch_keys),
            "start_dt": start_dt,
            "end_dt": end_dt,
        },
    ).all()

    return tuple(_coerce_branch_history_membership_row(row) for row in rows)


def _coerce_branch_history_membership_row(row: object) -> BranchHistoryMembershipRow:
    if hasattr(row, "_mapping"):
        mapping = row._mapping
        return BranchHistoryMembershipRow(
            branch_key=str(mapping["branch_key"]),
            identifikace=str(mapping["identifikace"]),
            valid_from=mapping["valid_from"],
            valid_to_exclusive=mapping["valid_to_exclusive"],
            position=int(mapping["position"]),
        )

    branch_key, identifikace, valid_from, valid_to_exclusive, position = row
    return BranchHistoryMembershipRow(
        branch_key=str(branch_key),
        identifikace=str(identifikace),
        valid_from=valid_from,
        valid_to_exclusive=valid_to_exclusive,
        position=int(position),
    )


def _resolve_branch_segments_from_history(
    branch_key: str,
    history_rows: Iterable[BranchHistoryMembershipRow],
    start_dt: datetime,
    end_dt: datetime,
    additional_boundaries: Iterable[datetime] = (),
    merge_adjacent: bool = True,
) -> list[tuple[datetime, datetime, tuple[str, ...]]]:
    relevant_rows = tuple(row for row in history_rows if row.branch_key == branch_key)
    boundaries = {start_dt, end_dt}

    for row in relevant_rows:
        effective_start = max(start_dt, row.valid_from)
        effective_end = min(end_dt, row.valid_to_exclusive or end_dt)
        if effective_start >= effective_end:
            continue
        boundaries.add(effective_start)
        boundaries.add(effective_end)

    for boundary in additional_boundaries:
        if start_dt < boundary < end_dt:
            boundaries.add(boundary)

    sorted_boundaries = sorted(boundaries)
    segments: list[tuple[datetime, datetime, tuple[str, ...]]] = []

    for index in range(len(sorted_boundaries) - 1):
        segment_start = sorted_boundaries[index]
        segment_end = sorted_boundaries[index + 1]
        if segment_start >= segment_end:
            continue

        active_rows = sorted(
            (
                row
                for row in relevant_rows
                if row.valid_from <= segment_start
                and (row.valid_to_exclusive is None or segment_start < row.valid_to_exclusive)
            ),
            key=lambda row: (row.position, row.identifikace),
        )
        identifiers = tuple(dict.fromkeys(row.identifikace for row in active_rows))
        if not identifiers:
            continue

        if merge_adjacent and segments and segments[-1][2] == identifiers and segments[-1][1] == segment_start:
            previous_start, _, previous_identifiers = segments[-1]
            segments[-1] = (previous_start, segment_end, previous_identifiers)
            continue

        segments.append((segment_start, segment_end, identifiers))

    return segments


def _resolve_branch_membership_from_history_at(
    branch_key: str,
    history_rows: Iterable[BranchHistoryMembershipRow],
    moment: datetime,
) -> tuple[str, ...]:
    active_rows = sorted(
        (
            row
            for row in history_rows
            if row.branch_key == branch_key
            and row.valid_from <= moment
            and (row.valid_to_exclusive is None or moment < row.valid_to_exclusive)
        ),
        key=lambda row: (row.position, row.identifikace),
    )
    return tuple(dict.fromkeys(row.identifikace for row in active_rows))


def _format_branch_reconnection_timestamp(moment: datetime) -> str:
    return moment.strftime("%H:%M %d.%m.%Y")


def _append_branch_reconnection_note(
    notes_by_branch_and_identifier: dict[tuple[str, str], list[str]],
    *,
    branch_key: str,
    identifikace: str,
    note: str,
) -> None:
    notes = notes_by_branch_and_identifier.setdefault((branch_key, identifikace), [])
    if note not in notes:
        notes.append(note)


def _build_branch_reconnection_notes(
    history_rows: Iterable[BranchHistoryMembershipRow],
    *,
    branch_titles_by_key: dict[str, str],
    start_dt: datetime,
    end_dt: datetime,
) -> dict[tuple[str, str], str]:
    rows = tuple(history_rows)
    starts_by_identifier_and_time: dict[tuple[str, datetime], list[BranchHistoryMembershipRow]] = {}
    ends_by_identifier_and_time: dict[tuple[str, datetime], list[BranchHistoryMembershipRow]] = {}

    for row in rows:
        if start_dt < row.valid_from < end_dt:
            starts_by_identifier_and_time.setdefault((row.identifikace, row.valid_from), []).append(row)
        if row.valid_to_exclusive is not None and start_dt < row.valid_to_exclusive < end_dt:
            ends_by_identifier_and_time.setdefault((row.identifikace, row.valid_to_exclusive), []).append(row)

    notes_by_branch_and_identifier: dict[tuple[str, str], list[str]] = {}
    for transition_key, previous_rows in ends_by_identifier_and_time.items():
        next_rows = starts_by_identifier_and_time.get(transition_key, [])
        if not next_rows:
            continue

        identifikace, transition_time = transition_key
        formatted_time = _format_branch_reconnection_timestamp(transition_time)
        for previous_row in previous_rows:
            for next_row in next_rows:
                if previous_row.branch_key == next_row.branch_key:
                    continue

                previous_branch_title = branch_titles_by_key.get(previous_row.branch_key, previous_row.branch_key)
                next_branch_title = branch_titles_by_key.get(next_row.branch_key, next_row.branch_key)
                _append_branch_reconnection_note(
                    notes_by_branch_and_identifier,
                    branch_key=previous_row.branch_key,
                    identifikace=identifikace,
                    note=f"odběrné místo přepojeno na větev {next_branch_title} v {formatted_time}",
                )
                _append_branch_reconnection_note(
                    notes_by_branch_and_identifier,
                    branch_key=next_row.branch_key,
                    identifikace=identifikace,
                    note=f"odběrné místo přepojeno z větve {previous_branch_title} v {formatted_time}",
                )

    return {
        branch_and_identifier: "; ".join(notes)
        for branch_and_identifier, notes in notes_by_branch_and_identifier.items()
    }


def _prepare_branch_measurements(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    prepared = df.copy()
    prepared["date"] = pd.to_datetime(prepared["date"], errors="coerce")
    prepared["objem"] = pd.to_numeric(prepared["objem"], errors="coerce")
    prepared["delta"] = pd.to_numeric(prepared["delta"], errors="coerce")
    prepared = prepared.dropna(subset=["date", "identifikace"]).sort_values(["identifikace", "date"]).reset_index(drop=True)
    if prepared.empty:
        return prepared

    grouped_frames: list[pd.DataFrame] = []
    for _, group in prepared.groupby("identifikace", sort=False):
        item = group.copy()
        diff_from_volume = item["objem"].diff()
        item["spotreba"] = item["delta"].where(item["delta"].notna(), diff_from_volume)
        item["spotreba"] = pd.to_numeric(item["spotreba"], errors="coerce").fillna(0.0)
        item.loc[item["spotreba"] < 0, "spotreba"] = 0.0
        if "platne" in item.columns:
            item.loc[~item["platne"].fillna(True), "spotreba"] = 0.0
        item.loc[item["reset_detected"].fillna(False), "spotreba"] = 0.0
        item["spotreba"] = item["spotreba"].round(3)
        grouped_frames.append(item)

    return pd.concat(grouped_frames, ignore_index=True)


def _aggregate_hourly_branch_values(df: pd.DataFrame, *, value_column: str) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["identifikace", "hour_bucket", value_column])

    hourly_df = (
        df.groupby(["identifikace", "hour_bucket"], as_index=False)
        .agg(**{value_column: (value_column, "sum")})
    )
    hourly_df[value_column] = pd.to_numeric(hourly_df[value_column], errors="coerce").fillna(0.0).round(3)
    return hourly_df


def _build_time_boundaries(
    start_dt: datetime,
    end_dt: datetime,
    *,
    interval_minutes: int,
    additional_boundaries: Iterable[datetime] = (),
) -> tuple[datetime, ...]:
    if interval_minutes <= 0:
        raise ValueError("interval_minutes must be greater than zero")
    if start_dt >= end_dt:
        return (start_dt, end_dt)

    boundaries = {start_dt, end_dt}
    current = start_dt
    interval = timedelta(minutes=interval_minutes)
    while current < end_dt:
        current += interval
        if start_dt < current < end_dt:
            boundaries.add(current)

    for boundary in additional_boundaries:
        if start_dt < boundary < end_dt:
            boundaries.add(boundary)

    return tuple(sorted(boundaries))


def _build_atomic_time_segments(
    start_dt: datetime,
    end_dt: datetime,
    *,
    additional_boundaries: Iterable[datetime] = (),
) -> list[tuple[datetime, datetime]]:
    boundaries = _build_time_boundaries(
        start_dt,
        end_dt,
        interval_minutes=BRANCH_OVERVIEW_COMPUTE_INTERVAL_MINUTES,
        additional_boundaries=additional_boundaries,
    )
    return [
        (segment_start, segment_end)
        for segment_start, segment_end in zip(boundaries, boundaries[1:])
        if segment_start < segment_end
    ]


def _floor_to_interval(moment: datetime | pd.Timestamp, *, interval_minutes: int) -> pd.Timestamp:
    timestamp = pd.Timestamp(moment)
    day_start = timestamp.normalize()
    minutes_from_midnight = timestamp.hour * 60 + timestamp.minute
    bucket_minute = minutes_from_midnight // interval_minutes * interval_minutes
    return day_start + pd.Timedelta(minutes=bucket_minute)


def _allocate_interval_values_to_segments(
    df: pd.DataFrame,
    *,
    segments: Iterable[tuple[datetime, datetime]],
    value_column: str,
    use_report_utc: bool = False,
) -> pd.DataFrame:
    output_columns = ["identifikace", "segment_start", "segment_end", "display_bucket", value_column]
    if df.empty:
        return pd.DataFrame(columns=output_columns)

    prepared = df.copy()
    prepared["date"] = pd.to_datetime(prepared["date"], errors="coerce")
    prepared["interval_minutes"] = pd.to_numeric(prepared["interval_minutes"], errors="coerce")
    prepared[value_column] = pd.to_numeric(prepared[value_column], errors="coerce")
    prepared = prepared.dropna(subset=["date", "identifikace", "interval_minutes", value_column])
    if prepared.empty:
        return pd.DataFrame(columns=output_columns)

    rows: list[dict[str, object]] = []
    segment_list = (
        tuple(report_allocation_segments(segments)) if use_report_utc
        else tuple((start, end, start, end) for start, end in segments)
    )
    for source_row in prepared.itertuples(index=False):
        interval_minutes = float(getattr(source_row, "interval_minutes"))
        if interval_minutes <= 0:
            continue
        interval_end = pd.Timestamp(source_row.time_utc if use_report_utc else source_row.date).to_pydatetime()
        interval_start = interval_end - timedelta(minutes=interval_minutes)
        interval_seconds = (interval_end - interval_start).total_seconds()
        if interval_seconds <= 0:
            continue

        value = float(getattr(source_row, value_column))
        for start, end, segment_start, segment_end in segment_list:
            overlap_start = max(interval_start, start)
            overlap_end = min(interval_end, end)
            overlap_seconds = (overlap_end - overlap_start).total_seconds()
            if overlap_seconds <= 0:
                continue
            rows.append(
                {
                    "identifikace": str(getattr(source_row, "identifikace")),
                    "segment_start": segment_start,
                    "segment_end": segment_end,
                    "display_bucket": _floor_to_interval(
                        segment_start,
                        interval_minutes=BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES,
                    ),
                    value_column: value * overlap_seconds / interval_seconds,
                }
            )

    if not rows:
        return pd.DataFrame(columns=output_columns)

    allocated = pd.DataFrame(rows, columns=output_columns)
    allocated[value_column] = pd.to_numeric(allocated[value_column], errors="coerce").fillna(0.0)
    return allocated


def _sum_allocated_by_bucket(
    allocated_df: pd.DataFrame,
    *,
    value_column: str,
) -> dict[pd.Timestamp, float]:
    if allocated_df.empty:
        return {}
    bucket_values = (
        allocated_df.groupby("display_bucket", as_index=False)
        .agg(**{value_column: (value_column, "sum")})
    )
    return {
        pd.Timestamp(row.display_bucket): round(float(getattr(row, value_column)), 3)
        for row in bucket_values.itertuples(index=False)
    }


def _allocated_bucket_keys(allocated_df: pd.DataFrame) -> set[pd.Timestamp]:
    if allocated_df.empty or "display_bucket" not in allocated_df.columns:
        return set()
    return {
        pd.Timestamp(bucket)
        for bucket in pd.to_datetime(
            allocated_df["display_bucket"],
            errors="coerce",
        ).dropna()
    }


def _sum_allocated_by_identifier_bucket(
    allocated_df: pd.DataFrame,
    *,
    value_column: str,
    preserve_total: bool = False,
) -> dict[tuple[str, pd.Timestamp], float]:
    if allocated_df.empty:
        return {}
    bucket_values = (
        allocated_df.groupby(["identifikace", "display_bucket"], as_index=False)
        .agg(**{value_column: (value_column, "sum")})
    )
    if preserve_total:
        # Carry fractions of a litre across display buckets so their rounded
        # values still sum to the measured volume for this meter.
        cumulative = bucket_values.groupby("identifikace")[value_column].cumsum().round(3)
        bucket_values[value_column] = cumulative - cumulative.groupby(bucket_values["identifikace"]).shift(fill_value=0)
    return {
        (str(row.identifikace), pd.Timestamp(row.display_bucket)): round(float(getattr(row, value_column)), 3)
        for row in bucket_values.itertuples(index=False)
    }


def _allocated_identifier_bucket_keys(allocated_df: pd.DataFrame) -> set[tuple[str, pd.Timestamp]]:
    if allocated_df.empty or not {"identifikace", "display_bucket"}.issubset(allocated_df.columns):
        return set()
    prepared = allocated_df.loc[:, ["identifikace", "display_bucket"]].copy()
    prepared["display_bucket"] = pd.to_datetime(prepared["display_bucket"], errors="coerce")
    prepared = prepared.dropna(subset=["identifikace", "display_bucket"])
    return {
        (str(row.identifikace), pd.Timestamp(row.display_bucket))
        for row in prepared.itertuples(index=False)
    }


def _assign_hour_bucket_for_interval_end(dates: pd.Series) -> pd.Series:
    parsed_dates = pd.to_datetime(dates, errors="coerce")
    exact_hour_mask = (
        parsed_dates.dt.minute.eq(0)
        & parsed_dates.dt.second.eq(0)
        & parsed_dates.dt.microsecond.eq(0)
    )
    bucket_source = parsed_dates.where(
        ~exact_hour_mask,
        parsed_dates - pd.Timedelta(microseconds=1),
    )
    return bucket_source.dt.floor("h")


def _serialize_dataframe_rows(df: pd.DataFrame) -> list[dict[str, object]]:
    if df.empty:
        return []
    serialized = df.copy()
    for column in serialized.columns:
        if pd.api.types.is_datetime64_any_dtype(serialized[column]):
            serialized[column] = pd.Series(
                [
                    None
                    if pd.isna(value)
                    else value.to_pydatetime()
                    if isinstance(value, pd.Timestamp)
                    else value
                    for value in serialized[column]
                ],
                index=serialized.index,
                dtype="object",
            )
    serialized = serialized.where(pd.notna(serialized), None)
    records: list[dict[str, object]] = []
    for row in serialized.to_dict(orient="records"):
        normalized_row: dict[str, object] = {}
        for key, value in row.items():
            if hasattr(value, "item"):
                value = value.item()
            if pd.isna(value):
                value = None
            normalized_row[key] = value
        records.append(normalized_row)
    return records


def _load_last_valid_measurements_at_or_before(
    conn,
    identifiers: Iterable[str],
    cutoff: datetime,
) -> dict[str, float | None]:
    unique_identifiers = list(dict.fromkeys(str(identifier) for identifier in identifiers if identifier))
    if not unique_identifiers:
        return {}
    cutoff_utc, _ = local_datetime_range_to_utc(cutoff, cutoff)

    statement = text(
        """
        WITH ranked_measurements AS (
            SELECT
                identifikace,
                objem,
                ROW_NUMBER() OVER (
                    PARTITION BY identifikace
                    ORDER BY time_utc DESC, id DESC
                ) AS row_num
            FROM monitoring."Mereni_vodomery_vse"
            WHERE identifikace IN :identifiers
              AND time_utc <= :cutoff_utc
              AND platne = TRUE
              AND objem IS NOT NULL
        )
        SELECT identifikace, objem
        FROM ranked_measurements
        WHERE row_num = 1
        """
    ).bindparams(bindparam("identifiers", expanding=True))

    rows = conn.execute(
        statement,
        {
            "identifiers": unique_identifiers,
            "cutoff_utc": cutoff_utc,
        },
    ).all()
    return {str(identifikace): _to_rounded_float(objem) for identifikace, objem in rows}


def _to_display_end(exclusive_end: datetime) -> datetime:
    return exclusive_end - timedelta(seconds=1)


def _collect_device_assignment_intervals(
    effective_segments: Iterable[tuple[datetime, datetime, tuple[str, ...]]],
) -> dict[str, list[tuple[datetime, datetime]]]:
    device_intervals: dict[str, list[tuple[datetime, datetime]]] = {}
    for segment_start, segment_end, identifiers in effective_segments:
        for identifier in identifiers:
            intervals = device_intervals.setdefault(identifier, [])
            if intervals and intervals[-1][1] == segment_start:
                intervals[-1] = (intervals[-1][0], segment_end)
            else:
                intervals.append((segment_start, segment_end))
    return device_intervals


def _build_branch_billing_payload(
    *,
    config_item: BranchDashboardConfig,
    start_date: date,
    end_date: date,
    period_start: datetime,
    period_end: datetime,
    effective_segments: list[tuple[datetime, datetime, tuple[str, ...]]],
    snapshot_cache: dict[datetime, dict[str, float | None]],
) -> dict[str, object]:
    all_active_devices = tuple(
        dict.fromkeys(
            identifier
            for _, _, segment_identifiers in effective_segments
            for identifier in segment_identifiers
        )
    )
    device_totals = {identifier: 0.0 for identifier in all_active_devices}
    device_active_segment_counts = {identifier: 0 for identifier in all_active_devices}
    device_segments_with_data_counts = {identifier: 0 for identifier in all_active_devices}

    segment_rows: list[dict[str, object]] = []
    for segment_start, segment_end, active_devices in effective_segments:
        segment_consumptions: list[float] = []
        segment_device_consumptions: list[dict[str, object]] = []
        devices_with_data_count = 0
        for identifier in active_devices:
            device_active_segment_counts[identifier] = device_active_segment_counts.get(identifier, 0) + 1
            consumption = _compute_consumption_between_values(
                snapshot_cache.get(segment_start, {}).get(identifier),
                snapshot_cache.get(segment_end, {}).get(identifier),
            )
            if consumption is None:
                continue
            device_totals[identifier] = round(device_totals.get(identifier, 0.0) + consumption, 3)
            device_segments_with_data_counts[identifier] = device_segments_with_data_counts.get(identifier, 0) + 1
            devices_with_data_count += 1
            segment_consumptions.append(consumption)
            segment_device_consumptions.append(
                {
                    "identifikace": identifier,
                    "spotreba": consumption,
                }
            )

        billing_consumption = _compute_consumption_between_values(
            snapshot_cache.get(segment_start, {}).get(config_item.billing_ident),
            snapshot_cache.get(segment_end, {}).get(config_item.billing_ident),
        )
        submeter_consumption = round(sum(segment_consumptions), 3) if segment_consumptions else 0.0
        difference = None
        if billing_consumption is not None:
            difference = round(billing_consumption - submeter_consumption, 3)

        segment_rows.append(
            {
                "start_time": segment_start,
                "end_time": _to_display_end(segment_end),
                "active_devices": list(active_devices),
                "device_count": len(active_devices),
                "devices_with_data_count": devices_with_data_count,
                "devices_without_data_count": len(active_devices) - devices_with_data_count,
                "submeter_consumption": submeter_consumption,
                "billing_consumption": billing_consumption,
                "difference": difference,
                "device_consumptions": segment_device_consumptions,
            }
        )

    device_interval_map = _collect_device_assignment_intervals(effective_segments)
    assignment_rows: list[dict[str, object]] = []
    for identifier, intervals in sorted(device_interval_map.items()):
        for interval_start, interval_end in intervals:
            assignment_rows.append(
                {
                    "identifikace": identifier,
                    "start_time": interval_start,
                    "end_time": _to_display_end(interval_end),
                    "duration_hours": round((interval_end - interval_start).total_seconds() / 3600, 2),
                }
            )

    billing_start_value = snapshot_cache.get(period_start, {}).get(config_item.billing_ident)
    billing_end_value = snapshot_cache.get(period_end, {}).get(config_item.billing_ident)
    billing_consumption = _compute_consumption_between_values(billing_start_value, billing_end_value)
    if billing_consumption is None and segment_rows:
        candidate_values = [row["billing_consumption"] for row in segment_rows if row["billing_consumption"] is not None]
        if candidate_values:
            billing_consumption = round(sum(candidate_values), 3)

    submeter_consumption_total = round(sum(device_totals.values()), 3) if device_totals else 0.0
    difference = None
    coverage_percent = None
    if billing_consumption is not None:
        difference = round(billing_consumption - submeter_consumption_total, 3)
        if billing_consumption > 0:
            coverage_percent = round(submeter_consumption_total / billing_consumption * 100, 1)

    device_rows: list[dict[str, object]] = []
    for identifier in all_active_devices:
        device_consumption = round(device_totals.get(identifier, 0.0), 3)
        share_of_submeters = (
            round(device_consumption / submeter_consumption_total * 100, 1)
            if submeter_consumption_total > 0
            else 0.0
        )
        share_of_billing = (
            round(device_consumption / billing_consumption * 100, 1)
            if billing_consumption is not None and billing_consumption > 0
            else None
        )
        allocated_billing_consumption = (
            round(billing_consumption * device_consumption / submeter_consumption_total, 3)
            if billing_consumption is not None and submeter_consumption_total > 0
            else None
        )
        intervals = device_interval_map.get(identifier, [])
        device_rows.append(
            {
                "identifikace": identifier,
                "spotreba": device_consumption,
                "podil_na_podruznych_procent": share_of_submeters,
                "podil_na_fakturacnim_procent": share_of_billing,
                "rozpoctena_fakturacni_spotreba": allocated_billing_consumption,
                "active_segment_count": device_active_segment_counts.get(identifier, 0),
                "segments_with_data_count": device_segments_with_data_counts.get(identifier, 0),
                "segments_without_data_count": (
                    device_active_segment_counts.get(identifier, 0)
                    - device_segments_with_data_counts.get(identifier, 0)
                ),
                "active_from": intervals[0][0] if intervals else None,
                "active_to": _to_display_end(intervals[-1][1]) if intervals else None,
            }
        )

    device_rows.sort(key=lambda row: (-float(row["spotreba"]), str(row["identifikace"])))

    return {
        "branch_key": config_item.key,
        "branch_title": config_item.title,
        "billing_ident": config_item.billing_ident,
        "start_date": start_date,
        "end_date": end_date,
        "billing_start_value": billing_start_value,
        "billing_end_value": billing_end_value,
        "billing_consumption": billing_consumption,
        "submeter_consumption_total": submeter_consumption_total,
        "difference": difference,
        "coverage_percent": coverage_percent,
        "active_device_count": len(all_active_devices),
        "active_segment_count": len(effective_segments),
        "device_rows": device_rows,
        "assignment_rows": assignment_rows,
        "segment_rows": segment_rows,
    }


def list_accessible_devices(
    user_context: DashboardUserContext,
    *,
    source_filter: str = "VSE",
    limit: int = 500,
) -> list[str]:
    require_section_access(user_context, "vodomery")
    source_filter = _normalize_source_filter(source_filter)

    session = get_session_pg()
    try:
        query = session.query(Mereni_vodomery.identifikace).distinct()
        if not user_context.is_admin:
            query = query.filter(Mereni_vodomery.identifikace.in_(user_context.allowed_devices))
        if source_filter != "VSE":
            query = query.filter(Mereni_vodomery.zdroj == source_filter)

        rows = query.order_by(Mereni_vodomery.identifikace).limit(limit).all()
        return [str(row[0]) for row in rows if row[0]]
    finally:
        session.close()


def list_branch_billing_options(user_context: DashboardUserContext) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")
    return [
        {
            "key": config_item.key,
            "title": config_item.title,
            "billing_ident": config_item.billing_ident,
        }
        for config_item in BRANCH_DASHBOARD_CONFIGS
    ]


def load_branch_billing_period(
    user_context: DashboardUserContext,
    *,
    billing_ident: str,
    start_date: date,
    end_date: date,
) -> dict[str, object]:
    require_section_access(user_context, "vodomery")
    config_item = _normalize_branch_billing_ident(billing_ident)
    period_start, period_end = _build_exclusive_datetime_range(start_date, end_date)
    effective_segments = _resolve_branch_segments(
        config_item,
        period_start,
        period_end,
        merge_adjacent=True,
    )

    required_identifiers = tuple(
        dict.fromkeys(
            [
                config_item.billing_ident,
                *(
                    identifier
                    for _, _, segment_identifiers in effective_segments
                    for identifier in segment_identifiers
                ),
            ]
        )
    )
    if not user_context.is_admin and required_identifiers:
        missing_devices = [identifier for identifier in required_identifiers if identifier not in user_context.allowed_devices]
        if missing_devices:
            raise AuthorizationError("Na zvolenou fakturacni vetev nemate opravneni.")

    snapshot_cutoffs = sorted({
        period_start,
        period_end,
        *(segment_start for segment_start, _, _ in effective_segments),
        *(segment_end for _, segment_end, _ in effective_segments),
    })

    with ENGINE_PG.connect() as conn:
        snapshot_cache = {
            cutoff: _load_last_valid_measurements_at_or_before(conn, required_identifiers, cutoff)
            for cutoff in snapshot_cutoffs
        }

    return _build_branch_billing_payload(
        config_item=config_item,
        start_date=min(start_date, end_date),
        end_date=max(start_date, end_date),
        period_start=period_start,
        period_end=period_end,
        effective_segments=effective_segments,
        snapshot_cache=snapshot_cache,
    )


def load_overview_metrics(
    user_context: DashboardUserContext,
    *,
    source_filter: str,
    start_date: date,
    end_date: date,
) -> dict[str, int]:
    require_section_access(user_context, "vodomery")
    source_filter = _normalize_source_filter(source_filter)
    start_dt, end_dt = _build_datetime_range(start_date, end_date)
    measurement_start_utc, measurement_end_utc = local_date_range_to_utc(start_date, end_date)
    expected_zero_idents = set(get_expected_zero_device_set())

    session = get_session_pg()
    try:
        active_model_version = _get_active_model_version(session)
        base_measurements = session.query(Mereni_vodomery).filter(
            Mereni_vodomery.time_utc >= measurement_start_utc,
            Mereni_vodomery.time_utc < measurement_end_utc,
        )
        base_scores = session.query(VodomeryAnomalyScore).filter(
            VodomeryAnomalyScore.model_version == active_model_version,
            VodomeryAnomalyScore.date >= start_dt,
            VodomeryAnomalyScore.date <= end_dt,
        )
        base_events = session.query(VodomeryAnomalyEvent).filter(
            VodomeryAnomalyEvent.model_version == active_model_version,
            VodomeryAnomalyEvent.start_time >= start_dt,
            VodomeryAnomalyEvent.start_time <= end_dt,
            VodomeryAnomalyEvent.duration_minutes > MIN_VISIBLE_EVENT_DURATION_MINUTES,
        )

        if not user_context.is_admin:
            base_measurements = base_measurements.filter(Mereni_vodomery.identifikace.in_(user_context.allowed_devices))
            base_scores = base_scores.filter(VodomeryAnomalyScore.identifikace.in_(user_context.allowed_devices))
            base_events = base_events.filter(VodomeryAnomalyEvent.identifikace.in_(user_context.allowed_devices))

        if source_filter != "VSE":
            base_measurements = base_measurements.filter(Mereni_vodomery.zdroj == source_filter)
            base_scores = base_scores.filter(
                VodomeryAnomalyScore.measurement_id.in_(
                    session.query(Mereni_vodomery.id).filter(Mereni_vodomery.zdroj == source_filter)
                )
            )
            base_events = base_events.filter(
                VodomeryAnomalyEvent.identifikace.in_(
                    session.query(Mereni_vodomery.identifikace)
                    .filter(Mereni_vodomery.zdroj == source_filter)
                    .distinct()
                )
            )

        active_events_count = base_events.filter(VodomeryAnomalyEvent.is_active.is_(True)).count()
        if expected_zero_idents:
            hidden_zero_flow_count = base_events.filter(
                VodomeryAnomalyEvent.is_active.is_(True),
                VodomeryAnomalyEvent.event_type == "ZERO_FLOW",
                VodomeryAnomalyEvent.identifikace.in_(tuple(expected_zero_idents)),
            ).count()
            active_events_count = max(active_events_count - hidden_zero_flow_count, 0)

        device_count = (
            base_measurements.with_entities(func.count(func.distinct(Mereni_vodomery.identifikace))).scalar() or 0
        )

        return {
            "zarizeni": int(device_count),
            "mereni": int(base_measurements.count()),
            "anomalie": int(base_scores.filter(VodomeryAnomalyScore.is_anomaly.is_(True)).count()),
            "aktivni_eventy": int(active_events_count),
        }
    finally:
        session.close()


def load_measurement_series(
    user_context: DashboardUserContext,
    *,
    source_filter: str,
    identifikace: str,
    start_date: date,
    end_date: date,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")
    require_device_access(user_context, identifikace)
    source_filter = _normalize_source_filter(source_filter)
    start_utc, end_utc = local_date_range_to_utc(start_date, end_date)

    session = get_session_pg()
    try:
        query = session.query(
            Mereni_vodomery.date,
            Mereni_vodomery.identifikace,
            Mereni_vodomery.seriove_cislo,
            Mereni_vodomery.zdroj,
            Mereni_vodomery.objem,
            Mereni_vodomery.delta,
            Mereni_vodomery.platne,
            Mereni_vodomery.interval_minutes,
            Mereni_vodomery.day_of_week,
            Mereni_vodomery.slot,
            Mereni_vodomery.synthetic,
            Mereni_vodomery.nocni_odber,
            Mereni_vodomery.gap_detected,
            Mereni_vodomery.reset_detected,
            Mereni_vodomery.source_date,
            Mereni_vodomery.time_utc,
            Mereni_vodomery.time_basis,
            Mereni_vodomery.source_timezone,
            Mereni_vodomery.source_utc_offset_minutes,
            Mereni_vodomery.time_fold,
            Mereni_vodomery.timestamp_position,
        ).filter(
            Mereni_vodomery.identifikace == identifikace,
            Mereni_vodomery.time_utc >= start_utc,
            Mereni_vodomery.time_utc < end_utc,
        )

        if source_filter != "VSE":
            query = query.filter(Mereni_vodomery.zdroj == source_filter)

        rows = query.order_by(Mereni_vodomery.time_utc.asc(), Mereni_vodomery.id.asc()).all()
        return [
            {
                "date": row.date,
                "identifikace": str(row.identifikace),
                "seriove_cislo": str(row.seriove_cislo) if row.seriove_cislo is not None else None,
                "zdroj": str(row.zdroj) if row.zdroj is not None else None,
                "objem": float(row.objem),
                "delta": float(row.delta) if row.delta is not None else None,
                "platne": bool(row.platne),
                "interval_minutes": int(row.interval_minutes),
                "day_of_week": int(row.day_of_week),
                "slot": int(row.slot),
                "synthetic": bool(row.synthetic),
                "nocni_odber": bool(row.nocni_odber),
                "gap_detected": bool(row.gap_detected),
                "reset_detected": bool(row.reset_detected),
                "source_date": row.source_date,
                "time_utc": row.time_utc,
                "time_basis": row.time_basis,
                "source_timezone": row.source_timezone,
                "source_utc_offset_minutes": row.source_utc_offset_minutes,
                "time_fold": row.time_fold,
                "timestamp_position": row.timestamp_position,
            }
            for row in rows
        ]
    finally:
        session.close()


def load_prediction_profiles(
    user_context: DashboardUserContext,
    *,
    identifikace: str,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")
    require_device_access(user_context, identifikace)
    if (start_date is None) != (end_date is None):
        raise ValueError("start_date a end_date musĂ­ bĂ˝t zadĂˇny spoleÄŤnÄ›.")
    if start_date is not None and end_date is not None and start_date > end_date:
        raise ValueError("start_date nesmĂ­ bĂ˝t pozdÄ›ji neĹľ end_date.")

    session = get_session_pg()
    try:
        if start_date is not None and end_date is not None:
            return _load_archived_prediction_profiles(
                session,
                identifikace=identifikace,
                start_date=start_date,
                end_date=end_date,
            )

        return _load_current_prediction_profiles(
            session,
            identifikace=identifikace,
        )
    finally:
        session.close()


def load_prediction_profile_result(
    user_context: DashboardUserContext,
    *,
    identifikace: str,
    start_date: date | None = None,
    end_date: date | None = None,
) -> dict[str, object]:
    rows = load_prediction_profiles(
        user_context,
        identifikace=identifikace,
        start_date=start_date,
        end_date=end_date,
    )
    current_date = prague_now_naive().date()
    range_start_date = start_date or current_date
    range_end_date = end_date or current_date
    range_start = datetime.combine(range_start_date, time.min)
    range_end = datetime.combine(range_end_date + timedelta(days=1), time.min)

    session = get_session_pg()
    try:
        decisions = session.execute(
            text(
                """
                SELECT DISTINCT ON (
                    forecast_period_start,
                    forecast_period_end
                )
                    forecast_period_start,
                    forecast_period_end,
                    fallback_reason
                FROM monitoring.prediction_selected_model_snapshots
                WHERE medium_key = 'vodomery'
                  AND selection_mode = 'active'
                  AND identifier = :identifikace
                  AND forecast_period_start < :range_end
                  AND forecast_period_end > :range_start
                ORDER BY
                    forecast_period_start,
                    forecast_period_end,
                    selection_run_id DESC NULLS LAST,
                    created_at DESC,
                    id DESC
                """
            ),
            {
                "identifikace": identifikace,
                "range_start": range_start,
                "range_end": range_end,
            },
        ).mappings().all()
    finally:
        session.close()

    insufficient_periods = [
        decision
        for decision in decisions
        if str(decision["fallback_reason"]) == "insufficient_history"
    ]
    available_periods = [
        decision
        for decision in decisions
        if str(decision["fallback_reason"]) != "insufficient_history"
    ]
    insufficient_periods = [
        decision
        for decision in insufficient_periods
        if not any(
            available["forecast_period_start"]
            >= decision["forecast_period_start"]
            and available["forecast_period_start"]
            < decision["forecast_period_end"]
            for available in available_periods
        )
    ]
    if available_periods and not rows:
        raise RuntimeError(
            "Available vodomery prediction selection is missing its profile."
        )
    if insufficient_periods and not available_periods:
        return {
            "prediction_available": False,
            "availability_status": "unavailable",
            "availability_reason": "insufficient_history",
            "rows": [],
        }
    if insufficient_periods:
        return {
            "prediction_available": bool(rows),
            "availability_status": "partial",
            "availability_reason": "insufficient_history",
            "rows": rows,
        }
    return {
        "prediction_available": bool(rows),
        "availability_status": "available" if rows else "unavailable",
        "availability_reason": None if rows else "no_selection_snapshot",
        "rows": rows,
    }


def _load_current_prediction_profiles(
    session,
    *,
    identifikace: str,
) -> list[dict[str, object]]:
    current_time = prague_now_naive()
    current_date = current_time.date()
    archived_rows = _load_archived_prediction_profiles(
        session,
        identifikace=identifikace,
        start_date=current_date,
        end_date=current_date,
    )
    valid_rows = [
        row
        for row in archived_rows
        if row.get("valid_from") is not None
        and row.get("valid_to") is not None
        and row["valid_from"] <= current_time < row["valid_to"]
    ]
    if valid_rows:
        latest_valid_from = max(row["valid_from"] for row in valid_rows)
        latest_valid_to = max(
            row["valid_to"]
            for row in valid_rows
            if row["valid_from"] == latest_valid_from
        )
        return [
            row
            for row in valid_rows
            if row["valid_from"] == latest_valid_from
            and row["valid_to"] == latest_valid_to
        ]
    return _load_global_prediction_profiles(
        session,
        identifikace=identifikace,
    )


def _load_global_prediction_profiles(
    session,
    *,
    identifikace: str,
) -> list[dict[str, object]]:
    active_model_version = _get_active_model_version(session)
    rows = (
        session.query(
            VodomeryProfilesAnomaly.interval_minutes,
            VodomeryProfilesAnomaly.day_of_week,
            VodomeryProfilesAnomaly.slot,
            VodomeryProfilesAnomaly.mean,
            VodomeryProfilesAnomaly.median,
            VodomeryProfilesAnomaly.p10,
            VodomeryProfilesAnomaly.p90,
            VodomeryProfilesAnomaly.std,
            VodomeryProfilesAnomaly.sample_size,
            VodomeryProfilesAnomaly.model_version,
        )
        .filter(VodomeryProfilesAnomaly.identifikace == identifikace)
        .filter(VodomeryProfilesAnomaly.model_version == active_model_version)
        .order_by(
            VodomeryProfilesAnomaly.day_of_week.asc(),
            VodomeryProfilesAnomaly.slot.asc(),
        )
        .all()
    )
    return [
        {
            "interval_minutes": int(row.interval_minutes),
            "day_of_week": int(row.day_of_week),
            "slot": int(row.slot),
            "expected_mean": float(row.mean),
            "expected_median": float(row.median),
            "expected_p10": float(row.p10),
            "expected_p90": float(row.p90),
            "expected_std": float(row.std),
            "sample_size": int(row.sample_size),
            "model_version": int(row.model_version),
        }
        for row in rows
    ]


def _load_archived_prediction_profiles(
    session,
    *,
    identifikace: str,
    start_date: date,
    end_date: date,
) -> list[dict[str, object]]:
    range_start = datetime.combine(start_date, time.min)
    range_end = datetime.combine(end_date + timedelta(days=1), time.min)
    rows = session.execute(
        text(
            """
            /* vodomery:archived_prediction_profiles */
            SELECT
                forecast_period_start,
                forecast_period_end,
                archive_source,
                archive_version,
                selection_run_id,
                model_version,
                model_key,
                interval_minutes,
                day_of_week,
                slot,
                expected_mean,
                expected_median,
                expected_p10,
                expected_p90,
                expected_std,
                sample_size,
                created_at,
                id
            FROM monitoring.prediction_profile_snapshots
            WHERE medium_key = 'vodomery'
              AND selection_mode = 'active'
              AND identifier = :identifikace
              AND forecast_period_start < :range_end
              AND forecast_period_end > :range_start
            ORDER BY
                forecast_period_start ASC,
                forecast_period_end ASC,
                archive_version DESC,
                created_at DESC,
                id DESC
            """
        ),
        {
            "identifikace": identifikace,
            "range_start": range_start,
            "range_end": range_end,
        },
    ).mappings().all()

    result: list[dict[str, object]] = []
    seen: set[tuple[object, ...]] = set()
    for row in rows:
        identity = (
            row["forecast_period_start"],
            row["forecast_period_end"],
            int(row["interval_minutes"]),
            int(row["day_of_week"]),
            int(row["slot"]),
        )
        if identity in seen:
            continue
        seen.add(identity)
        result.append(
            {
                "interval_minutes": int(row["interval_minutes"]),
                "day_of_week": int(row["day_of_week"]),
                "slot": int(row["slot"]),
                "expected_mean": float(row["expected_mean"]),
                "expected_median": _optional_float(row["expected_median"]),
                "expected_p10": _optional_float(row["expected_p10"]),
                "expected_p90": _optional_float(row["expected_p90"]),
                "expected_std": _optional_float(row["expected_std"]),
                "sample_size": (
                    int(row["sample_size"]) if row["sample_size"] is not None else None
                ),
                "model_version": int(row["model_version"]),
                "model_key": (
                    str(row["model_key"]) if row["model_key"] is not None else None
                ),
                "valid_from": row["forecast_period_start"],
                "valid_to": row["forecast_period_end"],
                "archive_source": str(row["archive_source"]),
                "selection_run_id": (
                    int(row["selection_run_id"])
                    if row["selection_run_id"] is not None
                    else None
                ),
            }
        )
    return result


def _optional_float(value: object) -> float | None:
    return float(value) if value is not None else None


def load_recent_anomalies(
    user_context: DashboardUserContext,
    *,
    source_filter: str,
    identifikace: str | None,
    start_date: date,
    end_date: date,
    limit: int = 50,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")
    source_filter = _normalize_source_filter(source_filter)
    start_dt, end_dt = _build_datetime_range(start_date, end_date)
    if identifikace:
        require_device_access(user_context, identifikace)

    session = get_session_pg()
    try:
        active_model_version = _get_active_model_version(session)
        query = (
            session.query(
                VodomeryAnomalyScore.date,
                VodomeryAnomalyScore.identifikace,
                VodomeryAnomalyScore.actual_value,
                VodomeryAnomalyScore.expected_mean,
                VodomeryAnomalyScore.z_score,
                VodomeryAnomalyScore.severity,
                VodomeryAnomalyScore.is_anomaly,
            )
            .filter(VodomeryAnomalyScore.model_version == active_model_version)
            .filter(VodomeryAnomalyScore.is_anomaly.is_(True))
            .filter(VodomeryAnomalyScore.date >= start_dt, VodomeryAnomalyScore.date <= end_dt)
        )

        if not user_context.is_admin:
            query = query.filter(VodomeryAnomalyScore.identifikace.in_(user_context.allowed_devices))
        if identifikace:
            query = query.filter(VodomeryAnomalyScore.identifikace == identifikace)
        elif source_filter != "VSE":
            query = query.filter(VodomeryAnomalyScore.identifikace.in_(_source_ident_subquery(session, source_filter)))

        rows = query.order_by(VodomeryAnomalyScore.date.desc()).limit(limit).all()
        return [
            {
                "date": row.date,
                "identifikace": str(row.identifikace),
                "actual_value": float(row.actual_value),
                "expected_mean": float(row.expected_mean),
                "z_score": float(row.z_score),
                "severity": str(row.severity) if row.severity is not None else None,
                "is_anomaly": bool(row.is_anomaly),
            }
            for row in rows
        ]
    finally:
        session.close()


def load_all_open_events(
    user_context: DashboardUserContext,
    *,
    limit: int = 500,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")

    session = get_session_pg()
    try:
        active_model_version = _get_active_model_version(session)
        expected_zero_idents = get_expected_zero_device_set(session=session)
        query = session.query(
            VodomeryAnomalyEvent.identifikace,
            VodomeryAnomalyEvent.event_type,
            VodomeryAnomalyEvent.start_time,
            VodomeryAnomalyEvent.end_time,
            VodomeryAnomalyEvent.duration_minutes,
            VodomeryAnomalyEvent.max_z_score,
            VodomeryAnomalyEvent.avg_z_score,
            VodomeryAnomalyEvent.severity,
        ).filter(
            VodomeryAnomalyEvent.model_version == active_model_version,
            VodomeryAnomalyEvent.end_time.is_(None),
        )
        query = query.filter(VodomeryAnomalyEvent.duration_minutes > MIN_VISIBLE_EVENT_DURATION_MINUTES)
        query = _apply_expected_zero_event_filter(query, expected_zero_idents)

        if not user_context.is_admin:
            query = query.filter(VodomeryAnomalyEvent.identifikace.in_(user_context.allowed_devices))

        rows = query.order_by(
            VodomeryAnomalyEvent.severity.asc(),
            VodomeryAnomalyEvent.duration_minutes.desc(),
            VodomeryAnomalyEvent.start_time.desc(),
        ).limit(limit).all()
        return [
            {
                "identifikace": str(row.identifikace),
                "event_type": str(row.event_type),
                "start_time": row.start_time,
                "end_time": row.end_time,
                "duration_minutes": int(row.duration_minutes),
                "max_z_score": float(row.max_z_score),
                "avg_z_score": float(row.avg_z_score),
                "severity": str(row.severity),
            }
            for row in rows
        ]
    finally:
        session.close()


def load_recent_resolved_events(
    user_context: DashboardUserContext,
    *,
    days: int = 7,
    limit: int = 500,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")
    resolved_since = utc_now_naive() - timedelta(days=days)

    session = get_session_pg()
    try:
        active_model_version = _get_active_model_version(session)
        expected_zero_idents = get_expected_zero_device_set(session=session)
        query = session.query(
            VodomeryAnomalyEvent.identifikace,
            VodomeryAnomalyEvent.event_type,
            VodomeryAnomalyEvent.start_time,
            VodomeryAnomalyEvent.end_time,
            VodomeryAnomalyEvent.duration_minutes,
            VodomeryAnomalyEvent.max_z_score,
            VodomeryAnomalyEvent.avg_z_score,
            VodomeryAnomalyEvent.severity,
        ).filter(
            VodomeryAnomalyEvent.model_version == active_model_version,
            VodomeryAnomalyEvent.resolved.is_(True),
            VodomeryAnomalyEvent.end_time.is_not(None),
            VodomeryAnomalyEvent.end_time >= resolved_since,
            VodomeryAnomalyEvent.duration_minutes > MIN_VISIBLE_EVENT_DURATION_MINUTES,
        )
        query = _apply_expected_zero_event_filter(query, expected_zero_idents)

        if not user_context.is_admin:
            query = query.filter(VodomeryAnomalyEvent.identifikace.in_(user_context.allowed_devices))

        rows = query.order_by(
            VodomeryAnomalyEvent.end_time.desc(),
            VodomeryAnomalyEvent.duration_minutes.desc(),
        ).limit(limit).all()
        return [
            {
                "identifikace": str(row.identifikace),
                "event_type": str(row.event_type),
                "start_time": row.start_time,
                "end_time": row.end_time,
                "duration_minutes": int(row.duration_minutes),
                "max_z_score": float(row.max_z_score),
                "avg_z_score": float(row.avg_z_score),
                "severity": str(row.severity),
            }
            for row in rows
        ]
    finally:
        session.close()


def load_event_history(
    user_context: DashboardUserContext,
    *,
    identifikace: str,
    limit: int = 20,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")
    require_device_access(user_context, identifikace)

    session = get_session_pg()
    try:
        active_model_version = _get_active_model_version(session)
        expected_zero_idents = get_expected_zero_device_set(session=session)
        rows = (
            _apply_expected_zero_event_filter(
                session.query(
                    VodomeryAnomalyEvent.event_type,
                    VodomeryAnomalyEvent.start_time,
                    VodomeryAnomalyEvent.end_time,
                    VodomeryAnomalyEvent.duration_minutes,
                    VodomeryAnomalyEvent.max_z_score,
                    VodomeryAnomalyEvent.avg_z_score,
                    VodomeryAnomalyEvent.severity,
                    VodomeryAnomalyEvent.is_active,
                    VodomeryAnomalyEvent.resolved,
                )
                .filter(
                    VodomeryAnomalyEvent.identifikace == identifikace,
                    VodomeryAnomalyEvent.model_version == active_model_version,
                )
                .filter(VodomeryAnomalyEvent.duration_minutes > MIN_VISIBLE_EVENT_DURATION_MINUTES),
                expected_zero_idents,
            )
            .order_by(VodomeryAnomalyEvent.start_time.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "event_type": str(row.event_type),
                "start_time": row.start_time,
                "end_time": row.end_time,
                "duration_minutes": int(row.duration_minutes),
                "max_z_score": float(row.max_z_score),
                "avg_z_score": float(row.avg_z_score),
                "severity": str(row.severity),
                "is_active": bool(row.is_active),
                "resolved": bool(row.resolved),
            }
            for row in rows
        ]
    finally:
        session.close()


def load_device_detail(
    user_context: DashboardUserContext,
    *,
    identifikace: str,
) -> dict[str, object] | None:
    require_section_access(user_context, "vodomery")
    require_device_access(user_context, identifikace)

    session_ms = get_session_ms()
    try:
        device = (
            session_ms.query(Vodomer_areal_Zarizeni)
            .filter(Vodomer_areal_Zarizeni.identifikace == identifikace)
            .one_or_none()
        )
        if device is not None:
            return _serialize_device_detail(device)
    finally:
        session_ms.close()
    return None


def _serialize_device_detail(device: Vodomer_areal_Zarizeni) -> dict[str, object]:
    return {
        "identifikace": str(device.identifikace),
        "seriove_cislo": str(device.seriove_cislo) if device.seriove_cislo is not None else None,
        "mbus": str(device.MBUS) if device.MBUS is not None else None,
        "objekt": str(device.objekt) if device.objekt is not None else None,
        "patro": str(device.patro) if device.patro is not None else None,
        "mistnost": str(device.mistnost) if device.mistnost is not None else None,
        "umisteni": str(device.umisteni) if device.umisteni is not None else None,
        "napaji": str(device.napaji) if device.napaji is not None else None,
        "koncovy_odberatel": str(device.koncovy_odberatel) if device.koncovy_odberatel is not None else None,
        "platnost_cejchu": device.platnost_cejchu,
        "poznamka": str(device.poznamka_vodomery) if device.poznamka_vodomery is not None else None,
        "foto": str(device.foto) if device.foto is not None else None,
    }


def load_branch_day_overview(
    user_context: DashboardUserContext,
    *,
    target_date: date,
    check_report_states: bool = False,
) -> list[dict[str, object]]:
    require_section_access(user_context, "vodomery")

    day_start = datetime.combine(target_date, time.min)
    day_end = day_start + timedelta(days=1)
    day_start_utc, day_end_utc = local_datetime_range_to_utc(day_start, day_end)
    allowed_set = set(user_context.allowed_devices)

    measurement_statement = text(
        """
        SELECT
            time_utc AT TIME ZONE 'Europe/Prague' AS date,
            identifikace,
            objem,
            delta,
            platne,
            reset_detected,
            interval_minutes
        FROM monitoring."Mereni_vodomery_vse"
        WHERE identifikace IN :identifiers
          AND time_utc >= :day_start_utc
          AND time_utc < :day_end_utc
        ORDER BY identifikace ASC, time_utc ASC
        """
    ).bindparams(bindparam("identifiers", expanding=True))
    with ENGINE_PG.connect() as conn:
        branch_payloads: list[dict[str, object]] = []
        branch_history_rows = _load_branch_history_membership_rows(
            conn,
            branch_keys=(config_item.key for config_item in BRANCH_DASHBOARD_CONFIGS),
            start_dt=day_start,
            end_dt=day_end,
        )
        branch_reconnection_notes = _build_branch_reconnection_notes(
            branch_history_rows,
            branch_titles_by_key={config_item.key: config_item.title for config_item in BRANCH_DASHBOARD_CONFIGS},
            start_dt=day_start,
            end_dt=day_end,
        )

        for config_item in BRANCH_DASHBOARD_CONFIGS:
            branch_history_boundaries = tuple(
                boundary
                for row in branch_history_rows
                for boundary in (row.valid_from, row.valid_to_exclusive)
                if row.branch_key == config_item.key and boundary is not None and day_start < boundary < day_end
            )
            atomic_segments = _build_atomic_time_segments(
                day_start,
                day_end,
                additional_boundaries=branch_history_boundaries,
            )
            effective_segments = _resolve_branch_segments_from_history(
                config_item.key,
                branch_history_rows,
                day_start,
                day_end,
                additional_boundaries=(
                    boundary
                    for segment in atomic_segments
                    for boundary in segment
                ),
                merge_adjacent=False,
            )
            segment_membership = {
                (segment_start, segment_end): tuple(segment_identifiers)
                for segment_start, segment_end, segment_identifiers in effective_segments
            }
            active_devices = tuple(
                dict.fromkeys(
                    identifier
                    for _, _, segment_identifiers in effective_segments
                    for identifier in segment_identifiers
                )
            )

            comparison_meter_ident = config_item.comparison_meter_ident
            comparison_meter_idents = (comparison_meter_ident,) if comparison_meter_ident else ()
            required_devices = set(active_devices) | {config_item.billing_ident} | set(comparison_meter_idents)
            if not user_context.is_admin and not required_devices.issubset(allowed_set):
                continue

            overview_devices = () if check_report_states else active_devices
            measurement_identifiers = tuple(dict.fromkeys((*overview_devices, config_item.billing_ident, *comparison_meter_idents)))
            measurement_rows = (
                conn.execute(
                    measurement_statement,
                    {
                        "identifiers": list(measurement_identifiers),
                        "day_start_utc": day_start_utc,
                        "day_end_utc": day_end_utc,
                    },
                ).all()
                if measurement_identifiers
                else []
            )

            measurements_df = _prepare_branch_measurements(
                pd.DataFrame(
                    measurement_rows,
                    columns=[
                        "date",
                        "identifikace",
                        "objem",
                        "delta",
                        "platne",
                        "reset_detected",
                        "interval_minutes",
                    ],
                )
            )
            active_measurements_df = (
                measurements_df.loc[measurements_df["identifikace"].isin(active_devices)].copy()
                if not measurements_df.empty
                else pd.DataFrame()
            )
            report_checks = {}
            if check_report_states and active_devices:
                report_rows = conn.execute(REPORT_READINGS, {
                    "identifiers": list(active_devices),
                    "context_start": day_start_utc - timedelta(hours=25),
                    "day_end": day_end_utc,
                    "context_end": day_end_utc + timedelta(days=1),
                })
                frame = pd.DataFrame(report_rows.all(), columns=report_rows.keys())
                if not frame.empty:
                    frame["date"] = pd.to_datetime(frame["date"], utc=True)
                active_measurements_df, report_checks = check_report_readings(
                    _prepare_branch_measurements(frame), effective_segments, day_start_utc, day_end_utc,
                )
            last_actual_timestamp = None if active_measurements_df.empty else pd.to_datetime(active_measurements_df["date"]).max()
            billing_measurements_df = (
                measurements_df.loc[measurements_df["identifikace"] == config_item.billing_ident].copy()
                if not measurements_df.empty
                else pd.DataFrame()
            )
            last_billing_timestamp = (
                None if billing_measurements_df.empty else pd.to_datetime(billing_measurements_df["date"]).max()
            )
            comparison_measurements_df = (
                measurements_df.loc[measurements_df["identifikace"] == comparison_meter_ident].copy()
                if comparison_meter_ident is not None and not measurements_df.empty
                else pd.DataFrame()
            )
            last_comparison_timestamp = (
                None if comparison_measurements_df.empty else pd.to_datetime(comparison_measurements_df["date"]).max()
            )

            device_state_lookup: dict[str, tuple[float | None, float | None]] = {}
            billing_start_value: float | None = None
            billing_end_value: float | None = None
            if not measurements_df.empty:
                state_measurements_df = measurements_df.loc[
                    measurements_df["identifikace"].isin(tuple(dict.fromkeys(active_devices + (config_item.billing_ident,))))
                ].copy()
                if not state_measurements_df.empty:
                    state_measurements_df["objem"] = pd.to_numeric(
                        state_measurements_df["objem"],
                        errors="coerce",
                    )
                    if "platne" in state_measurements_df.columns:
                        state_measurements_df = state_measurements_df.loc[
                            state_measurements_df["platne"].fillna(True)
                        ].copy()
                    if "reset_detected" in state_measurements_df.columns:
                        state_measurements_df = state_measurements_df.loc[
                            ~state_measurements_df["reset_detected"].fillna(False)
                        ].copy()
                    state_measurements_df = state_measurements_df.dropna(
                        subset=["date", "identifikace", "objem"]
                    )
                    if not state_measurements_df.empty:
                        state_measurements_df = state_measurements_df.sort_values(
                            ["identifikace", "date"],
                            ascending=[True, True],
                        )
                        for identifier, state_group in state_measurements_df.groupby(
                            "identifikace",
                            sort=False,
                        ):
                            start_value = round(float(state_group["objem"].iloc[0]), 3)
                            end_value = round(float(state_group["objem"].iloc[-1]), 3)
                            identifier_key = str(identifier)
                            if identifier_key == config_item.billing_ident:
                                billing_start_value = start_value
                                billing_end_value = end_value
                            else:
                                device_state_lookup[identifier_key] = (start_value, end_value)

            allocated_actual_df = _allocate_interval_values_to_segments(
                active_measurements_df,
                segments=atomic_segments,
                value_column="spotreba",
                use_report_utc=check_report_states,
            )
            if not allocated_actual_df.empty:
                allocated_actual_df = allocated_actual_df.loc[
                    allocated_actual_df.apply(
                        lambda row: row["identifikace"]
                        in segment_membership.get((row["segment_start"], row["segment_end"]), ()),
                        axis=1,
                    )
                ].copy()
            actual_bucket_lookup = _sum_allocated_by_identifier_bucket(
                allocated_actual_df,
                value_column="spotreba",
                preserve_total=check_report_states,
            )

            allocated_billing_df = _allocate_interval_values_to_segments(
                billing_measurements_df,
                segments=atomic_segments,
                value_column="spotreba",
            )
            billing_bucket_lookup = _sum_allocated_by_bucket(
                allocated_billing_df,
                value_column="spotreba",
            )
            billing_bucket_keys = _allocated_bucket_keys(allocated_billing_df)

            allocated_comparison_df = _allocate_interval_values_to_segments(
                comparison_measurements_df,
                segments=atomic_segments,
                value_column="spotreba",
            )
            comparison_bucket_lookup = _sum_allocated_by_bucket(
                allocated_comparison_df,
                value_column="spotreba",
            )
            comparison_bucket_keys = _allocated_bucket_keys(allocated_comparison_df)

            prediction_rows = _load_branch_archived_prediction_rows(
                conn,
                identifiers=active_devices,
                day_start=day_start,
                day_end=day_end,
            )
            unavailable_prediction_identifiers = (
                _load_branch_unavailable_prediction_identifiers(
                    conn,
                    identifiers=active_devices,
                    day_start=day_start,
                    day_end=day_end,
                )
            )

            prediction_df = pd.DataFrame(
                prediction_rows,
                columns=[
                    "identifikace",
                    "interval_minutes",
                    "day_of_week",
                    "slot",
                    "expected_mean",
                    "model_version",
                ],
            )
            prediction_bucket_lookup: dict[tuple[str, pd.Timestamp], float] = {}
            prediction_bucket_keys: set[tuple[str, pd.Timestamp]] = set()
            prediction_segment_keys: set[tuple[str, datetime, datetime]] = set()
            if not prediction_df.empty:
                prediction_df = prediction_df.loc[prediction_df["day_of_week"] == target_date.weekday()].copy()
                if not prediction_df.empty:
                    prediction_df["interval_minutes"] = pd.to_numeric(prediction_df["interval_minutes"], errors="coerce")
                    prediction_df["slot"] = pd.to_numeric(prediction_df["slot"], errors="coerce")
                    prediction_df["expected_mean"] = pd.to_numeric(prediction_df["expected_mean"], errors="coerce")
                    prediction_df = prediction_df.dropna(subset=["interval_minutes", "slot", "expected_mean"])
                    if not prediction_df.empty:
                        prediction_df["date"] = pd.Timestamp(day_start) + pd.to_timedelta(
                            (prediction_df["slot"] + 1) * prediction_df["interval_minutes"],
                            unit="m",
                        )
                        allocated_prediction_df = _allocate_interval_values_to_segments(
                            prediction_df,
                            segments=atomic_segments,
                            value_column="expected_mean",
                        )
                        if not allocated_prediction_df.empty:
                            allocated_prediction_df = allocated_prediction_df.loc[
                                allocated_prediction_df.apply(
                                    lambda row: row["identifikace"]
                                    in segment_membership.get(
                                        (row["segment_start"], row["segment_end"]),
                                        (),
                                    ),
                                    axis=1,
                                )
                            ].copy()
                            prediction_segment_keys = {
                                (
                                    str(row.identifikace),
                                    row.segment_start,
                                    row.segment_end,
                                )
                                for row in allocated_prediction_df.itertuples(index=False)
                            }
                        prediction_bucket_lookup = _sum_allocated_by_identifier_bucket(
                            allocated_prediction_df,
                            value_column="expected_mean",
                        )
                        prediction_bucket_keys = _allocated_identifier_bucket_keys(
                            allocated_prediction_df
                        )

            display_slots: list[tuple[pd.Timestamp, tuple[str, ...]]] = []
            for slot_start in pd.date_range(
                start=day_start,
                periods=24 * 60 // BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES,
                freq=f"{BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES}min",
            ):
                active_slot_devices = tuple(
                    dict.fromkeys(
                        identifier
                        for segment_start, segment_end in atomic_segments
                        if slot_start.to_pydatetime() <= segment_start < slot_start.to_pydatetime()
                        + timedelta(minutes=BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES)
                        for identifier in segment_membership.get((segment_start, segment_end), ())
                    )
                )
                display_slots.append((slot_start, active_slot_devices))

            for segment_start, segment_end in atomic_segments:
                for identifier in segment_membership.get((segment_start, segment_end), ()):
                    if identifier in unavailable_prediction_identifiers:
                        continue
                    if (identifier, segment_start, segment_end) not in prediction_segment_keys:
                        unavailable_prediction_identifiers.add(identifier)

            display_interval_rows: list[dict[str, object]] = []
            device_actual_totals = {identifier: 0.0 for identifier in active_devices}
            device_expected_totals: dict[str, float | None] = {
                identifier: (
                    None
                    if identifier in unavailable_prediction_identifiers
                    else 0.0
                )
                for identifier in active_devices
            }
            device_display_interval_rows: list[dict[str, object]] = []
            last_actual_bucket = (
                _floor_to_interval(
                    pd.Timestamp(last_actual_timestamp),
                    interval_minutes=BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES,
                )
                if last_actual_timestamp is not None
                else None
            )
            for display_slot_start, active_display_slot_devices in display_slots:
                actual_values_by_device = {
                    identifier: round(float(actual_bucket_lookup.get((identifier, display_slot_start), 0.0)), 3)
                    for identifier in active_display_slot_devices
                }
                predicted_values_by_device = {
                    identifier: (
                        None
                        if identifier in unavailable_prediction_identifiers
                        else (
                            0.0
                            if (identifier, display_slot_start) not in prediction_bucket_keys
                            else round(
                                float(
                                    prediction_bucket_lookup.get(
                                        (identifier, display_slot_start),
                                        0.0,
                                    )
                                ),
                                3,
                            )
                        )
                    )
                    for identifier in active_display_slot_devices
                }
                actual_sum = round(sum(actual_values_by_device.values()), 3)
                predicted_sum = (
                    None
                    if any(
                        value is None
                        for value in predicted_values_by_device.values()
                    )
                    else round(
                        sum(
                            float(value)
                            for value in predicted_values_by_device.values()
                        ),
                        3,
                    )
                )
                for identifier, actual_value in actual_values_by_device.items():
                    device_actual_totals[identifier] = round(device_actual_totals.get(identifier, 0.0) + actual_value, 3)
                if last_actual_bucket is not None and display_slot_start <= last_actual_bucket:
                    for identifier, expected_value in predicted_values_by_device.items():
                        if expected_value is None:
                            continue
                        device_expected_totals[identifier] = round(
                            float(device_expected_totals.get(identifier) or 0.0)
                            + expected_value,
                            3,
                        )
                for identifier in active_devices:
                    device_display_interval_rows.append(
                        {
                            "date": display_slot_start.to_pydatetime(),
                            "identifikace": identifier,
                            "spotreba": actual_values_by_device.get(identifier, 0.0),
                        }
                    )
                display_interval_rows.append(
                    {
                        "date": display_slot_start.to_pydatetime(),
                        "spotreba": actual_sum,
                        "ocekavana_spotreba": predicted_sum,
                    }
                )

            display_interval_df = pd.DataFrame(display_interval_rows)
            display_interval_df["fakturacni_spotreba"] = [
                (
                    round(billing_bucket_lookup.get(pd.Timestamp(row_date), 0.0), 3)
                    if pd.Timestamp(row_date) in billing_bucket_keys
                    else pd.NA
                )
                for row_date in display_interval_df["date"]
            ]
            display_interval_df["srovnavaci_vodomer"] = comparison_meter_ident
            display_interval_df["srovnavaci_spotreba"] = [
                (
                    round(comparison_bucket_lookup.get(pd.Timestamp(row_date), 0.0), 3)
                    if comparison_meter_ident is not None
                    and pd.Timestamp(row_date) in comparison_bucket_keys
                    else pd.NA
                )
                for row_date in display_interval_df["date"]
            ]
            display_interval_df["kumulovana_spotreba"] = display_interval_df["spotreba"].cumsum().round(3)
            display_interval_df["fakturacni_kumulovana_spotreba"] = (
                pd.to_numeric(display_interval_df["fakturacni_spotreba"], errors="coerce")
                .cumsum()
                .round(3)
            )
            display_interval_df["srovnavaci_kumulovana_spotreba"] = (
                pd.to_numeric(display_interval_df["srovnavaci_spotreba"], errors="coerce")
                .cumsum()
                .round(3)
            )
            display_interval_df["ocekavana_kumulovana_spotreba"] = (
                pd.to_numeric(
                    display_interval_df["ocekavana_spotreba"],
                    errors="coerce",
                )
                .cumsum()
                .round(3)
            )
            display_interval_df["kumulovana_spotreba_graf"] = display_interval_df["kumulovana_spotreba"]
            display_interval_df["fakturacni_kumulovana_spotreba_graf"] = display_interval_df[
                "fakturacni_kumulovana_spotreba"
            ]
            display_interval_df["srovnavaci_kumulovana_spotreba_graf"] = display_interval_df[
                "srovnavaci_kumulovana_spotreba"
            ]
            display_interval_df["navazna_predikce"] = pd.NA
            display_interval_df["denni_limit"] = config_item.daily_limit
            if last_actual_timestamp is not None:
                last_actual_bucket = _floor_to_interval(
                    pd.Timestamp(last_actual_timestamp),
                    interval_minutes=BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES,
                )
                display_interval_df.loc[
                    display_interval_df["date"] > last_actual_bucket.to_pydatetime(),
                    "kumulovana_spotreba_graf",
                ] = pd.NA
                actual_mask = display_interval_df["date"] <= last_actual_bucket.to_pydatetime()
                if actual_mask.any() and not unavailable_prediction_identifiers:
                    last_actual_cumulative = float(
                        display_interval_df.loc[actual_mask, "kumulovana_spotreba"].iloc[-1]
                    )
                    future_prediction = (
                        display_interval_df.loc[~actual_mask, "ocekavana_spotreba"]
                        .fillna(0)
                        .cumsum()
                        .add(last_actual_cumulative)
                        .round(3)
                    )
                    display_interval_df.loc[actual_mask, "navazna_predikce"] = pd.NA
                    display_interval_df.loc[
                        display_interval_df["date"] == last_actual_bucket.to_pydatetime(),
                        "navazna_predikce",
                    ] = last_actual_cumulative
                    display_interval_df.loc[~actual_mask, "navazna_predikce"] = future_prediction.values
            else:
                display_interval_df["kumulovana_spotreba_graf"] = pd.NA
                display_interval_df["navazna_predikce"] = pd.NA
            if last_billing_timestamp is None:
                display_interval_df["fakturacni_kumulovana_spotreba_graf"] = pd.NA
            elif target_date >= prague_now_naive().date():
                last_billing_bucket = _floor_to_interval(
                    pd.Timestamp(last_billing_timestamp),
                    interval_minutes=BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES,
                )
                display_interval_df.loc[
                    display_interval_df["date"] >= last_billing_bucket.to_pydatetime(),
                    "fakturacni_kumulovana_spotreba_graf",
                ] = pd.NA
            if last_comparison_timestamp is not None:
                last_comparison_bucket = _floor_to_interval(
                    pd.Timestamp(last_comparison_timestamp),
                    interval_minutes=BRANCH_OVERVIEW_DISPLAY_INTERVAL_MINUTES,
                )
                display_interval_df.loc[
                    display_interval_df["date"] > last_comparison_bucket.to_pydatetime(),
                    "srovnavaci_kumulovana_spotreba_graf",
                ] = pd.NA
            else:
                display_interval_df["srovnavaci_kumulovana_spotreba_graf"] = pd.NA

            actual_total = (
                round(float(display_interval_df["spotreba"].sum()), 3)
                if not display_interval_df.empty
                else 0.0
            )
            expected_total = (
                None
                if unavailable_prediction_identifiers
                else (
                    round(float(display_interval_df["ocekavana_spotreba"].sum()), 3)
                    if not display_interval_df.empty
                    else 0.0
                )
            )
            expected_end_of_day = expected_total
            if (
                expected_total is not None
                and display_interval_df["navazna_predikce"].notna().any()
            ):
                expected_end_of_day = round(
                    float(
                        pd.to_numeric(display_interval_df["navazna_predikce"], errors="coerce")
                        .dropna()
                        .iloc[-1]
                    ),
                    3,
                )

            state_fields = {
                identifier: {"start_value": start, "end_value": end}
                for identifier, (start, end) in device_state_lookup.items()
            }
            missing_states = {"start_value": None, "end_value": None}
            if check_report_states:
                state_fields = report_checks
                missing_states.update(state_delta=None, check_note="")
            device_consumption_df = pd.DataFrame(
                (
                    {
                        "identifikace": identifier,
                        **state_fields.get(identifier, missing_states),
                        "spotreba": round(float(device_actual_totals.get(identifier, 0.0)), 3),
                        "ocekavana_spotreba": (
                            None
                            if device_expected_totals.get(identifier) is None
                            else round(
                                float(device_expected_totals[identifier]),
                                3,
                            )
                        ),
                        "odchylka_od_ocekavani_procent": calculate_percentage_deviation(
                            device_actual_totals.get(identifier, 0.0),
                            device_expected_totals.get(identifier),
                        ),
                        "branch_reconnection_note": branch_reconnection_notes.get((config_item.key, identifier)),
                    }
                    for identifier in active_devices
                )
            )
            device_display_interval_df = pd.DataFrame(device_display_interval_rows)
            if not device_consumption_df.empty:
                device_consumption_df["podil_procent"] = (
                    device_consumption_df["spotreba"] / actual_total * 100 if actual_total > 0 else 0.0
                )
                device_consumption_df["podil_procent"] = pd.to_numeric(
                    device_consumption_df["podil_procent"],
                    errors="coerce",
                ).fillna(0.0).round(1)
                device_consumption_df = device_consumption_df.sort_values(
                    ["spotreba", "identifikace"],
                    ascending=[False, True],
                ).reset_index(drop=True)

            remaining_to_limit = None
            expected_vs_limit = None
            if config_item.daily_limit is not None and expected_total is not None:
                remaining_to_limit = round(float(config_item.daily_limit) - expected_total, 3)
                expected_vs_limit = round(float(expected_end_of_day) - float(config_item.daily_limit), 3)

            branch_payloads.append(
                {
                    "key": config_item.key,
                    "title": config_item.title,
                    "billing_ident": config_item.billing_ident,
                    "daily_limit": config_item.daily_limit,
                    "active_devices": list(active_devices),
                    "hourly_rows": _serialize_dataframe_rows(display_interval_df),
                    "billing_start_value": billing_start_value,
                    "billing_end_value": billing_end_value,
                    "last_actual_timestamp": last_actual_timestamp.to_pydatetime() if last_actual_timestamp is not None else None,
                    "last_billing_timestamp": last_billing_timestamp.to_pydatetime() if last_billing_timestamp is not None else None,
                    "last_comparison_timestamp": last_comparison_timestamp.to_pydatetime() if last_comparison_timestamp is not None else None,
                    "actual_total": actual_total,
                    "device_consumption_rows": _serialize_dataframe_rows(device_consumption_df),
                    "device_hourly_rows": _serialize_dataframe_rows(device_display_interval_df),
                    "expected_total": expected_total,
                    "expected_end_of_day": expected_end_of_day,
                    "expected_vs_limit": expected_vs_limit,
                    "remaining_to_limit": remaining_to_limit,
                }
            )

    return branch_payloads


def build_branch_limit_projection_alerts(
    branch_payloads: Iterable[dict[str, object]],
    *,
    target_date: date,
) -> list[BranchLimitProjectionAlert]:
    alerts: list[BranchLimitProjectionAlert] = []
    for branch in branch_payloads:
        daily_limit = _to_rounded_float(branch.get("daily_limit"))
        expected_end_of_day = _to_rounded_float(branch.get("expected_end_of_day"))
        expected_vs_limit = _to_rounded_float(branch.get("expected_vs_limit"))
        if daily_limit is None or expected_end_of_day is None or expected_vs_limit is None:
            continue
        if expected_vs_limit <= 0:
            continue

        last_actual_timestamp = branch.get("last_actual_timestamp")
        if isinstance(last_actual_timestamp, pd.Timestamp):
            last_actual_timestamp = last_actual_timestamp.to_pydatetime()
        elif last_actual_timestamp is not None and not isinstance(last_actual_timestamp, datetime):
            last_actual_timestamp = pd.to_datetime(last_actual_timestamp, errors="coerce")
            last_actual_timestamp = (
                last_actual_timestamp.to_pydatetime()
                if not pd.isna(last_actual_timestamp)
                else None
            )

        alerts.append(
            BranchLimitProjectionAlert(
                key=str(branch["key"]),
                title=str(branch["title"]),
                billing_ident=str(branch["billing_ident"]),
                target_date=target_date,
                daily_limit=daily_limit,
                expected_end_of_day=expected_end_of_day,
                expected_vs_limit=expected_vs_limit,
                actual_total=_to_rounded_float(branch.get("actual_total")) or 0.0,
                last_actual_timestamp=last_actual_timestamp,
            )
        )
    return alerts


def load_branch_limit_projection_alerts(
    *,
    target_date: date,
) -> list[BranchLimitProjectionAlert]:
    scheduler_context = DashboardUserContext(
        username="scheduler",
        email=None,
        is_admin=True,
        is_active=True,
        allowed_sections=(),
        allowed_pages=(),
        allowed_devices=(),
        last_login_at=None,
        token_version=0,
    )
    return build_branch_limit_projection_alerts(
        load_branch_day_overview(
            scheduler_context,
            target_date=target_date,
        ),
        target_date=target_date,
    )


def _load_branch_archived_prediction_rows(
    connection,
    *,
    identifiers: tuple[str, ...],
    day_start: datetime,
    day_end: datetime,
) -> list[object]:
    if not identifiers:
        return []

    statement = text(
        """
        /* vodomery:branch_archived_prediction_profiles */
        SELECT DISTINCT ON (
            identifier,
            interval_minutes,
            day_of_week,
            slot
        )
            identifier AS identifikace,
            interval_minutes,
            day_of_week,
            slot,
            expected_mean,
            model_version
        FROM monitoring.prediction_profile_snapshots
        WHERE medium_key = 'vodomery'
          AND selection_mode = 'active'
          AND identifier IN :identifiers
          AND forecast_period_start < :day_end
          AND forecast_period_end > :day_start
        ORDER BY
            identifier,
            interval_minutes,
            day_of_week,
            slot,
            archive_version DESC,
            created_at DESC,
            id DESC
        """
    ).bindparams(bindparam("identifiers", expanding=True))
    return list(
        connection.execute(
            statement,
            {
                "identifiers": list(identifiers),
                "day_start": day_start,
                "day_end": day_end,
            },
        ).all()
    )


def _load_branch_unavailable_prediction_identifiers(
    connection,
    *,
    identifiers: tuple[str, ...],
    day_start: datetime,
    day_end: datetime,
) -> set[str]:
    if not identifiers:
        return set()
    statement = text(
        """
        SELECT DISTINCT ON (identifier) identifier, fallback_reason
        FROM monitoring.prediction_selected_model_snapshots
        WHERE medium_key = 'vodomery'
          AND selection_mode = 'active'
          AND identifier IN :identifiers
          AND forecast_period_start < :day_end
          AND forecast_period_end > :day_start
        ORDER BY
            identifier,
            forecast_period_start DESC,
            selection_run_id DESC NULLS LAST,
            created_at DESC,
            id DESC
        """
    ).bindparams(bindparam("identifiers", expanding=True))
    rows = connection.execute(
        statement,
        {
            "identifiers": list(identifiers),
            "day_start": day_start,
            "day_end": day_end,
        },
    ).all()
    return {
        str(row[0])
        for row in rows
        if str(row[1]) == "insufficient_history"
    }
