import datetime
import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from moduly.apps.dashboard.vodomery_shared import (
    align_latest_interval_timestamp,
    align_latest_hour_timestamp,
    apply_prediction_profiles,
    build_period_prediction,
    prepare_comparison_overlay_df,
    select_prediction_profiles_for_range,
)
from moduly.apps.dashboard import vodomery_shared


VODOMERY_OVERVIEW_PAGE = (
    Path(__file__).resolve().parents[1]
    / "moduly"
    / "apps"
    / "dashboard"
    / "pages"
    / "2_vodomery.py"
)
VODOMERY_BRANCH_OVERVIEW_PAGE = (
    Path(__file__).resolve().parents[1]
    / "moduly"
    / "apps"
    / "dashboard"
    / "pages"
    / "8_prehled_vetve.py"
)


def test_align_latest_hour_timestamp_moves_only_current_hour_rows():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-06-09 05:00:00",
                    "2026-06-09 06:00:00",
                    "2026-06-09 07:00:00",
                ]
            ),
            "value": [1.0, 2.0, 3.0],
        }
    )

    aligned = align_latest_hour_timestamp(
        frame,
        datetime.datetime(2026, 6, 9, 6, 45, 49),
    )

    assert aligned["date"].tolist() == [
        pd.Timestamp("2026-06-09 05:00:00"),
        pd.Timestamp("2026-06-09 06:45:49"),
        pd.Timestamp("2026-06-09 07:00:00"),
    ]
    assert frame["date"].iloc[1] == pd.Timestamp("2026-06-09 06:00:00")


def test_align_latest_interval_timestamp_moves_only_current_15_minute_slot():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-06-09 06:15:00",
                    "2026-06-09 06:30:00",
                    "2026-06-09 06:45:00",
                ]
            ),
            "value": [1.0, 2.0, 3.0],
        }
    )

    aligned = align_latest_interval_timestamp(
        frame,
        datetime.datetime(2026, 6, 9, 6, 43, 12),
        interval_minutes=15,
    )

    assert aligned["date"].tolist() == [
        pd.Timestamp("2026-06-09 06:15:00"),
        pd.Timestamp("2026-06-09 06:43:12"),
        pd.Timestamp("2026-06-09 06:45:00"),
    ]
    assert frame["date"].iloc[1] == pd.Timestamp("2026-06-09 06:30:00")


def test_prepare_comparison_overlay_keeps_raw_values_and_corrects_isolated_zero_slot():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-10-01 00:00:00",
                    "2026-10-01 00:15:00",
                    "2026-10-01 00:30:00",
                    "2026-10-01 00:45:00",
                    "2026-10-01 01:00:00",
                ]
            ),
            "srovnavaci_spotreba": [0.06, 0.0, 0.06, 0.06, 0.07],
            "srovnavaci_kumulovana_spotreba_graf": [0.06, 0.06, 0.12, 0.18, 0.25],
        }
    )

    result = prepare_comparison_overlay_df(frame)

    assert result["srovnavaci_spotreba"].tolist() == [0.06, 0.0, 0.06, 0.06, 0.07]
    assert result["srovnavaci_spotreba_trend"].tolist() == [0.06, 0.06, 0.06, 0.06, 0.07]


def test_prepare_comparison_overlay_keeps_long_zero_gap_uncorrected():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-10-01 00:00:00",
                    "2026-10-01 00:15:00",
                    "2026-10-01 00:30:00",
                    "2026-10-01 00:45:00",
                ]
            ),
            "srovnavaci_spotreba": [0.06, 0.0, 0.0, 0.06],
            "srovnavaci_kumulovana_spotreba_graf": [0.06, 0.06, 0.06, 0.12],
        }
    )

    result = prepare_comparison_overlay_df(frame)

    assert result["srovnavaci_spotreba_trend"].tolist() == [0.06, 0.0, 0.0, 0.06]


def test_prepare_comparison_overlay_corrects_leading_zero_slot():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-10-01 00:00:00",
                    "2026-10-01 00:15:00",
                    "2026-10-01 00:30:00",
                    "2026-10-01 00:45:00",
                ]
            ),
            "srovnavaci_spotreba": [0.0, 0.06, 0.08, 0.07],
            "srovnavaci_kumulovana_spotreba_graf": [0.0, 0.06, 0.14, 0.21],
        }
    )

    result = prepare_comparison_overlay_df(frame)

    assert result["srovnavaci_spotreba"].tolist() == [0.0, 0.06, 0.08, 0.07]
    assert result["srovnavaci_spotreba_trend"].tolist() == [0.07, 0.06, 0.08, 0.07]


