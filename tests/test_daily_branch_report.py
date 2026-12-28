import datetime
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))

from moduly.mereni.vodomery.reporting import daily_branch_report as report_module


def test_daily_branch_report_hourly_chart_inputs_sum_15_minute_rows():
    frame = pd.DataFrame(
        [
            {
                "date": datetime.datetime(2026, 10, 1, 0, 0),
                "identifikace": "A_V1",
                "spotreba": 0.25,
            },
            {
                "date": datetime.datetime(2026, 10, 1, 0, 15),
                "identifikace": "A_V1",
                "spotreba": 0.5,
            },
            {
                "date": datetime.datetime(2026, 10, 1, 0, 30),
                "identifikace": "B_V1",
                "spotreba": 0.75,
            },
            {
                "date": datetime.datetime(2026, 10, 1, 0, 45),
                "identifikace": "B_V1",
                "spotreba": 1.0,
            },
            {
                "date": datetime.datetime(2026, 10, 1, 1, 0),
                "identifikace": "A_V1",
                "spotreba": 2.0,
            },
        ]
    )

    hourly = report_module._aggregate_branch_report_rows_to_hours(
        frame,
        value_columns=("spotreba",),
        group_columns=("identifikace",),
    )

    assert hourly.to_dict(orient="records") == [
        {
            "identifikace": "A_V1",
            "date": pd.Timestamp("2026-10-01 00:00:00"),
            "spotreba": 0.75,
        },
        {
            "identifikace": "A_V1",
            "date": pd.Timestamp("2026-10-01 01:00:00"),
            "spotreba": 2.0,
        },
        {
            "identifikace": "B_V1",
            "date": pd.Timestamp("2026-10-01 00:00:00"),
            "spotreba": 1.75,
        },
    ]


