"""Database invariants for the prepared daily water-limit evaluation table."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError

from moduly.mereni.vodomery.database.models import VodomeryDailyLimitEvaluation
from moduly.mereni.vodomery.reporting.daily_limit_evaluation import DailyLimitEvaluation, with_areal_prediction


def test_areal_prediction_error_uses_same_branch_daily_values():
    result = DailyLimitEvaluation(date(2026, 11, 4), "branch", "within_limit", Decimal("20"), Decimal("10"), Decimal("0"), None)
    measured = with_areal_prediction(result, predicted=Decimal("9.000"), actual=Decimal("10.000"))
    assert measured.prediction_absolute_error_percent == Decimal("10.000")
    assert measured.predicted_areal_consumption == Decimal("9.000")
    assert measured.actual_areal_consumption == Decimal("10.000")
    assert with_areal_prediction(result, predicted=0, actual=0).prediction_absolute_error_percent is None
    assert with_areal_prediction(result, predicted=None, actual=10).prediction_absolute_error_percent is None


def test_daily_limit_evaluation_table_rejects_invalid_results():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.exec_driver_sql("ATTACH DATABASE ':memory:' AS monitoring")
        VodomeryDailyLimitEvaluation.__table__.create(conn)

        branch_number = 0

        def insert(status, consumption, exceedance, reason=None):
            nonlocal branch_number
            branch_number += 1
            conn.execute(VodomeryDailyLimitEvaluation.__table__.insert().values(
                report_date=date(2026, 11, 4),
                branch_key=f"branch_{branch_number}",
                status=status,
                daily_limit=Decimal("20.000"),
                scvk_consumption=consumption,
                exceedance=exceedance,
                reason_code=reason,
            ))

        insert("within_limit", Decimal("20.000"), Decimal("0.000"))
        insert("exceeded", Decimal("21.250"), Decimal("1.250"))
        insert("unevaluable", None, None, "incomplete_scvk_measurement")

        with pytest.raises(IntegrityError):
            conn.execute(VodomeryDailyLimitEvaluation.__table__.insert().values(
                report_date=date(2026, 11, 5), branch_key="bad_prediction",
                status="within_limit", daily_limit=Decimal("20"),
                scvk_consumption=Decimal("10"), exceedance=Decimal("0"),
                prediction_absolute_error_percent=Decimal("10"),
            ))

        with pytest.raises(IntegrityError):
            insert("invalid", Decimal("20.000"), Decimal("0.000"))
        with pytest.raises(IntegrityError):
            insert("exceeded", Decimal("21.250"), Decimal("1.000"))
        with pytest.raises(IntegrityError):
            insert("within_limit", Decimal("21.250"), Decimal("0.000"))
        with pytest.raises(IntegrityError):
            insert("unevaluable", None, None)

    engine.dispose()
