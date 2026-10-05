from __future__ import annotations

import datetime
from pathlib import Path
import sys
from collections.abc import Iterable

import pandas as pd
import streamlit as st

from app.time_utils import prague_today

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from moduly.apps.dashboard.api_client import (
    DashboardApiError,
    get_vodomery_billing_options as api_get_vodomery_billing_options,
    get_vodomery_billing_period as api_get_vodomery_billing_period,
    get_vodomery_branch_day_overview as api_get_vodomery_branch_day_overview,
    get_vodomery_device_detail as api_get_vodomery_device_detail,
    get_vodomery_devices as api_get_vodomery_devices,
    get_vodomery_event_history as api_get_vodomery_event_history,
    get_vodomery_measurement_series as api_get_vodomery_measurement_series,
    get_vodomery_open_events as api_get_vodomery_open_events,
    get_vodomery_overview_metrics as api_get_vodomery_overview_metrics,
    get_vodomery_prediction_profiles as api_get_vodomery_prediction_profiles,
    get_vodomery_recent_anomalies as api_get_vodomery_recent_anomalies,
    get_vodomery_resolved_events as api_get_vodomery_resolved_events,
)
from moduly.apps.dashboard.auth import get_allowed_devices, get_auth_token, is_admin
from moduly.apps.dashboard.device_photo import (
    build_photo_data_uri,
    render_clickable_device_photo,
    resolve_photo_path,
)


MAX_IDENT_OPTIONS = 500
FILTER_SOURCE_KEY = "vodomery_source_filter"
FILTER_DEVICE_KEY = "vodomery_identifikace"
FILTER_DATE_RANGE_KEY = "vodomery_date_range"
MIN_VISIBLE_EVENT_DURATION_MINUTES = 120
COMPARISON_ZERO_CORRECTION_INTERVAL_MINUTES = 15
TIME_SEMANTICS_COLUMNS = (
    "source_date",
    "time_utc",
    "time_basis",
    "source_timezone",
    "source_utc_offset_minutes",
    "time_fold",
    "timestamp_position",
)
DEFAULT_CONSUMPTION_COLUMNS = (
    "objem",
    "delta",
    "spotreba",
    "kumulovana_spotreba",
    "ocekavana_spotreba",
    "ocekavana_kumulovana_spotreba",
    "actual_value",
    "expected_mean",
    "nocni_spotreba",
    "nocni_odber_m3",
    "prumerny_denni_odber",
    "Objem",
    "Delta",
    "Spotreba",
    "Kumulovana spotreba",
    "Ocekavana spotreba",
    "Ocekavana kumulovana spotreba",
    "Actual value",
    "Expected mean",
    "Noční odběr [m³]",
    "Průměrný měsíční odběr",
    "Očekávaný denní odběr",
)