def test_build_daily_branch_report_computes_branch_metrics(monkeypatch):
    target_date = datetime.date(2026, 4, 15)
    raw_branch_payload = [
        {
            "key": "SCVK_HE",
            "title": "HECHT",
            "billing_ident": "SCVK_HE",
            "daily_limit": 20.0,
            "billing_start_value": 500.0,
            "billing_end_value": 511.0,
            "actual_total": 12.0,
            "expected_total": 14.0,
            "last_actual_timestamp": datetime.datetime(2026, 4, 15, 2, 0, 0),
            "hourly_rows": [
                {
                    "date": datetime.datetime(2026, 4, 15, 0, 0, 0),
                    "ocekavana_spotreba": 4.0,
                    "fakturacni_spotreba": 3.0,
                },
                {
                    "date": datetime.datetime(2026, 4, 15, 1, 0, 0),
                    "ocekavana_spotreba": 5.0,
                    "fakturacni_spotreba": 4.0,
                },
                {
                    "date": datetime.datetime(2026, 4, 15, 2, 0, 0),
                    "ocekavana_spotreba": 5.0,
                    "fakturacni_spotreba": 4.0,
                },
            ],
            "device_consumption_rows": [
                {
                    "identifikace": "A_V1",
                    "start_value": 100.0,
                    "end_value": 109.0,
                    "spotreba": 9.0,
                    "podil_procent": 75.0,
                    "ocekavana_spotreba": 8.0,
                },
                {
                    "identifikace": "B_V1",
                    "start_value": 50.0,
                    "end_value": 53.0,
                    "spotreba": 3.0,
                    "podil_procent": 25.0,
                    "ocekavana_spotreba": 6.0,
                },
            ],
            "device_hourly_rows": [
                {"date": datetime.datetime(2026, 4, 15, 0, 0, 0), "identifikace": "A_V1", "spotreba": 3.0},
                {"date": datetime.datetime(2026, 4, 15, 1, 0, 0), "identifikace": "A_V1", "spotreba": 4.0},
                {"date": datetime.datetime(2026, 4, 15, 2, 0, 0), "identifikace": "A_V1", "spotreba": 2.0},
                {"date": datetime.datetime(2026, 4, 15, 0, 0, 0), "identifikace": "B_V1", "spotreba": 1.0},
                {"date": datetime.datetime(2026, 4, 15, 1, 0, 0), "identifikace": "B_V1", "spotreba": 1.0},
                {"date": datetime.datetime(2026, 4, 15, 2, 0, 0), "identifikace": "B_V1", "spotreba": 1.0},
            ],
        }
    ]

    monkeypatch.setattr(report_module, "load_branch_day_overview", lambda *args, **kwargs: raw_branch_payload)

    report = report_module.build_daily_branch_report(
        target_date=target_date,
        generated_at=datetime.datetime(2026, 4, 16, 6, 0, 0),
    )

    assert report.target_date == target_date
    assert report.total_branch_count == 1
    branch = report.branches[0]
    assert branch.title == "HECHT"
    assert branch.billing_total == 11.0
    assert branch.remaining_to_limit == 9.0
    assert branch.difference_vs_billing == 1.0
    assert branch.actual_vs_billing_percent == 109.1
    assert branch.billing_row is not None
    assert branch.billing_row.identifikace == "SČVK vodoměr (SCVK_HE)"
    assert branch.billing_row.start_value == 500.0
    assert branch.billing_row.end_value == 511.0
    assert branch.billing_row.spotreba == 11.0
    assert branch.billing_row.night_consumption == 11.0
    assert branch.billing_row.ocekavana_spotreba == 14.0
    assert branch.billing_row.spotreba_ku_ocekavani_procent == 78.6
    assert branch.device_rows[0].identifikace == "A_V1"
    assert branch.device_rows[0].start_value == 100.0
    assert branch.device_rows[0].end_value == 109.0
    assert branch.device_rows[0].night_consumption == 9.0
    assert branch.device_rows[0].spotreba_ku_ocekavani_procent == 112.5
    assert branch.device_rows[1].night_consumption == 3.0
    assert "<svg" in branch.chart_svg

    html = report_module.build_daily_branch_report_html(report)
    assert "Denní report fakturačních vodoměrů" in html
    assert "margin: 10mm 8mm 10mm;" in html
    assert ".page-header {\n      display: none;" in html
    assert "padding-top: 11mm;" in html
    assert "margin-top: 7mm;" in html
    assert '<main class="report-content">' in html
    assert "Celková bilance větví" in html
    assert "Součet spotřeby SČVK vodoměrů" in html
    assert "Součet spotřeby všech odběrných míst" in html
    assert "Bilance po větvích" in html
    assert "Pokrytí vůči SČVK" in html
    assert "HECHT" in html
    assert "Součet spotřeby vs. fakturační vodoměr" in html
    assert "SČVK vodoměr (SCVK_HE)" in html
    assert "Noční odběr" in html
    assert "Do limitu SČVK" in html
    assert "<div class='branch-meta'>Fakturační vodoměr: <strong>SCVK_HE</strong></div><div class='branch-meta'>Denní limiít: <strong>20.000 m³</strong></div>" in html
    assert "<div class='metric-value'>9.000 m³</div>" in html
    assert "SPOTŘEBA SČVK" in html
    assert "-14%" in html
    assert "Odchylka +9.1 %" in html
    assert "Pokrytí 109.1 %" in html
    assert "Odchylky" in html
    assert "Na 1 vodoměr / den" in html
    assert "Na 1 vodoměr / hodinu" in html
    assert "Počáteční stav" in html
    assert "Konečný stav" in html
    assert "100.000 m³" in html
    assert "109.000 m³" in html
    assert "500.000 m³" in html
    assert "511.000 m³" in html
    assert "14.000 m³" in html
    assert "78.6 %" in html
    assert "11.000 m³" in html
    assert "+0.500 m³" in html
    assert "+0.021 m³" in html
    assert "stroke='#f97316'" in html
    assert "chart-line-legend" in html
    assert ">SČVK<" in html
    assert ">Predikce<" in html
    assert "branch-table-separator" in html
    assert "Graf spotřeby větve" not in html
    assert "Odběrná místa" not in html
    assert "chart-legend" not in html
    assert "Barevná plocha:" not in html
    assert "Rozpočítání spotřeby podružných vodoměrů" not in html
    assert "Skutečná data do:" not in html
    assert "data:image/png;base64" in html
    assert ".branch-table thead th.numeric" in html


