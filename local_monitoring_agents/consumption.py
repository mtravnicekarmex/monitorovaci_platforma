"""Read-only water alert supervision with agent-owned, bounded state.

The domain evaluator is deliberately separate from the scheduler and delivery
code so other meter types can supply their own normalized evidence later.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import tempfile
from zoneinfo import ZoneInfo

from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from core.db.connect import ENGINE_PG
from local_monitoring_agents.consumption_core import merge_check_state
from local_monitoring_agents.schedule import LOCAL_AGENT_STATE_STALE_AFTER_SECONDS
from moduly.mereni.vodomery.alerting.service import _rule_matches_event
from moduly.mereni.vodomery.database.models import (
    VodomeryAlertDelivery,
    VodomeryAlertRule,
    VodomeryAnomalyEvent,
    VodomeryDailyLimitEvaluation,
)
from moduly.mereni.vodomery.vodomery_prediction import get_runtime_model_version
from monitoring_agent.store import StateWriterLock


AGENT_KEY = "water_consumption"
CONTRACT_VERSION = 1
PRAGUE = ZoneInfo("Europe/Prague")
STATE_FILE = Path(__file__).resolve().parents[1] / ".local-monitoring-agent-state" / AGENT_KEY / "state.json"
PREDICTION_FILE = Path(__file__).resolve().parents[1] / "core" / "scheduler" / "data" / "vodomery_branch_limit_alerts.json"
CHECK_KINDS = {"quarter_hour", "daily"}
REASONS = {
    "no_matching_rule", "rule_changed_after_event", "delivery_pending", "delivery_failed", "delivery_skipped",
    "delivery_record_missing", "prediction_state_missing", "prediction_state_invalid",
    "prediction_state_stale",
    "daily_result_missing", "daily_unevaluable", "daily_limit_exceeded",
    "source_failed", "source_unavailable", "source_skipped", "source_missing",
}
MAX_FINDINGS = 250
MAX_TRANSITIONS = 200


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("aware datetime required")
    return value.astimezone(timezone.utc).isoformat()


def _prague_wall_time(value: datetime) -> datetime:
    """Normalize the existing naive water-event timestamp convention."""
    return value.replace(tzinfo=None) if value.tzinfo is None else value.astimezone(PRAGUE).replace(tzinfo=None)


def _finding(kind: str, scope: str, reason: str, *, severity: str = "degraded") -> dict[str, str]:
    if kind not in CHECK_KINDS or reason not in REASONS:
        raise ValueError("invalid finding kind or reason")
    return {
        "key": f"water:{kind}:{scope}:{reason}",
        "kind": kind,
        "scope": scope,
        "reason": reason,
        "severity": severity,
    }


def evaluate_alerts(
    events: list[VodomeryAnomalyEvent],
    rules: list[VodomeryAlertRule],
    deliveries: list[VodomeryAlertDelivery],
    *,
    checked_at: datetime,
    missing_grace: timedelta = timedelta(minutes=5),
) -> list[dict[str, str]]:
    """Check current event/rule/delivery evidence without sending anything."""
    by_key = {
        (row.event_id, row.rule_id, row.alert_state, row.recipient_email): row
        for row in deliveries
    }
    findings: list[dict[str, str]] = []
    for event in events:
        state = "ACTIVE_THRESHOLD" if event.is_active else "RESOLVED"
        if state == "RESOLVED" and not event.resolved:
            continue
        matches = [rule for rule in rules if _rule_matches_event(rule=rule, event=event, alert_state=state)]
        if not matches and state == "ACTIVE_THRESHOLD":
            findings.append(_finding("quarter_hour", str(event.id), "no_matching_rule", severity="info"))
        for rule in matches:
            scope = f"{event.id}:{rule.id}:{state}"
            row = by_key.get((event.id, rule.id, state, rule.recipient_email))
            if row is None:
                source_time = event.start_time if state == "ACTIVE_THRESHOLD" else event.resolved_at
                if source_time is not None:
                    source_local = _prague_wall_time(source_time)
                    rule_changed = getattr(rule, "updated_at", None) or getattr(rule, "created_at", None)
                    rule_changed_local = None if rule_changed is None else _prague_wall_time(rule_changed)
                    if rule_changed_local is not None and rule_changed_local > source_local:
                        findings.append(_finding("quarter_hour", scope, "rule_changed_after_event", severity="info"))
                    elif _prague_wall_time(checked_at) - source_local >= missing_grace:
                        findings.append(_finding("quarter_hour", scope, "delivery_record_missing"))
            elif row.status in {"PENDING", "FAILED", "SKIPPED"}:
                findings.append(_finding("quarter_hour", scope, f"delivery_{row.status.lower()}"))
    return sorted(findings, key=lambda item: item["severity"] == "info")[:100]


def evaluate_daily(
    rows: list[VodomeryDailyLimitEvaluation],
    *,
    report_date: date,
    expected_branches: tuple[str, ...],
) -> tuple[list[dict[str, str]], dict[str, int]]:
    by_branch = {row.branch_key: row for row in rows}
    findings: list[dict[str, str]] = []
    counts = {"within_limit": 0, "exceeded": 0, "unevaluable": 0, "missing": 0, "prediction_error_available": 0}
    for branch in expected_branches:
        row = by_branch.get(branch)
        if row is None:
            counts["missing"] += 1
            findings.append(_finding("daily", branch, "daily_result_missing"))
        elif row.status == "unevaluable":
            counts["unevaluable"] += 1
            findings.append(_finding("daily", branch, "daily_unevaluable"))
        elif row.status == "exceeded":
            counts["exceeded"] += 1
            findings.append(_finding("daily", branch, "daily_limit_exceeded", severity="info"))
        elif row.status == "within_limit":
            counts["within_limit"] += 1
        else:
            raise ValueError("invalid daily status")
        if row is not None and row.prediction_absolute_error_percent is not None:
            counts["prediction_error_available"] += 1
    return findings, counts


def _prediction_summary(path: Path, *, observed_at: datetime) -> dict[str, object]:
    if not path.exists():
        return {"status": "prediction_state_missing", "active_count": 0, "last_checked_at": None}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("active"), dict):
            raise ValueError("invalid prediction state")
        if len(payload["active"]) > 100:
            raise ValueError("prediction state exceeds bound")
        target_date = payload.get("last_target_date")
        if not isinstance(target_date, str):
            raise ValueError("missing prediction target date")
        date.fromisoformat(target_date)
        checked = payload.get("last_checked_at")
        if checked is not None:
            checked = _iso(datetime.fromisoformat(checked))
    except (OSError, ValueError, TypeError):
        return {"status": "prediction_state_invalid", "active_count": 0, "last_checked_at": None}
    stale = checked is None or (observed_at - datetime.fromisoformat(checked)).total_seconds() > 30 * 60
    active_today = sum(key.startswith(f"{target_date}|") for key in payload["active"])
    return {"status": "prediction_state_stale" if stale else "ok",
            "active_count": active_today, "last_checked_at": checked}


def _alert_event_query(active_model_version: int, cutoff: datetime):
    """Match the scheduler's single model version authorized for alerting."""
    return select(VodomeryAnomalyEvent).where(
        VodomeryAnomalyEvent.model_version == active_model_version,
        (VodomeryAnomalyEvent.is_active.is_(True)
         | (VodomeryAnomalyEvent.resolved_at >= cutoff)),
    ).limit(501)


