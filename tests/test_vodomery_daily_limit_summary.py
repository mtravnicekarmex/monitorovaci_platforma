from datetime import date
from decimal import Decimal

from moduly.mereni.vodomery.reporting.daily_limit_summary import summarize_period_limit_rows


def test_period_summary_separates_exceedances_unevaluable_and_missing_days():
    rows = [
        {"report_date": date(2026, 10, 1), "branch_key": "SCVK_HE", "status": "exceeded", "exceedance": Decimal("2.250")},
        {"report_date": date(2026, 10, 2), "branch_key": "SCVK_HE", "status": "exceeded", "exceedance": Decimal("1.125")},
        {"report_date": date(2026, 10, 3), "branch_key": "SCVK_HE", "status": "unevaluable", "exceedance": None},
        {"report_date": date(2026, 10, 1), "branch_key": "SCVK_DV", "status": "within_limit", "exceedance": Decimal(0)},
    ]
    summaries = summarize_period_limit_rows(date(2026, 10, 1), date(2026, 10, 5), ("SCVK_HE", "SCVK_DV"), rows)

    hecht = summaries["SCVK_HE"]
    assert hecht.exceeded_count == 2
    assert hecht.total_excess == Decimal("3.375")
    assert (hecht.maximum_date, hecht.maximum_excess) == (date(2026, 10, 1), Decimal("2.250"))
    assert (hecht.unevaluable_count, hecht.missing_count) == (2, 1)
    assert (summaries["SCVK_DV"].exceeded_count, summaries["SCVK_DV"].unevaluable_count) == (0, 3)
