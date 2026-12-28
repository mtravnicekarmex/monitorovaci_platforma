"""Read-only, bounded water evidence for later human-reviewed interpretation."""
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from core.db.connect import ENGINE_PG
from local_monitoring_agents import consumption
from moduly.mereni.vodomery.database.models import (
    VodomeryAlertDelivery, VodomeryAlertRule, VodomeryDailyLimitEvaluation,
)
from moduly.mereni.vodomery.vodomery_prediction import get_runtime_model_version


def _time(value):
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=consumption.PRAGUE)
    return value.astimezone(timezone.utc).isoformat()


def build_evidence(events, rules, deliveries, rows, *, checked_at, model_version, report_date, prediction,
                   branch_configs=None, history_rows=None, trends=None, model_context=None, event_histories=None,
                   historical_baselines=None):
    """Project already fetched source records; aliases are local to this package."""
    if checked_at.tzinfo is None or checked_at.utcoffset() is None:
        raise ValueError("aware checked_at required")
    if len(events) > 500 or len(rules) > 500 or len(deliveries) > 2000 or len(rows) > 100:
        raise ValueError("evidence limit exceeded")
    events = sorted((e for e in events if e.model_version == model_version), key=lambda e: e.id)
    meter_alias = {key: f"meter-{i}" for i, key in enumerate(sorted({e.identifikace for e in events}), 1)}
    configs = sorted(branch_configs or (), key=lambda c: c.key)
    if len(configs) > 100 or (history_rows is not None and len(history_rows) > 10000):
        raise ValueError("branch evidence limit exceeded")
    aliases = {c.key: f"branch-{i}" for i, c in enumerate(configs, 1)}
    if len(aliases) != len(configs):
        raise ValueError("duplicate branch")
    if history_rows is not None:
        from services.api.services.vodomery import _resolve_branch_membership_from_history_at
    projected = []
    allowed_types = {"NIGHT_USAGE", "SPIKE", "LONG_LEAK", "SUSTAINED_HIGH_USAGE", "ZERO_FLOW", "EXPECTED_ZERO_USAGE"}
    for index, event in enumerate(events, 1):
        findings = consumption.evaluate_alerts([event], rules, deliveries, checked_at=checked_at)
        statuses = sorted({d.status for d in deliveries if d.event_id == event.id and d.status in {"PENDING", "SENT", "FAILED", "SKIPPED"}})
        moment = consumption._prague_wall_time(event.last_score_time) if event.last_score_time else None
        branches = []
        if history_rows is not None and moment is not None:
            for config in configs:
                if event.identifikace in _resolve_branch_membership_from_history_at(config.key, history_rows, moment):
                    branches.append({"branch": aliases[config.key], "role": "member"})
                if event.identifikace == config.billing_ident:
                    branches.append({"branch": aliases[config.key], "role": "billing_meter"})
        projected.append({
            "ref": f"event-{index}", "meter": meter_alias[event.identifikace],
            "branches": branches, "branch_at": _time(event.last_score_time),
            "branch_status": "matched" if branches else "unresolved",
            "consumption_trend": trends.get(event.identifikace) if trends is not None else None,
            "usual_behavior": (model_context.get((event.identifikace, moment), {"status": "missing"})
                               if model_context is not None and moment is not None else {"status": "unavailable"}),
            "model_comparison_over_event": (event_histories.get(event.id, {"status": "unavailable"})
                                            if event_histories is not None else {"status": "unavailable"}),
            "historical_baseline": (historical_baselines.get(event.id, {"status": "unavailable"})
                                    if historical_baselines is not None and event.is_active else None),
            "type": event.event_type if event.event_type in allowed_types else "unknown",
            "severity": event.severity if event.severity in {"LOW", "MEDIUM", "HIGH", "CRITICAL"} else "unknown",
            "active": bool(event.is_active), "start_at": _time(event.start_time),
            "last_score_at": _time(event.last_score_time), "resolved_at": _time(event.resolved_at),
            "duration_minutes": event.duration_minutes,
            "delivery_statuses": statuses, "rule_findings": sorted({f["reason"] for f in findings}),
            "rule_findings_basis": "current_rules_historical_state_unverified",
        })
    by_branch = {row.branch_key: row for row in rows}
    if len(by_branch) != len(rows):
        raise ValueError("duplicate daily branch")
    if any(getattr(row, "report_date", report_date) != report_date for row in rows):
        raise ValueError("daily report date mismatch")
    daily = []
    keys = sorted(set(by_branch) | set(aliases))
    for index, key in enumerate(keys, 1):
        row = by_branch.get(key)
        daily.append({"ref": f"daily-{index}", "branch": aliases.get(key),
                      "expected": key in aliases if branch_configs is not None else None,
                      "status": "missing" if row is None else (row.status if row.status in {"within_limit", "exceeded", "unevaluable"} else "unknown"),
                      "evaluated_at": _time(row.evaluated_at) if row is not None else None,
                      "prediction_error_available": row.prediction_absolute_error_percent is not None if row is not None else False})
    gaps = ["historical_rule_state_unavailable"]
    if any(item["usual_behavior"]["status"] != "available" for item in projected):
        gaps.append("model_context_incomplete")
    if any(item["model_comparison_over_event"]["status"] != "complete" for item in projected):
        gaps.append("event_model_history_incomplete")
    if any(item["active"] and (item["historical_baseline"] is None or item["historical_baseline"]["status"] != "available") for item in projected):
        gaps.append("historical_baseline_unavailable")
    if branch_configs is None:
        gaps.append("expected_daily_branches_not_checked")
    elif any(item["status"] == "missing" for item in daily):
        gaps.append("daily_results_missing")
    if trends is None or any(item["consumption_trend"] is None or item["consumption_trend"]["status"] != "complete" for item in projected):
        gaps.append("measurement_trend_unavailable")
    if history_rows is None or any(not item["branches"] for item in projected):
        gaps.append("event_branch_mapping_incomplete")
    if any(item["branch"] is None for item in daily):
        gaps.append("daily_branch_mapping_incomplete")
    return {"contract_version": 7, "domain": "water", "observed_at": _time(checked_at),
            "active_model_version": model_version, "report_date": report_date.isoformat(),
            "daily_expected_basis": "current_report_configuration" if branch_configs is not None else "unavailable",
            "events": projected, "daily": daily,
            "prediction": {k: prediction.get(k) for k in ("status", "active_count", "last_checked_at")},
            "evidence_gaps": gaps,
            "delivery_note": "SENT means handed to sender, not recipient confirmation"}


