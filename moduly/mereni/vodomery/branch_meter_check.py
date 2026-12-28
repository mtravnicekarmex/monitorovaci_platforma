"""Reconcile branch-report intervals with independent cumulative meter readings."""

from datetime import UTC, timedelta
from math import isfinite

import pandas as pd
from sqlalchemy import bindparam, text

from moduly.apps.dashboard.time_semantics import DASHBOARD_TIMEZONE
from moduly.mereni.vodomery.database.vodomery_db_vse import (
    TRANSIENT_ZERO_RESET_RETURN_MAX_DELTA,
    TRANSIENT_ZERO_RESET_RETURN_MAX_DURATION,
)


# Include the reading before a possible overnight zero episode and the interval
# that straddles the final midnight. Context rows never enter the branch sum.
REPORT_READINGS = text("""
    SELECT time_utc AS date, identifikace, seriove_cislo, objem, delta,
           platne, reset_detected, gap_detected, synthetic, interval_minutes
    FROM monitoring."Mereni_vodomery_vse"
    WHERE identifikace IN :identifiers
      AND time_utc >= :context_start AND time_utc <= :context_end
      AND (time_utc <= :day_end OR time_utc - interval_minutes * INTERVAL '1 minute' < :day_end)
    ORDER BY identifikace, time_utc, id
""").bindparams(bindparam("identifiers", expanding=True))


def _repair_transient_zeros(group: pd.DataFrame) -> pd.DataFrame:
    """Repair only a full-counter delta following a short, corroborated zero reset."""
    group = group.copy()
    group["corrected"] = False
    if not group["reset_detected"].any():
        return group
    anchor = None
    zero_at = None
    for row in group.itertuples():
        if anchor is not None and (
            row.seriove_cislo != anchor.seriove_cislo
            or row.date - anchor.date > TRANSIENT_ZERO_RESET_RETURN_MAX_DURATION
        ):
            anchor = zero_at = None
        if row.reset_detected:
            if row.objem == 0 and anchor is not None and anchor.objem > 0:
                zero_at = row.date
            else:
                anchor = zero_at = None
            continue
        if zero_at is not None:
            if row.objem == 0:
                continue
            increment = row.objem - anchor.objem
            if not (0 <= increment <= TRANSIENT_ZERO_RESET_RETURN_MAX_DELTA):
                anchor = zero_at = None
            elif not row.platne:
                continue
            else:
                if not row.synthetic and row.gap_detected and round(row.spotreba - row.objem, 3) == 0:
                    group.at[row.Index, "spotreba"] = round(increment, 3)
                    group.at[row.Index, "corrected"] = True
                    # The zeros are unusable as boundary readings.
                    group.loc[group["date"].between(zero_at, row.date, inclusive="left"), "platne"] = False
                    group.loc[group["date"] == zero_at, "reset_detected"] = False
                zero_at = None
        if row.platne and not row.synthetic and pd.notna(row.seriove_cislo) and isfinite(row.objem):
            anchor = row
    return group


def _boundary_state(group: pd.DataFrame, moment) -> tuple[float, str] | None:
    """Interpolate only inside one regular, valid interval of the same meter."""
    pos = group["date"].searchsorted(moment)
    if pos == len(group):
        return None
    right = group.iloc[pos]
    if (not right.platne or right.synthetic or right.reset_detected
            or pd.isna(right.seriove_cislo) or not isfinite(right.objem)):
        return None
    if right.date == moment:
        return float(right.objem), right.seriove_cislo
    if pos == 0:
        return None
    left = group.iloc[pos - 1]
    duration = right.date - left.date
    if (not left.platne or left.synthetic or left.reset_detected or not isfinite(left.objem)
            or left.seriove_cislo != right.seriove_cislo or left.objem > right.objem
            or duration != pd.Timedelta(minutes=right.interval_minutes)):
        return None
    volume = left.objem + (right.objem - left.objem) * ((moment - left.date) / duration)
    return volume, right.seriove_cislo


def _membership_windows(segments):
    membership = {(start, end): identifiers for start, end, identifiers in segments}
    windows = {}
    for start, end, local_start, local_end in sorted(report_allocation_segments(membership)):
        for ident in membership[local_start, local_end]:
            spans = windows.setdefault(ident, [])
            if spans and spans[-1][1] == start:
                spans[-1] = (spans[-1][0], end)
            else:
                spans.append((start, end))
    return windows


