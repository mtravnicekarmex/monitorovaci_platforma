from datetime import datetime, timedelta

import pandas as pd
import pytest

from moduly.apps.dashboard.time_semantics import local_datetime_range_to_utc
from moduly.mereni.vodomery.branch_meter_check import check_report_readings
from moduly.mereni.vodomery.reporting.daily_branch_report import _prepare_branch_device_rows
from services.api.services.vodomery import (
    _allocate_interval_values_to_segments, _build_atomic_time_segments, _prepare_branch_measurements,
)


def readings(times, states, deltas):
    return pd.DataFrame({
        "identifikace": "meter", "seriove_cislo": "one", "date": times,
        "objem": states, "delta": deltas, "platne": True, "reset_detected": False,
        "gap_detected": False, "synthetic": False, "interval_minutes": 15,
    })


def check(frame, segments):
    start, end = local_datetime_range_to_utc(segments[0][0], segments[-1][1])
    return check_report_readings(_prepare_branch_measurements(frame), segments, start, end)


START = datetime(2026, 12, 8)
END = START + timedelta(hours=2)
SEGMENTS = [(START, END, ("meter",))]
TIMES = pd.date_range(local_datetime_range_to_utc(START, END)[0], periods=9, freq="15min")


def test_transient_zero_recovery_corrects_the_interval_before_branch_allocation():
    frame = readings(TIMES, [64.056, 64.070, 0, 0, 0, 64.074, 64.074, 64.074, 64.074],
                     [0, .014, None, 0, 0, None, None, 64.074, 0])
    frame.loc[2, "reset_detected"] = True
    frame.loc[5:6, "platne"] = False
    frame.loc[7, "gap_detected"] = True
    data, checks = check(frame, SEGMENTS)
    assert data.loc[data["corrected"], "spotreba"].tolist() == [.004]
    assert data["spotreba"].sum() == pytest.approx(.018)
    assert checks["meter"]["state_delta"] == pytest.approx(.018)
    assert "nulovém odečtu" in checks["meter"]["check_note"]


@pytest.mark.parametrize("scenario", ["replacement", "reset", "missing_start", "synthetic_start"])
def test_unverifiable_states_preserve_the_valid_interval_sum(scenario):
    frame = readings(TIMES, range(9), [0] + [1] * 8)
    if scenario == "replacement":
        frame.loc[1:, "seriove_cislo"] = "two"
    elif scenario == "reset":
        frame.loc[1, ["objem", "reset_detected"]] = [0, True]
    elif scenario == "missing_start":
        frame = frame.iloc[1:]
    else:
        frame.loc[0, "synthetic"] = True
    data, checks = check(frame, SEGMENTS)
    assert data["spotreba"].sum() == (7 if scenario == "reset" else 8)
    assert checks["meter"]["state_delta"] is None
    assert checks["meter"]["check_note"]


def test_reconnection_counts_only_connected_windows():
    segments = [(START, START + timedelta(minutes=30), ("meter",)),
                (START + timedelta(minutes=90), END, ("meter",))]
    _, checks = check(readings(TIMES, range(9), [0] + [1] * 8), segments)
    assert checks["meter"]["state_delta"] == 4
    assert "připojení" in checks["meter"]["check_note"]


@pytest.mark.parametrize(("day", "hours"), [(datetime(2026, 3, 29), 23), (datetime(2026, 10, 25), 25)])
def test_off_grid_midnight_and_dst_compare_identical_physical_intervals(day, hours):
    end = day + timedelta(days=1)
    utc_start, utc_end = local_datetime_range_to_utc(day, end)
    times = pd.date_range(utc_start - timedelta(minutes=15) + timedelta(seconds=20),
                          utc_end + timedelta(seconds=20), freq="15min")
    frame = readings(times, range(len(times)), [1] * len(times))
    segments = _build_atomic_time_segments(day, end)
    data, checks = check(frame, [(a, b, ("meter",)) for a, b in segments])
    allocated = _allocate_interval_values_to_segments(data, segments=segments, value_column="spotreba",
                                                      use_report_utc=True)
    assert allocated.spotreba.sum() == pytest.approx(hours * 4)
    assert checks["meter"]["state_delta"] == pytest.approx(hours * 4)
    assert not checks["meter"]["check_note"]


def test_unexplained_mismatch_is_visible_even_alongside_another_note():
    frame = pd.DataFrame([dict(identifikace="meter", start_value=10, end_value=13, state_delta=3,
                               spotreba=5, ocekavana_spotreba=None, podil_procent=100, check_note="Přepojení.")])
    row, = _prepare_branch_device_rows(frame)
    assert row.spotreba == 5
    assert "Přepojení." in row.check_note and "3.000 m³" in row.check_note