def render_page_styles() -> None:
    st.markdown(
        """
        <style>
        .vodomery-hero {
            padding: 0.25rem 0 0.75rem 0;
        }

        .vodomery-eyebrow {
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-size: 0.78rem;
            color: #64748b;
            margin-bottom: 0.35rem;
        }

        .vodomery-subtitle {
            color: #475569;
            font-size: 0.95rem;
            margin-top: 0.35rem;
        }

        .vodomery-filters {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin: 0.25rem 0 1rem 0;
        }

        .vodomery-pill {
            display: inline-flex;
            align-items: center;
            padding: 0.35rem 0.7rem;
            border-radius: 999px;
            background: #f1f5f9;
            border: 1px solid #dbe4ee;
            color: #0f172a;
            font-size: 0.85rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_vodomery_header(title: str, subtitle: str) -> None:
    render_page_styles()
    st.markdown(
        f"""
        <div class="vodomery-hero">
            <div class="vodomery-eyebrow">Monitoring</div>
            <h1 style="margin: 0;">{title}</h1>
            <div class="vodomery-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_vodomery_access_context() -> tuple[bool, tuple[str, ...]]:
    user_is_admin = is_admin()
    allowed_devices = get_allowed_devices()
    if not user_is_admin and not allowed_devices:
        st.warning("Prihlasenemu uzivateli nejsou prirazena zadna zarizeni.")
        st.stop()
    return user_is_admin, allowed_devices


def init_filter_state() -> None:
    st.session_state.setdefault(FILTER_SOURCE_KEY, "VSE")
    st.session_state.setdefault(FILTER_DEVICE_KEY, "")
    default_end = prague_today()
    default_start = default_end - datetime.timedelta(days=1)
    st.session_state.setdefault(FILTER_DATE_RANGE_KEY, (default_start, default_end))


def normalize_date_range(value: object) -> tuple[datetime.date, datetime.date]:
    if isinstance(value, tuple) and len(value) == 2:
        start_date, end_date = value
    elif isinstance(value, list) and len(value) == 2:
        start_date, end_date = value
    else:
        start_date = end_date = value

    if not isinstance(start_date, datetime.date):
        start_date = prague_today()
    if not isinstance(end_date, datetime.date):
        end_date = start_date
    if start_date > end_date:
        start_date, end_date = end_date, start_date
    return start_date, end_date


def build_datetime_range(start_date: datetime.date, end_date: datetime.date) -> tuple[datetime.datetime, datetime.datetime]:
    start_dt = datetime.datetime.combine(start_date, datetime.time.min)
    end_dt = datetime.datetime.combine(end_date, datetime.time.max)
    return start_dt, end_dt


def require_dashboard_api_token() -> str:
    access_token = get_auth_token()
    if not access_token:
        raise DashboardApiError("Chybi bearer token pro dashboard API.")
    return access_token


def filter_min_duration_events(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "duration_minutes" not in df.columns:
        return df
    filtered = df.copy()
    filtered["duration_minutes"] = pd.to_numeric(filtered["duration_minutes"], errors="coerce")
    return filtered.loc[
        filtered["duration_minutes"].fillna(0) > MIN_VISIBLE_EVENT_DURATION_MINUTES
    ].copy()


def align_latest_interval_timestamp(
    df: pd.DataFrame,
    last_actual_timestamp: datetime.datetime | None,
    *,
    date_column: str = "date",
    interval_minutes: int = 60,
) -> pd.DataFrame:
    aligned = df.copy()
    if aligned.empty or last_actual_timestamp is None or date_column not in aligned.columns:
        return aligned
    if interval_minutes <= 0:
        raise ValueError("interval_minutes must be greater than zero")

    parsed_dates = pd.to_datetime(aligned[date_column], errors="coerce")
    latest_timestamp = pd.Timestamp(last_actual_timestamp)
    latest_day_start = latest_timestamp.normalize()
    minutes_from_midnight = latest_timestamp.hour * 60 + latest_timestamp.minute
    latest_bucket = latest_day_start + pd.Timedelta(
        minutes=minutes_from_midnight // interval_minutes * interval_minutes
    )
    latest_bucket_mask = parsed_dates == latest_bucket
    if latest_bucket_mask.any():
        aligned.loc[latest_bucket_mask, date_column] = latest_timestamp.to_pydatetime()
    return aligned


def prepare_comparison_overlay_df(display_interval_df: pd.DataFrame) -> pd.DataFrame:
    comparison_columns = {"date", "srovnavaci_spotreba", "srovnavaci_kumulovana_spotreba_graf"}
    if not comparison_columns.issubset(display_interval_df.columns):
        return pd.DataFrame()

    visible_comparison_mask = display_interval_df["srovnavaci_kumulovana_spotreba_graf"].notna()
    comparison_df = display_interval_df.loc[visible_comparison_mask, ["date", "srovnavaci_spotreba"]].copy()
    comparison_df["srovnavaci_spotreba"] = pd.to_numeric(
        comparison_df["srovnavaci_spotreba"],
        errors="coerce",
    )
    comparison_df = comparison_df.dropna(subset=["date", "srovnavaci_spotreba"])
    if comparison_df.empty:
        return comparison_df

    comparison_df["date"] = pd.to_datetime(comparison_df["date"], errors="coerce")
    comparison_df = comparison_df.dropna(subset=["date"])
    if comparison_df.empty:
        return comparison_df

    comparison_df["srovnavaci_spotreba_trend"] = _correct_isolated_comparison_zero_values(
        comparison_df["srovnavaci_spotreba"],
        comparison_df["date"],
    )
    return comparison_df


def _correct_isolated_comparison_zero_values(values: pd.Series, dates: pd.Series) -> pd.Series:
    corrected = pd.to_numeric(values, errors="coerce").copy()
    parsed_dates = pd.to_datetime(dates, errors="coerce")
    expected_step = pd.Timedelta(minutes=COMPARISON_ZERO_CORRECTION_INTERVAL_MINUTES)

    if len(corrected) >= 3:
        first_value = corrected.iloc[0]
        second_value = corrected.iloc[1]
        third_value = corrected.iloc[2]
        first_date = parsed_dates.iloc[0]
        second_date = parsed_dates.iloc[1]
        third_date = parsed_dates.iloc[2]
        if (
            not pd.isna(first_value)
            and float(first_value) == 0.0
            and not pd.isna(second_value)
            and not pd.isna(third_value)
            and float(second_value) > 0.0
            and float(third_value) > 0.0
            and not pd.isna(first_date)
            and not pd.isna(second_date)
            and not pd.isna(third_date)
            and second_date - first_date == expected_step
            and third_date - second_date == expected_step
        ):
            corrected.iloc[0] = round((float(second_value) + float(third_value)) / 2, 3)

    for index in range(1, len(corrected) - 1):
        current_value = corrected.iloc[index]
        previous_value = corrected.iloc[index - 1]
        next_value = corrected.iloc[index + 1]
        current_date = parsed_dates.iloc[index]
        previous_date = parsed_dates.iloc[index - 1]
        next_date = parsed_dates.iloc[index + 1]

        if pd.isna(current_value) or float(current_value) != 0.0:
            continue
        if pd.isna(previous_value) or pd.isna(next_value):
            continue
        if float(previous_value) <= 0.0 or float(next_value) <= 0.0:
            continue
        if pd.isna(previous_date) or pd.isna(current_date) or pd.isna(next_date):
            continue
        if current_date - previous_date != expected_step:
            continue
        if next_date - current_date != expected_step:
            continue

        corrected.iloc[index] = round((float(previous_value) + float(next_value)) / 2, 3)

    return corrected.round(3)


def align_latest_hour_timestamp(
    df: pd.DataFrame,
    last_actual_timestamp: datetime.datetime | None,
    *,
    date_column: str = "date",
) -> pd.DataFrame:
    return align_latest_interval_timestamp(
        df,
        last_actual_timestamp,
        date_column=date_column,
        interval_minutes=60,
    )


@st.cache_data(ttl=60)
def load_overview_metrics(
    source_filter: str,
    start_date: datetime.date,
    end_date: datetime.date,
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
) -> dict[str, int]:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    return api_get_vodomery_overview_metrics(
        access_token,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        source_filter=source_filter,
    )


@st.cache_data(ttl=60)
def load_ident_options(source_filter: str, allowed_devices: tuple[str, ...], user_is_admin: bool) -> list[str]:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    return api_get_vodomery_devices(access_token, source_filter=source_filter, limit=MAX_IDENT_OPTIONS)


@st.cache_data(ttl=60)
def load_measurement_series(
    source_filter: str,
    identifikace: str,
    start_date: datetime.date,
    end_date: datetime.date,
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
) -> pd.DataFrame:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    rows = api_get_vodomery_measurement_series(
        access_token,
        identifikace=identifikace,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        source_filter=source_filter,
    )
    return pd.DataFrame(
        rows,
        columns=[
            "date",
            "identifikace",
            "seriove_cislo",
            "zdroj",
            "objem",
            "delta",
            "platne",
            "interval_minutes",
            "day_of_week",
            "slot",
            "synthetic",
            "nocni_odber",
            "gap_detected",
            "reset_detected",
            *TIME_SEMANTICS_COLUMNS,
        ],
    )


@st.cache_data(ttl=60)
def load_prediction_profiles(
    identifikace: str,
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
    start_date: datetime.date | None = None,
    end_date: datetime.date | None = None,
) -> pd.DataFrame:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    payload = api_get_vodomery_prediction_profiles(
        access_token,
        identifikace=identifikace,
        start_date=start_date.isoformat() if start_date is not None else None,
        end_date=end_date.isoformat() if end_date is not None else None,
    )
    if isinstance(payload, list):
        payload = {
            "prediction_available": bool(payload),
            "availability_status": "available" if payload else "unavailable",
            "availability_reason": None,
            "rows": payload,
        }
    frame = pd.DataFrame(
        payload.get("rows", []),
        columns=[
            "interval_minutes",
            "day_of_week",
            "slot",
            "expected_mean",
            "expected_median",
            "expected_p10",
            "expected_p90",
            "expected_std",
            "sample_size",
            "model_version",
            "model_key",
            "valid_from",
            "valid_to",
            "archive_source",
            "selection_run_id",
        ],
    )
    for column in ("valid_from", "valid_to"):
        frame[column] = pd.to_datetime(
            frame[column],
            errors="coerce",
            format="mixed",
        )
    frame.attrs["prediction_available"] = bool(
        payload.get("prediction_available", not frame.empty)
    )
    frame.attrs["availability_status"] = str(
        payload.get("availability_status") or (
            "available" if not frame.empty else "unavailable"
        )
    )
    frame.attrs["availability_reason"] = payload.get("availability_reason")
    return frame


def apply_prediction_profiles(
    measurements_df: pd.DataFrame,
    profiles_df: pd.DataFrame,
) -> pd.DataFrame:
    prepared = measurements_df.copy()
    prepared["ocekavana_spotreba"] = pd.NA
    prepared["ocekavana_kumulovana_spotreba"] = pd.NA
    prepared["model_version"] = pd.NA

    if prepared.empty or profiles_df.empty:
        return prepared

    join_columns = ["interval_minutes", "day_of_week", "slot"]
    profile_value_columns = ["expected_mean", "model_version"]
    has_validity = (
        {"valid_from", "valid_to"}.issubset(profiles_df.columns)
        and profiles_df["valid_from"].notna().any()
        and profiles_df["valid_to"].notna().any()
    )
    if not has_validity:
        merged = prepared.drop(columns=["model_version"], errors="ignore").merge(
            profiles_df[join_columns + profile_value_columns],
            on=join_columns,
            how="left",
        )
        merged["ocekavana_spotreba"] = pd.to_numeric(
            merged["expected_mean"],
            errors="coerce",
        ).round(3)
        merged["ocekavana_kumulovana_spotreba"] = (
            merged["ocekavana_spotreba"].cumsum().round(3)
        )
        return merged

    base = prepared.drop(columns=["model_version"], errors="ignore").copy()
    base["_prediction_row_id"] = range(len(base))
    candidates = base[
        ["_prediction_row_id", "date", *join_columns]
    ].merge(
        profiles_df[
            join_columns
            + profile_value_columns
            + ["valid_from", "valid_to"]
        ],
        on=join_columns,
        how="inner",
    )
    candidates["date"] = pd.to_datetime(candidates["date"], errors="coerce")
    candidates["valid_from"] = pd.to_datetime(
        candidates["valid_from"],
        errors="coerce",
    )
    candidates["valid_to"] = pd.to_datetime(
        candidates["valid_to"],
        errors="coerce",
    )
    candidates = candidates[
        (candidates["date"] >= candidates["valid_from"])
        & (candidates["date"] < candidates["valid_to"])
    ]
    candidates = candidates.sort_values(
        ["_prediction_row_id", "valid_from", "valid_to"],
        ascending=[True, False, False],
    ).drop_duplicates("_prediction_row_id", keep="first")

    selected = candidates[
        ["_prediction_row_id", "expected_mean", "model_version"]
    ]
    merged = base.merge(selected, on="_prediction_row_id", how="left")
    merged = merged.drop(columns=["_prediction_row_id"])
    merged["ocekavana_spotreba"] = pd.to_numeric(
        merged["expected_mean"],
        errors="coerce",
    ).round(3)
    merged["ocekavana_kumulovana_spotreba"] = (
        merged["ocekavana_spotreba"].cumsum().round(3)
    )
    return merged


def build_period_prediction(
    profiles_df: pd.DataFrame,
    *,
    start_date: datetime.date,
    end_date: datetime.date,
    frequency: str,
) -> pd.DataFrame:
    if profiles_df.empty or start_date > end_date:
        return pd.DataFrame()

    profiles = select_prediction_profiles_for_range(
        profiles_df,
        start_date=start_date,
        end_date=end_date,
    )
    for column in ("interval_minutes", "day_of_week", "slot", "expected_mean"):
        profiles[column] = pd.to_numeric(profiles[column], errors="coerce")
    profiles = profiles.dropna(
        subset=["interval_minutes", "day_of_week", "slot", "expected_mean"]
    )
    if profiles.empty:
        return pd.DataFrame()

    has_validity = (
        {"valid_from", "valid_to"}.issubset(profiles.columns)
        and profiles["valid_from"].notna().any()
        and profiles["valid_to"].notna().any()
    )
    if has_validity:
        profiles["valid_from"] = pd.to_datetime(
            profiles["valid_from"],
            errors="coerce",
        )
        profiles["valid_to"] = pd.to_datetime(
            profiles["valid_to"],
            errors="coerce",
        )

    daily_frames: list[pd.DataFrame] = []
    for target_day in pd.date_range(start=start_date, end=end_date, freq="D"):
        day_profiles = profiles.loc[
            profiles["day_of_week"] == target_day.weekday()
        ].copy()
        if day_profiles.empty:
            continue
        day_profiles["date"] = target_day + pd.to_timedelta(
            day_profiles["slot"] * day_profiles["interval_minutes"],
            unit="m",
        )
        if has_validity:
            day_profiles = day_profiles.loc[
                (day_profiles["date"] >= day_profiles["valid_from"])
                & (day_profiles["date"] < day_profiles["valid_to"])
            ].copy()
            day_profiles = day_profiles.sort_values(
                ["date", "valid_from", "valid_to"],
                ascending=[True, False, False],
            ).drop_duplicates("date", keep="first")
        daily_frames.append(day_profiles[["date", "expected_mean"]])

    if not daily_frames:
        return pd.DataFrame()

    interval_prediction = pd.concat(daily_frames, ignore_index=True)
    interval_prediction = interval_prediction.dropna(
        subset=["date", "expected_mean"]
    ).sort_values("date")
    if interval_prediction.empty:
        return pd.DataFrame()

    prediction = (
        interval_prediction.set_index("date")[["expected_mean"]]
        .resample(frequency)
        .sum(min_count=1)
        .rename(columns={"expected_mean": "ocekavana_spotreba"})
        .dropna(subset=["ocekavana_spotreba"])
        .reset_index()
    )
    prediction["ocekavana_spotreba"] = prediction[
        "ocekavana_spotreba"
    ].round(3)
    prediction["ocekavana_kumulovana_spotreba"] = prediction[
        "ocekavana_spotreba"
    ].cumsum().round(3)
    return prediction


def select_prediction_profiles_for_range(
    profiles_df: pd.DataFrame,
    *,
    start_date: datetime.date,
    end_date: datetime.date,
) -> pd.DataFrame:
    """Prefer the newest snapshot that covers the complete requested range."""
    profiles = profiles_df.copy()
    if profiles.empty or start_date > end_date:
        return profiles
    if not {"valid_from", "valid_to"}.issubset(profiles.columns):
        return profiles

    profiles["valid_from"] = pd.to_datetime(
        profiles["valid_from"],
        errors="coerce",
        format="mixed",
    )
    profiles["valid_to"] = pd.to_datetime(
        profiles["valid_to"],
        errors="coerce",
        format="mixed",
    )
    range_start = pd.Timestamp(datetime.datetime.combine(start_date, datetime.time.min))
    range_end = pd.Timestamp(
        datetime.datetime.combine(
            end_date + datetime.timedelta(days=1),
            datetime.time.min,
        )
    )
    complete = profiles.loc[
        (profiles["valid_from"] <= range_start)
        & (profiles["valid_to"] >= range_end)
    ].copy()
    if complete.empty:
        return profiles

    latest_start = complete["valid_from"].max()
    latest_end = complete.loc[
        complete["valid_from"] == latest_start,
        "valid_to",
    ].max()
    return complete.loc[
        (complete["valid_from"] == latest_start)
        & (complete["valid_to"] == latest_end)
    ].copy()


@st.cache_data(ttl=60)
def load_billing_options() -> list[dict[str, object]]:
    access_token = require_dashboard_api_token()
    return api_get_vodomery_billing_options(access_token)


@st.cache_data(ttl=60)
def load_billing_period(
    billing_ident: str,
    start_date: datetime.date,
    end_date: datetime.date,
) -> dict[str, object]:
    access_token = require_dashboard_api_token()
    payload = api_get_vodomery_billing_period(
        access_token,
        billing_ident=billing_ident,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
    )
    for row in payload.get("device_rows", []):
        row["active_from"] = pd.to_datetime(row.get("active_from"), errors="coerce")
        row["active_to"] = pd.to_datetime(row.get("active_to"), errors="coerce")
    for row in payload.get("assignment_rows", []):
        row["start_time"] = pd.to_datetime(row.get("start_time"), errors="coerce")
        row["end_time"] = pd.to_datetime(row.get("end_time"), errors="coerce")
    for row in payload.get("segment_rows", []):
        row["start_time"] = pd.to_datetime(row.get("start_time"), errors="coerce")
        row["end_time"] = pd.to_datetime(row.get("end_time"), errors="coerce")
    return payload


@st.cache_data(ttl=60)
def load_branch_day_overview(
    target_date: datetime.date,
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
) -> list[dict[str, object]]:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    rows = api_get_vodomery_branch_day_overview(
        access_token,
        target_date=target_date.isoformat(),
    )
    branch_payloads: list[dict[str, object]] = []
    for row in rows:
        display_interval_df = pd.DataFrame(row.get("hourly_rows", []))
        if "date" in display_interval_df.columns:
            display_interval_df["date"] = pd.to_datetime(display_interval_df["date"], errors="coerce")

        device_consumption_df = pd.DataFrame(row.get("device_consumption_rows", []))

        device_display_interval_df = pd.DataFrame(row.get("device_hourly_rows", []))
        if "date" in device_display_interval_df.columns:
            device_display_interval_df["date"] = pd.to_datetime(
                device_display_interval_df["date"],
                errors="coerce",
            )

        branch_payloads.append(
            {
                "key": row["key"],
                "title": row["title"],
                "billing_ident": row["billing_ident"],
                "daily_limit": row.get("daily_limit"),
                "active_devices": tuple(row.get("active_devices", [])),
                "display_interval_df": display_interval_df,
                "last_actual_timestamp": pd.to_datetime(row["last_actual_timestamp"]).to_pydatetime()
                if row.get("last_actual_timestamp")
                else None,
                "last_billing_timestamp": pd.to_datetime(row["last_billing_timestamp"]).to_pydatetime()
                if row.get("last_billing_timestamp")
                else None,
                "last_comparison_timestamp": pd.to_datetime(row["last_comparison_timestamp"]).to_pydatetime()
                if row.get("last_comparison_timestamp")
                else None,
                "actual_total": row.get("actual_total"),
                "device_consumption_df": device_consumption_df,
                "device_display_interval_df": device_display_interval_df,
                "expected_total": row.get("expected_total"),
                "expected_end_of_day": row.get("expected_end_of_day"),
                "expected_vs_limit": row.get("expected_vs_limit"),
                "remaining_to_limit": row.get("remaining_to_limit"),
            }
        )
    return branch_payloads


@st.cache_data(ttl=60)
def load_recent_anomalies(
    source_filter: str,
    identifikace: str | None,
    start_date: datetime.date,
    end_date: datetime.date,
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
    limit: int = 50,
) -> pd.DataFrame:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    rows = api_get_vodomery_recent_anomalies(
        access_token,
        start_date=start_date.isoformat(),
        end_date=end_date.isoformat(),
        identifikace=identifikace,
        source_filter=source_filter,
        limit=limit,
    )
    return pd.DataFrame(
        rows,
        columns=[
            "date",
            "identifikace",
            "actual_value",
            "expected_mean",
            "z_score",
            "severity",
            "is_anomaly",
        ],
    )


@st.cache_data(ttl=60)
def load_all_open_events(
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
    limit: int = 500,
) -> pd.DataFrame:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    rows = api_get_vodomery_open_events(
        access_token,
        limit=limit,
    )
    df = pd.DataFrame(
        rows,
        columns=[
            "identifikace",
            "event_type",
            "start_time",
            "end_time",
            "duration_minutes",
            "max_z_score",
            "avg_z_score",
            "severity",
        ],
    )
    return filter_min_duration_events(df)


@st.cache_data(ttl=60)
def load_recent_resolved_events(
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
    days: int = 7,
    limit: int = 500,
) -> pd.DataFrame:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    rows = api_get_vodomery_resolved_events(
        access_token,
        days=days,
        limit=limit,
    )
    df = pd.DataFrame(
        rows,
        columns=[
            "identifikace",
            "event_type",
            "start_time",
            "end_time",
            "duration_minutes",
            "max_z_score",
            "avg_z_score",
            "severity",
        ],
    )
    return filter_min_duration_events(df)


@st.cache_data(ttl=60)
def load_device_detail(identifikace: str, allowed_devices: tuple[str, ...], user_is_admin: bool) -> dict[str, object] | None:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    return api_get_vodomery_device_detail(
        access_token,
        identifikace=identifikace,
    )


@st.cache_data(ttl=60)
def load_event_history(
    identifikace: str,
    allowed_devices: tuple[str, ...],
    user_is_admin: bool,
    limit: int = 20,
) -> pd.DataFrame:
    del allowed_devices, user_is_admin
    access_token = require_dashboard_api_token()
    rows = api_get_vodomery_event_history(
        access_token,
        identifikace=identifikace,
        limit=limit,
    )
    df = pd.DataFrame(
        rows,
        columns=[
            "event_type",
            "start_time",
            "end_time",
            "duration_minutes",
            "max_z_score",
            "avg_z_score",
            "severity",
            "is_active",
            "resolved",
        ],
    )
    return filter_min_duration_events(df)


def resolve_device_photo_path(photo_value: object) -> Path | None:
    return resolve_photo_path(photo_value, project_root=PROJECT_ROOT)


def build_device_photo_data_uri(photo_path: Path | None) -> str | None:
    return build_photo_data_uri(photo_path)


def render_device_photo(device_detail: dict[str, object] | None) -> bool:
    return render_clickable_device_photo(
        device_detail,
        project_root=PROJECT_ROOT,
        aria_label="Zvětšit fotografii vodoměru",
    )


def render_sidebar_filters(
    user_is_admin: bool,
    allowed_devices: tuple[str, ...],
) -> tuple[str, str | None, datetime.date, datetime.date]:
    init_filter_state()

    with st.sidebar:
        st.markdown("---")
        st.subheader("Filtry")
        source_filter = st.selectbox("Zdroj", ["VSE", "AREAL", "SCVK"], key=FILTER_SOURCE_KEY)

    ident_options = load_ident_options(source_filter, allowed_devices, user_is_admin)
    current_ident = st.session_state.get(FILTER_DEVICE_KEY, "")
    if current_ident and current_ident not in ident_options:
        st.session_state[FILTER_DEVICE_KEY] = ""

    with st.sidebar:
        identifikace = st.selectbox(
            "Vodomer",
            options=[""] + ident_options,
            key=FILTER_DEVICE_KEY,
            format_func=lambda value: "Vsechny vodomery" if value == "" else value,
        )

    with st.sidebar:
        date_range = st.date_input(
            "Vybrat obdobi:",
            key=FILTER_DATE_RANGE_KEY,
            value=st.session_state[FILTER_DATE_RANGE_KEY],
        )

    start_date, end_date = normalize_date_range(date_range)
    return source_filter, identifikace or None, start_date, end_date


def format_value(value: object) -> str:
    if value is None or value == "":
        return "-"
    if isinstance(value, datetime.datetime):
        return value.strftime("%d.%m.%Y %H:%M")
    if isinstance(value, datetime.date):
        return value.strftime("%d.%m.%Y")
    if isinstance(value, bool):
        return "ANO" if value else "NE"
    return str(value)


def format_metric_value(value: object) -> str:
    if isinstance(value, (int, float)):
        return f"{value:,}".replace(",", " ")
    return format_value(value)


def format_consumption_number(value: object, signed: bool = False) -> str:
    if value is None:
        return "-"
    try:
        numeric_value = float(value)
    except (TypeError, ValueError):
        return format_value(value)
    if pd.isna(numeric_value):
        return "-"
    if abs(numeric_value) < 0.0005:
        numeric_value = 0.0
    return f"{numeric_value:+.3f}" if signed else f"{numeric_value:.3f}"


def format_consumption_with_unit(value: object, unit: str = "m³", signed: bool = False) -> str:
    formatted = format_consumption_number(value, signed=signed)
    if formatted == "-":
        return formatted
    return f"{formatted} {unit}"


def round_consumption_columns(df: pd.DataFrame, columns: Iterable[str] | None = None) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    rounded = df.copy()
    target_columns = tuple(columns or DEFAULT_CONSUMPTION_COLUMNS)
    for column in target_columns:
        if column in rounded.columns:
            rounded[column] = pd.to_numeric(rounded[column], errors="coerce").round(3)
    return rounded


def format_consumption_dataframe(df: pd.DataFrame, columns: Iterable[str] | None = None) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    formatted = df.copy()
    target_columns = tuple(columns or DEFAULT_CONSUMPTION_COLUMNS)
    for column in target_columns:
        if column in formatted.columns:
            formatted[column] = pd.to_numeric(formatted[column], errors="coerce").map(format_consumption_number)
    return formatted


def prepare_event_display_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df.copy()
    formatted = df.drop(
        columns=["max_z_score", "avg_z_score", "Max Z-score", "Avg Z-score"],
        errors="ignore",
    ).copy()
    for column in ("start_time", "end_time", "Zacatek", "Konec"):
        if column not in formatted.columns:
            continue
        datetimes = pd.to_datetime(formatted[column], errors="coerce")
        formatted[column] = datetimes.dt.strftime("%d.%m.%Y %H:%M").where(datetimes.notna(), None)
    return formatted


def render_filter_summary(
    source_filter: str,
    selected_ident: str | None,
    start_date: datetime.date,
    end_date: datetime.date,
    user_is_admin: bool,
    allowed_devices: tuple[str, ...],
) -> None:
    access_label = "vsechna zarizeni" if user_is_admin else f"{len(allowed_devices)} povolenych zarizeni"
    ident_label = selected_ident or "vsechny vodomery"
    range_label = f"{format_value(start_date)} - {format_value(end_date)}"
    st.markdown(
        (
            '<div class="vodomery-filters">'
            f'<span class="vodomery-pill">Zdroj: {source_filter}</span>'
            f'<span class="vodomery-pill">Vodomer: {ident_label}</span>'
            f'<span class="vodomery-pill">Obdobi: {range_label}</span>'
            f'<span class="vodomery-pill">Pristup: {access_label}</span>'
            "</div>"
        ),
        unsafe_allow_html=True,
    )


def render_metric_cards(metrics: dict[str, int]) -> None:
    cards = [
        ("Zarizeni", metrics["zarizeni"], "Aktualne viditelna zarizeni v zadanem filtru."),
        ("Mereni", metrics["mereni"], "Pocet nactenych mereni v pracovnim vyberu."),
        ("Anomalie", metrics["anomalie"], "Detekovana anomali mereni v aktualnim vyberu."),
        ("Aktivni eventy", metrics["aktivni_eventy"], "Prave otevrene udalosti bez uzavreni."),
    ]
    metric_cols = st.columns(4)
    for col, (label, value, help_text) in zip(metric_cols, cards):
        with col:
            with st.container(border=True):
                st.metric(label, format_metric_value(value))
                st.caption(help_text)