def test_prepare_comparison_overlay_uses_visible_comparison_rows_only():
    frame = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-10-01 00:00:00",
                    "2026-10-01 00:15:00",
                    "2026-10-01 00:30:00",
                ]
            ),
            "srovnavaci_spotreba": [0.06, 99.0, 0.06],
            "srovnavaci_kumulovana_spotreba_graf": [0.06, None, 0.12],
        }
    )

    result = prepare_comparison_overlay_df(frame)

    assert result["date"].tolist() == [
        pd.Timestamp("2026-10-01 00:00:00"),
        pd.Timestamp("2026-10-01 00:30:00"),
    ]
    assert result["srovnavaci_spotreba"].tolist() == [0.06, 0.06]
    assert result["srovnavaci_spotreba_trend"].tolist() == [0.06, 0.06]


def test_load_prediction_profiles_preserves_unavailable_metadata(monkeypatch):
    monkeypatch.setattr(
        vodomery_shared,
        "require_dashboard_api_token",
        lambda: "token",
    )
    monkeypatch.setattr(
        vodomery_shared,
        "api_get_vodomery_prediction_profiles",
        lambda *args, **kwargs: {
            "prediction_available": False,
            "availability_status": "unavailable",
            "availability_reason": "insufficient_history",
            "rows": [],
        },
    )

    frame = vodomery_shared.load_prediction_profiles.__wrapped__(
        "NEW_V1",
        ("NEW_V1",),
        False,
        datetime.date(2026, 7, 27),
        datetime.date(2026, 8, 2),
    )

    assert frame.empty
    assert frame.attrs == {
        "prediction_available": False,
        "availability_status": "unavailable",
        "availability_reason": "insufficient_history",
    }


def test_apply_prediction_profiles_uses_profile_valid_for_each_week():
    measurements = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2026-01-05 02:00:00",
                    "2026-01-12 02:00:00",
                    "2026-01-19 02:00:00",
                ]
            ),
            "interval_minutes": [15, 15, 15],
            "day_of_week": [0, 0, 0],
            "slot": [8, 8, 8],
        }
    )
    profiles = pd.DataFrame(
        {
            "interval_minutes": [15, 15],
            "day_of_week": [0, 0],
            "slot": [8, 8],
            "expected_mean": [1.0, 2.0],
            "model_version": [1, 2],
            "valid_from": pd.to_datetime(["2026-01-05", "2026-01-12"]),
            "valid_to": pd.to_datetime(["2026-01-12", "2026-01-19"]),
        }
    )

    result = apply_prediction_profiles(measurements, profiles)

    assert result["ocekavana_spotreba"].tolist()[:2] == [1.0, 2.0]
    assert pd.isna(result["ocekavana_spotreba"].iloc[2])
    assert result["model_version"].tolist()[:2] == [1.0, 2.0]
    assert pd.isna(result["model_version"].iloc[2])
    assert pd.isna(result["ocekavana_kumulovana_spotreba"].iloc[2])


def test_apply_prediction_profiles_preserves_current_profile_compatibility():
    measurements = pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-01-05 02:00:00"]),
            "interval_minutes": [15],
            "day_of_week": [0],
            "slot": [8],
        }
    )
    profiles = pd.DataFrame(
        {
            "interval_minutes": [15],
            "day_of_week": [0],
            "slot": [8],
            "expected_mean": [1.5],
            "model_version": [3],
        }
    )

    result = apply_prediction_profiles(measurements, profiles)

    assert result["ocekavana_spotreba"].tolist() == [1.5]
    assert result["model_version"].tolist() == [3]


def test_build_period_prediction_covers_complete_selected_week():
    period_start = datetime.datetime(2026, 7, 27)
    period_end = datetime.datetime(2026, 8, 3)
    profiles = pd.DataFrame(
        [
            {
                "interval_minutes": 720,
                "day_of_week": day_of_week,
                "slot": slot,
                "expected_mean": float(day_of_week + 1),
                "valid_from": period_start,
                "valid_to": period_end,
            }
            for day_of_week in range(7)
            for slot in (0, 1)
        ]
    )

    prediction = build_period_prediction(
        profiles,
        start_date=datetime.date(2026, 7, 27),
        end_date=datetime.date(2026, 8, 2),
        frequency="D",
    )

    assert prediction["date"].dt.date.tolist() == [
        datetime.date(2026, 7, 27) + datetime.timedelta(days=offset)
        for offset in range(7)
    ]
    assert prediction["ocekavana_spotreba"].tolist() == [
        2.0,
        4.0,
        6.0,
        8.0,
        10.0,
        12.0,
        14.0,
    ]
    assert prediction["ocekavana_kumulovana_spotreba"].tolist() == [
        2.0,
        6.0,
        12.0,
        20.0,
        30.0,
        42.0,
        56.0,
    ]