def _read_source(kind: str, report_date: date | None, checked_at: datetime) -> tuple[list[dict[str, str]], dict[str, object]]:
    with Session(ENGINE_PG) as session:
        session.execute(text("SET TRANSACTION READ ONLY"))
        if kind == "quarter_hour":
            active_model_version = get_runtime_model_version(session=session)
            cutoff = _prague_wall_time(checked_at) - timedelta(hours=1)
            events = list(session.scalars(_alert_event_query(active_model_version, cutoff)))
            rules = list(session.scalars(select(VodomeryAlertRule).where(VodomeryAlertRule.enabled.is_(True)).limit(501)))
            if len(events) > 500 or len(rules) > 500:
                raise ValueError("water evidence exceeds bounded query")
            ids = [event.id for event in events]
            deliveries = list(session.scalars(select(VodomeryAlertDelivery).where(VodomeryAlertDelivery.event_id.in_(ids)).limit(2001))) if ids else []
            if len(deliveries) > 2000:
                raise ValueError("water delivery evidence exceeds bounded query")
            findings = evaluate_alerts(events, rules, deliveries, checked_at=checked_at)
            prediction = _prediction_summary(PREDICTION_FILE, observed_at=checked_at)
            if prediction["status"] != "ok":
                findings.append(_finding(kind, "prediction", str(prediction["status"])))
            return findings, {"event_count": len(events),
                              "active_model_version": active_model_version,
                              "prediction_alert": prediction}
        if report_date is None:
            raise ValueError("report_date required")
        rows = list(session.scalars(select(VodomeryDailyLimitEvaluation).where(
            VodomeryDailyLimitEvaluation.report_date == report_date
        ).limit(101)))
        if len(rows) > 100:
            raise ValueError("water daily evidence exceeds bounded query")
        # The branch keys currently produced by the daily report are the
        # authoritative expected set; keep this explicit at the source edge.
        from services.api.services.vodomery import BRANCH_DASHBOARD_CONFIGS
        expected = tuple(branch.key for branch in BRANCH_DASHBOARD_CONFIGS)
        findings, counts = evaluate_daily(rows, report_date=report_date, expected_branches=expected)
        return findings, counts