def read_evidence(*, checked_at: datetime, report_date: date):
    """Fetch a current snapshot in a read-only transaction without persisting it."""
    with Session(ENGINE_PG) as session:
        session.execute(text("SET TRANSACTION READ ONLY"))
        version = get_runtime_model_version(session=session)
        cutoff = consumption._prague_wall_time(checked_at) - timedelta(hours=1)
        events = list(session.scalars(consumption._alert_event_query(version, cutoff)))
        rules = list(session.scalars(select(VodomeryAlertRule).where(VodomeryAlertRule.enabled.is_(True)).limit(501)))
        ids = [event.id for event in events]
        deliveries = list(session.scalars(select(VodomeryAlertDelivery).where(VodomeryAlertDelivery.event_id.in_(ids)).limit(2001))) if ids else []
        rows = list(session.scalars(select(VodomeryDailyLimitEvaluation).where(VodomeryDailyLimitEvaluation.report_date == report_date).limit(101)))
        from services.api.services.vodomery import BRANCH_DASHBOARD_CONFIGS, _load_branch_history_membership_rows
        from local_monitoring_agents.water_trends import read_trends
        from local_monitoring_agents.water_model_context import read_model_context, read_event_histories
        from local_monitoring_agents.water_historical_baseline import read_historical_baselines
        # Resolve membership at the latest event observation, independent of the
        # report day. A common alias only identifies the branch, not causation.
        event_times = [consumption._prague_wall_time(e.last_score_time) for e in events if e.last_score_time]
        history_rows = ()
        if event_times:
            start = datetime.combine(min(event_times).date(), time.min)
            end = datetime.combine(max(event_times).date() + timedelta(days=1), time.min)
            history_rows = _load_branch_history_membership_rows(
                session.connection(), branch_keys=(c.key for c in BRANCH_DASHBOARD_CONFIGS),
                start_dt=start, end_dt=end)
        return build_evidence(events, rules, deliveries, rows, checked_at=checked_at,
                              model_version=version, report_date=report_date,
                              prediction=consumption._prediction_summary(consumption.PREDICTION_FILE, observed_at=checked_at),
                              branch_configs=BRANCH_DASHBOARD_CONFIGS, history_rows=history_rows,
                              trends=read_trends(session.connection(), [e.identifikace for e in events], observed_at=checked_at),
                              model_context=read_model_context(session, events, model_version=version, observed_at=checked_at),
                              event_histories=read_event_histories(session, events, model_version=version, observed_at=checked_at),
                              historical_baselines=read_historical_baselines(session, events, model_version=version, observed_at=checked_at))