def test_build_period_prediction_resolves_overlapping_period_to_latest_start():
    profiles = pd.DataFrame(
        [
            {
                "interval_minutes": 60,
                "day_of_week": 0,
                "slot": 8,
                "expected_mean": 99.0,
                "valid_from": datetime.datetime(2026, 7, 20, 4, 10),
                "valid_to": datetime.datetime(2026, 7, 27, 9, 0),
            },
            {
                "interval_minutes": 60,
                "day_of_week": 0,
                "slot": 8,
                "expected_mean": 1.5,
                "valid_from": datetime.datetime(2026, 7, 27),
                "valid_to": datetime.datetime(2026, 8, 3),
            },
        ]
    )

    prediction = build_period_prediction(
        profiles,
        start_date=datetime.date(2026, 7, 27),
        end_date=datetime.date(2026, 7, 27),
        frequency="h",
    )

    assert prediction[["date", "ocekavana_spotreba"]].to_dict(
        orient="records"
    ) == [
        {
            "date": pd.Timestamp("2026-07-27 08:00:00"),
            "ocekavana_spotreba": 1.5,
        }
    ]


def test_complete_current_snapshot_excludes_older_partial_overlap():
    profiles = pd.DataFrame(
        [
            {
                "interval_minutes": 60,
                "day_of_week": 0,
                "slot": 0,
                "expected_mean": 99.0,
                "valid_from": datetime.datetime(2026, 7, 20, 4, 10),
                "valid_to": datetime.datetime(2026, 7, 27, 4, 10),
            },
            {
                "interval_minutes": 60,
                "day_of_week": 0,
                "slot": 0,
                "expected_mean": 1.5,
                "valid_from": datetime.datetime(2026, 7, 27),
                "valid_to": datetime.datetime(2026, 8, 3),
            },
        ]
    )

    selected = select_prediction_profiles_for_range(
        profiles,
        start_date=datetime.date(2026, 7, 27),
        end_date=datetime.date(2026, 8, 2),
    )

    assert len(selected) == 1
    assert selected.iloc[0]["expected_mean"] == 1.5
    assert selected.iloc[0]["valid_from"] == pd.Timestamp("2026-07-27 00:00:00")


def test_complete_snapshot_selection_accepts_mixed_api_datetime_precision():
    profiles = pd.DataFrame(
        [
            {
                "interval_minutes": 60,
                "day_of_week": 0,
                "slot": 0,
                "expected_mean": 99.0,
                "valid_from": "2026-07-20T04:10:05.081179",
                "valid_to": "2026-07-27T04:10:05.081179",
            },
            {
                "interval_minutes": 60,
                "day_of_week": 0,
                "slot": 0,
                "expected_mean": 1.5,
                "valid_from": "2026-07-27T00:00:00",
                "valid_to": "2026-08-03T00:00:00",
            },
        ]
    )

    selected = select_prediction_profiles_for_range(
        profiles,
        start_date=datetime.date(2026, 7, 27),
        end_date=datetime.date(2026, 8, 2),
    )

    assert len(selected) == 1
    assert selected.iloc[0]["expected_mean"] == 1.5
    assert selected.iloc[0]["valid_from"] == pd.Timestamp("2026-07-27 00:00:00")


def test_overview_uses_complete_period_prediction_as_separate_series():
    source = VODOMERY_OVERVIEW_PAGE.read_text(encoding="utf-8")

    assert "prediction_df = build_period_prediction(" in source
    assert "measurements_df = apply_prediction_layer(" not in source
    assert "render_graph_legend(not prediction_df.empty)" in source


def test_branch_overview_shows_l_v1_legend_only_for_scvk_he_branch():
    source = VODOMERY_BRANCH_OVERVIEW_PAGE.read_text(encoding="utf-8")

    assert "def render_branch_legend(*, show_comparison_meter: bool = False)" in source
    assert 'legend_items.insert(3, ("#16a34a", "L_V1 za SČVK_HE", ""))' in source
    assert 'render_branch_legend(show_comparison_meter=branch_data.get("key") == "SCVK_HE")' in source
    assert 'if branch_data.get("key") == "SCVK_HE":' in source


def test_branch_overview_renders_branch_reconnection_note_in_device_share_labels():
    source = VODOMERY_BRANCH_OVERVIEW_PAGE.read_text(encoding="utf-8")

    assert '"branch_reconnection_note" not in chart_data.columns' in source
    assert 'getattr(row, "branch_reconnection_note", "")' in source
    assert 'escape(reconnection_note)' in source


def test_overview_detail_table_matches_plynomery_user_columns():
    source = VODOMERY_OVERVIEW_PAGE.read_text(encoding="utf-8")

    for label in (
        '"Vodoměr"',
        '"Sériové číslo"',
        '"Objem"',
        '"Spotřeba"',
        '"Kumulovaná spotřeba"',
        '"Platná data"',
        '"Počet resetů"',
    ):
        assert label in source
    assert '"Ocekavana spotreba"' not in source
    assert '"Synteticka data"' not in source
    assert 'st.subheader("Data")' in source
