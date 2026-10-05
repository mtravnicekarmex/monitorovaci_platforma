from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace

import pytest

from moduly.mereni.kalorimetry.database import outlier_reviews as kalorimetry_reviews
from moduly.mereni.plynomery.database import outlier_reviews as plynomery_reviews
from moduly.mereni.vodomery.database import outlier_reviews as vodomery_reviews


class _ScalarResult:
    def all(self) -> list[object]:
        return []


class _ExecuteResult:
    def scalars(self) -> _ScalarResult:
        return _ScalarResult()


class _FakeSession:
    def __init__(self) -> None:
        self.execute_count = 0
        self.commit_count = 0
        self.refresh_count = 0
        self.row = SimpleNamespace(
            id=123,
            identifikace="TEST",
            date=datetime(2026, 9, 21, 8, 0, 0),
            zdroj="AREAL",
            source_recid=1,
            seriove_cislo="SER",
            interval_minutes=15,
            detection_kind="NORMAL_DELTA",
            current_objem=100.0,
            baseline_objem=1.0,
            baseline_date=datetime(2026, 9, 21, 7, 45, 0),
            candidate_delta=99.0,
            threshold_delta=10.0,
            sample_size=48,
            median_delta=1.0,
            p90_delta=2.0,
            p99_delta=3.0,
            std_delta=1.0,
            review_status="PENDING",
            review_note=None,
            reviewed_by=None,
            reviewed_at=None,
            created_at=datetime(2026, 9, 21, 8, 0, 1),
        )

    def __enter__(self) -> "_FakeSession":
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def execute(self, *_args, **_kwargs) -> _ExecuteResult:
        self.execute_count += 1
        return _ExecuteResult()

    def get(self, *_args, **_kwargs) -> object:
        return self.row

    def commit(self) -> None:
        self.commit_count += 1

    def refresh(self, *_args, **_kwargs) -> None:
        self.refresh_count += 1


@pytest.mark.parametrize(
    ("module", "ensure_name"),
    [
        (vodomery_reviews, "ensure_vodomery_outlier_review_table"),
        (plynomery_reviews, "ensure_plynomery_outlier_review_table"),
        (kalorimetry_reviews, "ensure_kalorimetry_outlier_review_table"),
    ],
)
def test_outlier_review_helpers_do_not_run_ddl_ensure_inside_supplied_session(
    monkeypatch: pytest.MonkeyPatch,
    module,
    ensure_name: str,
) -> None:
    def fail_if_called() -> None:
        raise AssertionError("DDL ensure must not run through a second connection inside an active session")

    monkeypatch.setattr(module, ensure_name, fail_if_called)
    session = _FakeSession()
    key = ("TEST", datetime(2026, 9, 21, 8, 0, 0), "AREAL")
    row = {
        "identifikace": key[0],
        "date": key[1],
        "zdroj": key[2],
        "source_recid": 1,
        "seriove_cislo": "SER",
        "interval_minutes": 15,
        "detection_kind": "NORMAL_DELTA",
        "current_objem": 100.0,
        "baseline_objem": 1.0,
        "baseline_date": datetime(2026, 9, 21, 7, 45, 0),
        "candidate_delta": 99.0,
        "threshold_delta": 10.0,
        "sample_size": 48,
        "median_delta": 1.0,
        "p90_delta": 2.0,
        "p99_delta": 3.0,
        "std_delta": 1.0,
    }

    assert module.load_outlier_review_ids_by_keys([key], session=session) == {}
    assert module.upsert_outlier_review_candidates([row], session=session) == 1
    assert session.execute_count == 2


@pytest.mark.parametrize(
    ("module", "ensure_name"),
    [
        (vodomery_reviews, "ensure_vodomery_outlier_review_table"),
        (plynomery_reviews, "ensure_plynomery_outlier_review_table"),
        (kalorimetry_reviews, "ensure_kalorimetry_outlier_review_table"),
    ],
)
def test_outlier_review_dashboard_read_and_update_do_not_run_ddl_ensure(
    monkeypatch: pytest.MonkeyPatch,
    module,
    ensure_name: str,
) -> None:
    def fail_if_called() -> None:
        raise AssertionError("Dashboard review operations must not run DDL ensure during normal requests")

    session = _FakeSession()
    monkeypatch.setattr(module, ensure_name, fail_if_called)
    monkeypatch.setattr(module, "Session", lambda *_args, **_kwargs: session)

    assert module.list_outlier_reviews(review_status="PENDING") == []
    updated = module.update_outlier_review(123, review_status="CONFIRMED_OUTLIER", actor="tester")

    assert updated["id"] == 123
    assert updated["review_status"] == "CONFIRMED_OUTLIER"
    assert session.execute_count == 1
    assert session.commit_count == 1
    assert session.refresh_count == 1


def test_vodomery_next_baseline_fallback_reads_areal_source_from_mssql(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured_binds: list[object] = []

    class _SourceExecuteResult:
        def first(self) -> SimpleNamespace:
            return SimpleNamespace(
                objem=42.5,
                date=datetime(2026, 9, 21, 8, 20, 0),
            )

    class _SourceSession:
        def __init__(self, bind, **_kwargs) -> None:
            captured_binds.append(bind)

        def __enter__(self) -> "_SourceSession":
            return self

        def __exit__(self, *_args: object) -> None:
            return None

        def execute(self, *_args, **_kwargs) -> _SourceExecuteResult:
            return _SourceExecuteResult()

    monkeypatch.setattr(vodomery_reviews, "Session", _SourceSession)

    next_objem, next_date = vodomery_reviews._load_next_baseline_from_source(
        SimpleNamespace(
            identifikace="A_V1",
            zdroj="AREAL",
            date=datetime(2026, 9, 21, 8, 0, 0),
        )
    )

    assert captured_binds == [vodomery_reviews.ENGINE_MS]
    assert next_objem == pytest.approx(42.5)
    assert next_date == datetime(2026, 9, 21, 8, 20, 0)