def test_build_daily_branch_report_marks_missing_prediction_unavailable(monkeypatch):
    target_date = datetime.date(2026, 4, 15)
    raw_branch_payload = [
        {
            "key": "SCVK_HE",
            "title": "HECHT",
            "billing_ident": "SCVK_HE",
            "daily_limit": 20.0,
            "billing_start_value": 500.0,
            "billing_end_value": 503.0,
            "actual_total": 3.0,
            "expected_total": None,
            "last_actual_timestamp": datetime.datetime(2026, 4, 15, 1, 0, 0),
            "hourly_rows": [
                {
                    "date": datetime.datetime(2026, 4, 15, 0, 0, 0),
                    "ocekavana_spotreba": None,
                    "fakturacni_spotreba": 1.0,
                },
                {
                    "date": datetime.datetime(2026, 4, 15, 1, 0, 0),
                    "ocekavana_spotreba": None,
                    "fakturacni_spotreba": 2.0,
                },
            ],
            "device_consumption_rows": [
                {
                    "identifikace": "A_V1",
                    "start_value": 100.0,
                    "end_value": 103.0,
                    "spotreba": 3.0,
                    "podil_procent": 100.0,
                    "ocekavana_spotreba": None,
                },
            ],
            "device_hourly_rows": [
                {"date": datetime.datetime(2026, 4, 15, 0, 0, 0), "identifikace": "A_V1", "spotreba": 1.0},
                {"date": datetime.datetime(2026, 4, 15, 1, 0, 0), "identifikace": "A_V1", "spotreba": 2.0},
            ],
        }
    ]

    monkeypatch.setattr(report_module, "load_branch_day_overview", lambda *args, **kwargs: raw_branch_payload)

    report = report_module.build_daily_branch_report(
        target_date=target_date,
        generated_at=datetime.datetime(2026, 4, 16, 6, 0, 0),
    )

    branch = report.branches[0]
    assert branch.expected_total is None
    assert branch.billing_row is not None
    assert branch.billing_row.ocekavana_spotreba is None
    assert branch.device_rows[0].ocekavana_spotreba is None
    assert "Predikce: Nedostupné" in branch.chart_svg
    assert "stroke='#cbd5e1'" not in branch.chart_svg

    html = report_module.build_daily_branch_report_html(report)
    assert "Nedostupné" in html
    assert "Predikce: Nedostupné" in html


def test_build_daily_branch_report_email_body_contains_total_row():
    report = report_module.DailyBranchReport(
        generated_at=datetime.datetime(2026, 4, 16, 6, 0, 0),
        target_date=datetime.date(2026, 4, 15),
        branches=(
            report_module.BranchDailyReportSection(
                key="SCVK_HE",
                title="HECHT",
                billing_ident="SCVK_HE",
                actual_total=12.0,
                expected_total=14.0,
                daily_limit=20.0,
                remaining_to_limit=8.0,
                billing_total=11.0,
                difference_vs_billing=1.0,
                actual_vs_billing_percent=109.1,
                last_actual_timestamp=datetime.datetime(2026, 4, 15, 23, 0, 0),
                device_rows=(),
                chart_svg="<svg></svg>",
            ),
            report_module.BranchDailyReportSection(
                key="SCVK_DV",
                title="DOKTOR voda",
                billing_ident="SCVK_DV",
                actual_total=8.5,
                expected_total=9.0,
                daily_limit=10.0,
                remaining_to_limit=1.5,
                billing_total=7.25,
                difference_vs_billing=1.25,
                actual_vs_billing_percent=117.2,
                last_actual_timestamp=datetime.datetime(2026, 4, 15, 23, 0, 0),
                device_rows=(),
                chart_svg="<svg></svg>",
            ),
        ),
    )

    body = report_module._build_report_email_body(report, "Denni report vodomeru - 15.04.2026.pdf")

    assert "<strong>Celkem</strong>" in body
    assert "20.500 m³" in body
    assert "18.250 m³" in body
    assert "+2.250 m³" in body