def report_allocation_segments(segments):
    """Map each local five-minute segment to zero, one or two real intervals."""
    for start, end in segments:
        instants = {
            start.replace(tzinfo=DASHBOARD_TIMEZONE, fold=fold).astimezone(UTC)
            for fold in (0, 1)
        }
        for instant in sorted(instants):
            if instant.astimezone(DASHBOARD_TIMEZONE).replace(tzinfo=None) == start:
                yield instant, instant + (end - start), start, end


def check_report_readings(prepared, segments, start_utc, end_utc):
    """Check only the time on this branch, before rounding to display buckets."""
    windows = _membership_windows(segments)
    checks = {}
    frames = []
    for ident, group in prepared.groupby("identifikace", sort=False):
        group = _repair_transient_zeros(group)
        times = group["date"]
        interval_starts = times - pd.to_timedelta(group["interval_minutes"], unit="min")
        delta = 0.0
        first = last = None
        notes = []
        spans = windows.get(ident, ())
        for index, (start, end) in enumerate(spans):
            start_state = _boundary_state(group, start)
            end_state = _boundary_state(group, end)
            last = end_state[0] if end_state else None
            if index == 0:
                first = start_state[0] if start_state else None
            overlapping = group.loc[(times > start) & (interval_starts < end)]
            serials = overlapping["seriove_cislo"]
            meter_changed = start_state and end_state and start_state[1] != end_state[1]
            if overlapping["reset_detected"].any() or meter_changed or serials.nunique(dropna=False) > 1:
                notes.append("Kontrolu nelze provést přes reset, výměnu nebo chybějící identitu měřidla.")
                delta = None
            elif start_state is None or last is None or last < start_state[0] or serials.isna().any():
                notes.append("Chybí srovnatelné hraniční stavy měřidla.")
                delta = None
            elif delta is not None:
                delta += last - start_state[0]
            if overlapping["corrected"].any():
                notes.append("Po dočasném nulovém odečtu byl započten přírůstek od posledního platného stavu.")
        if len(spans) > 1:
            notes.append("Rozdíl stavů zahrnuje jen dobu připojení k větvi.")
        checks[ident] = {
            "start_value": first, "end_value": last, "state_delta": delta,
            "check_note": " ".join(dict.fromkeys(notes)),
        }
        frames.append(group.loc[(times > start_utc) & (interval_starts < end_utc)])
    measurements = pd.concat(frames) if frames else prepared.copy()
    if not measurements.empty:
        measurements["time_utc"] = measurements["date"]
        measurements["date"] = measurements["date"].dt.tz_convert(DASHBOARD_TIMEZONE).dt.tz_localize(None)
    return measurements, checks


def consumption_check_note(actual, state_delta):
    if state_delta is None or pd.isna(state_delta):
        return "Spotřebu nelze ověřit rozdílem stavů."
    if abs(round(actual - state_delta, 6)) > 0.001:
        return f"Nesoulad se součtem intervalů. Rozdíl stavů činí {state_delta:.3f} m³."
    return ""


def accumulate_period_check(stats, row, report_date):
    """Keep disjoint membership windows separate and retain daily exceptions."""
    state_delta = row.get("state_delta")
    if "state_delta" not in row and row.get("start_value") is not None and row.get("end_value") is not None:
        state_delta = row["end_value"] - row["start_value"]
    previous_delta = stats.get("state_delta", 0.0)
    stats["state_delta"] = (
        None if previous_delta is None or pd.isna(state_delta) else previous_delta + state_delta
    )
    notes = stats.setdefault("check_dates", {})
    if row.get("check_note"):
        notes.setdefault(row["check_note"], report_date)
    if state_delta is None or pd.isna(state_delta):
        notes.setdefault("Chybí ověřený denní rozdíl stavů.", report_date)
    elif consumption_check_note(row["spotreba"], state_delta):
        notes.setdefault("Denní součet intervalů nesouhlasí s rozdílem stavů.", report_date)
    if stats.get("last_date") and (
        report_date - stats["last_date"] != timedelta(days=1)
        or stats.get("end_value") != (None if pd.isna(row.get("start_value")) else round(row["start_value"], 3))
    ):
        notes.setdefault("Kontrola podle stavů za jednotlivé úseky připojení.", report_date)
    stats["last_date"] = report_date
    stats["check_note"] = " ".join(f"{day:%d.%m.%Y}: {note}" for note, day in notes.items())