def _load(path: Path) -> dict[str, object]:
    if not path.exists():
        return {"contract_version": CONTRACT_VERSION, "checks": {}, "findings": [], "transitions": []}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("contract_version") != CONTRACT_VERSION:
        raise ValueError("invalid consumption agent state")
    if not isinstance(payload.get("checks"), dict) or not isinstance(payload.get("findings"), list):
        raise ValueError("invalid consumption agent state")
    if len(payload["findings"]) > MAX_FINDINGS or len(payload.get("transitions", [])) > MAX_TRANSITIONS:
        raise ValueError("consumption agent state exceeds bounds")
    for kind, item in payload["checks"].items():
        if kind not in CHECK_KINDS or not isinstance(item, dict):
            raise ValueError("invalid consumption agent check")
        if not isinstance(item.get("run_id"), str) or not isinstance(item.get("successful"), bool):
            raise ValueError("invalid consumption agent check")
        _iso(datetime.fromisoformat(item["checked_at"]))
    for item in payload["findings"]:
        if not isinstance(item, dict) or item.get("kind") not in CHECK_KINDS or item.get("reason") not in REASONS:
            raise ValueError("invalid consumption agent finding")
        if item.get("severity") not in {"info", "degraded"} or not isinstance(item.get("key"), str):
            raise ValueError("invalid consumption agent finding")
        if len(item["key"]) > 180:
            raise ValueError("invalid consumption agent finding")
    if not isinstance(payload.get("transitions", []), list):
        raise ValueError("invalid consumption agent transitions")
    for item in payload.get("transitions", []):
        if not isinstance(item, dict) or item.get("action") not in {"opened", "resolved"}:
            raise ValueError("invalid consumption agent transition")
        if not isinstance(item.get("key"), str) or len(item["key"]) > 180:
            raise ValueError("invalid consumption agent transition")
        _iso(datetime.fromisoformat(item["at"]))
    return payload


def _save(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="consumption-", suffix=".tmp", dir=path.parent, text=True)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, sort_keys=True, ensure_ascii=True)
            handle.write("\n")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def record_check(
    kind: str, run_id: str, *, successful: bool,
    report_date: date | None = None, checked_at: datetime | None = None,
    state_file: Path = STATE_FILE,
) -> dict[str, object]:
    """One idempotent check. Scheduler callers isolate any raised error."""
    if kind not in CHECK_KINDS or not run_id or len(run_id) > 120:
        raise ValueError("invalid source run")
    now = checked_at or _now()
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("aware checked_at required")
    if successful or (kind == "daily" and report_date is not None):
        try:
            findings, counts = _read_source(kind, report_date, now)
        except (OSError, ValueError, TypeError, SQLAlchemyError, json.JSONDecodeError):
            findings, counts = [_finding(kind, "source", "source_unavailable")], {}
            successful = False
        else:
            if not successful:
                findings.append(_finding(kind, "source", "source_failed"))
    else:
        findings, counts = [_finding(kind, "source", "source_failed")], {}
    with StateWriterLock(state_file.parent):
        state = _load(state_file)
        state = merge_check_state(
            state, kind=kind, run_id=run_id, checked_at=now,
            successful=successful, counts=counts, findings=findings,
            max_findings=MAX_FINDINGS, max_transitions=MAX_TRANSITIONS,
        )
        _save(state_file, state)
        return state


def dashboard_snapshot(*, state_file: Path = STATE_FILE, checked_at: datetime | None = None) -> dict[str, object]:
    now = checked_at or _now()
    try:
        state = _load(state_file)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError):
        return {"status": "error", "checked_at": _iso(now), "state_updated_at": None,
                "state_age_seconds": None, "summary": {}, "evidence_gaps": ["state_invalid"]}
    checks = state["checks"]
    times = [datetime.fromisoformat(item["checked_at"]) for item in checks.values()]
    updated = max(times) if times else None
    age = max(0.0, (now - updated).total_seconds()) if updated else None
    gaps = [f"{kind}_check_missing" for kind in CHECK_KINDS if kind not in checks]
    quarter = checks.get("quarter_hour")
    daily = checks.get("daily")
    if quarter is not None and (now - datetime.fromisoformat(quarter["checked_at"])).total_seconds() > LOCAL_AGENT_STATE_STALE_AFTER_SECONDS:
        gaps.append("state_stale")
    if daily is not None and (now - datetime.fromisoformat(daily["checked_at"])).total_seconds() > 36 * 3600:
        gaps.append("daily_check_stale")
    findings = state["findings"]
    problems = [item for item in findings if item["severity"] != "info"]
    status = "unavailable" if quarter is None or "state_stale" in gaps else (
        "degraded" if problems or daily is None or "daily_check_stale" in gaps
        or any(not item["successful"] for item in checks.values()) else "ok"
    )
    by_reason: dict[str, int] = {}
    for item in findings:
        by_reason[item["reason"]] = by_reason.get(item["reason"], 0) + 1
    return {"status": status, "checked_at": _iso(now),
            "state_updated_at": _iso(updated) if updated else None,
            "state_age_seconds": age, "evidence_gaps": gaps,
            "summary": {"contract_version": CONTRACT_VERSION, "open_count": len(findings),
                        "problem_count": len(problems), "by_reason": by_reason,
                        "quarter_hour": checks.get("quarter_hour", {}),
                        "daily": checks.get("daily", {}),
                        "recent_transitions": state.get("transitions", [])[-10:]}}