def test_build_daily_branch_report_pdf_header_template(monkeypatch):
    report = report_module.DailyBranchReport(
        generated_at=datetime.datetime(2026, 4, 16, 6, 0, 0),
        target_date=datetime.date(2026, 4, 15),
        branches=(),
    )
    monkeypatch.setattr(report_module, "_load_image_data_uri", lambda path: "data:image/png;base64,TEST")

    header_template = report_module._build_pdf_header_template(report)

    assert "data:image/png;base64,TEST" in header_template
    assert "Denní report" in header_template
    assert "fakturačních vodoměrů" in header_template
    assert "15.04.2026" in header_template
    assert "pdf-header-table" in header_template
    assert "pdf-header-rule" in header_template


def test_render_daily_branch_report_pdf_uses_repeating_header(monkeypatch):
    report = report_module.DailyBranchReport(
        generated_at=datetime.datetime(2026, 4, 16, 6, 0, 0),
        target_date=datetime.date(2026, 4, 15),
        branches=(),
    )
    pdf_call = {}

    class FakePage:
        def set_content(self, html, wait_until=None):
            pdf_call["html"] = html
            pdf_call["wait_until"] = wait_until

        def emulate_media(self, media=None):
            pdf_call["media"] = media

        def pdf(self, **kwargs):
            pdf_call["kwargs"] = kwargs
            return b"%PDF-1.4"

    class FakeBrowser:
        def __init__(self):
            self.page = FakePage()

        def new_page(self):
            return self.page

        def close(self):
            pdf_call["closed"] = True

    class FakePlaywrightContext:
        def __enter__(self):
            return SimpleNamespace(
                chromium=SimpleNamespace(
                    launch=lambda headless=True: FakeBrowser()
                )
            )

        def __exit__(self, exc_type, exc, tb):
            return False

    monkeypatch.setattr(report_module, "_load_playwright_api", lambda: (lambda: FakePlaywrightContext()))
    monkeypatch.setattr(report_module, "_load_image_data_uri", lambda path: "data:image/png;base64,TEST")

    pdf_bytes = report_module.render_daily_branch_report_pdf(report)

    assert pdf_bytes == b"%PDF-1.4"
    assert pdf_call["wait_until"] == "load"
    assert pdf_call["media"] == "screen"
    assert pdf_call["kwargs"] == {
        "format": "A4",
        "print_background": True,
        "display_header_footer": True,
        "header_template": report_module._build_pdf_header_template(report),
        "footer_template": "<div></div>",
        "margin": {"top": "38mm", "right": "8mm", "bottom": "10mm", "left": "8mm"},
    }
    assert pdf_call["closed"] is True


def test_send_daily_vodomery_branch_report_sends_pdf_attachment(monkeypatch):
    sent_messages = []
    rendered_html = []
    steps = []
    report = report_module.DailyBranchReport(
        generated_at=datetime.datetime(2026, 4, 16, 6, 0, 0),
        target_date=datetime.date(2026, 4, 15),
        branches=(
            report_module.BranchDailyReportSection(
                key="SCVK_HE",
                title="HECHT",
                billing_ident="SCVK_HE",
                actual_total=12.0,
                expected_total=14.0,
                daily_limit=20.0,
                remaining_to_limit=8.0,
                billing_total=11.0,
                difference_vs_billing=1.0,
                actual_vs_billing_percent=109.1,
                last_actual_timestamp=datetime.datetime(2026, 4, 15, 23, 0, 0),
                device_rows=(),
                chart_svg="<svg></svg>",
            ),
        ),
    )

    monkeypatch.setattr(report_module, "build_daily_branch_report", lambda **kwargs: report)
    def fake_evaluate(day, branches, *, areal_prediction_by_branch):
        steps.append("evaluate_and_store")
        assert areal_prediction_by_branch == {"SCVK_HE": (14.0, 12.0)}
        return {"SCVK_HE": report_module.DailyLimitEvaluation(
            day, "SCVK_HE", "unevaluable", Decimal("20.000"), None, None, "incomplete_scvk_measurement"
        )}
    monkeypatch.setattr(report_module, "evaluate_and_store_daily_limits", fake_evaluate)
    def fake_render(current_report):
        steps.append("render")
        rendered_html.append(report_module.build_daily_branch_report_html(current_report))
        return b"%PDF-1.4"
    monkeypatch.setattr(report_module, "render_daily_branch_report_pdf", fake_render)
    def fake_send(**kwargs):
        steps.append("send")
        sent_messages.append(kwargs)
    monkeypatch.setattr(report_module, "send_email_outlook", fake_send)
    monkeypatch.setattr(report_module, "_load_recipients", lambda: ("branch@armex.cz",))
    monkeypatch.setattr(report_module, "_resolve_sender_alias", lambda: "Monitoring")

    result = report_module.send_daily_vodomery_branch_report()

    assert result == {
        "title": "Vodomery | denni report fakturacnich vodomeru | 15.04.2026",
        "recipient_count": 1,
        "recipients": ("branch@armex.cz",),
        "target_date": "2026-04-15",
        "branch_count": 1,
        "pdf_filename": "Denni report vodomeru - 15.04.2026.pdf",
        "pdf_size_bytes": 8,
    }
    assert len(sent_messages) == 1
    assert steps == ["evaluate_and_store", "render", "send"]
    assert "Poznámka: Překročení denního limitu nelze vyhodnotit" in rendered_html[0]
    assert "Nelze vyhodnotit" in rendered_html[0]
    assert sent_messages[0]["email_receiver"] == "branch@armex.cz"
    assert sent_messages[0]["subject"] == "Vodomery | denni report fakturacnich vodomeru | 15.04.2026"
    assert sent_messages[0]["sender_alias"] == "Monitoring"
    assert sent_messages[0]["is_html"] is True
    assert "HECHT" in sent_messages[0]["body"]
    assert sent_messages[0]["attachments"] == [
        ("Denni report vodomeru - 15.04.2026.pdf", b"%PDF-1.4", "application", "pdf")
    ]


def test_send_daily_vodomery_branch_report_skips_when_no_sendable_recipients(monkeypatch):
    build_calls = []
    sent_messages = []

    monkeypatch.setattr(report_module, "_load_recipients", lambda: ())
    monkeypatch.setattr(
        report_module,
        "build_daily_branch_report",
        lambda **kwargs: build_calls.append(kwargs),
    )
    monkeypatch.setattr(report_module, "send_email_outlook", lambda **kwargs: sent_messages.append(kwargs))

    result = report_module.send_daily_vodomery_branch_report(
        target_date=datetime.date(2026, 4, 15),
    )

    assert result == {
        "title": "Vodomery | denni report fakturacnich vodomeru | 15.04.2026",
        "recipient_count": 0,
        "recipients": (),
        "target_date": "2026-04-15",
        "branch_count": 0,
        "pdf_filename": "Denni report vodomeru - 15.04.2026.pdf",
        "pdf_size_bytes": 0,
        "skipped": True,
        "skip_reason": "no_sendable_recipients",
    }
    assert build_calls == []
    assert sent_messages == []
