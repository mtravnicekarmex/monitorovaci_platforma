from __future__ import annotations

import json
from uuid import uuid4
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from local_monitoring_agents.database_availability import (
    load_database_availability_local_agent_facade_snapshot,
)
from local_monitoring_agents.scheduler_metrics import (
    load_scheduler_metrics_local_agent_facade_snapshot,
)
from services.api.schemas.admin import (
    AdminMonitoringAgentRecord,
    AdminMonitoringAgentsResponse,
)

STATUS_ORDER = {
    "ok": 0,
    "unknown": 1,
    "degraded": 2,
    "unavailable": 3,
    "error": 4,
}
PROJECT_ROOT = Path(__file__).resolve().parents[3]
REMOTE_AGENT_AUDIT_FILE = (
    PROJECT_ROOT / "data" / "monitoring_agents" / "remote-agent-audit.json"
)
REMOTE_AGENT_AUDIT_IMPORT_DIR = (
    PROJECT_ROOT / "data" / "monitoring_agents" / "incoming"
)
REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS = 900.0
REMOTE_AGENT_AUDIT_CONTRACT_VERSION = 8


def collect_monitoring_agents_overview(
        *,
        checked_at: datetime | None = None,
        remote_audit_file: Path | None = None,
        remote_audit_import_dir: Path | None = REMOTE_AGENT_AUDIT_IMPORT_DIR,
) -> AdminMonitoringAgentsResponse:
    resolved_checked_at = checked_at or datetime.now(timezone.utc)
    if resolved_checked_at.tzinfo is None or resolved_checked_at.utcoffset() is None:
        resolved_checked_at = resolved_checked_at.replace(tzinfo=timezone.utc)
    resolved_audit_file = remote_audit_file or REMOTE_AGENT_AUDIT_FILE
    import_evidence_gaps = _auto_import_latest_remote_agent_audit(
        audit_file=resolved_audit_file,
        import_dir=remote_audit_import_dir,
    )

    agents = [
        _remote_observer_agent(
            checked_at=resolved_checked_at,
            audit_file=resolved_audit_file,
            import_evidence_gaps=import_evidence_gaps,
        ),
        _database_availability_agent(),
        _scheduler_metrics_agent(),
    ]
    return AdminMonitoringAgentsResponse(
        checked_at=resolved_checked_at,
        status=_overall_status(agents),
        total=len(agents),
        agents=agents,
    )


def store_remote_agent_audit(
        payload: Mapping[str, Any],
        *,
        stored_at: datetime | None = None,
        audit_file: Path | None = None,
) -> AdminMonitoringAgentRecord:
    resolved_stored_at = stored_at or datetime.now(timezone.utc)
    if resolved_stored_at.tzinfo is None or resolved_stored_at.utcoffset() is None:
        resolved_stored_at = resolved_stored_at.replace(tzinfo=timezone.utc)

    audit = _validated_remote_agent_audit(payload)
    stored_payload = dict(audit)
    stored_payload.setdefault("captured_at", resolved_stored_at.isoformat())

    target = audit_file or REMOTE_AGENT_AUDIT_FILE
    _write_remote_agent_audit_file(stored_payload, target)
    return _remote_observer_agent(checked_at=resolved_stored_at, audit_file=target)


def _auto_import_latest_remote_agent_audit(
        *,
        audit_file: Path,
        import_dir: Path | None,
) -> list[str]:
    if import_dir is None:
        return []
    try:
        resolved_import_dir = import_dir.resolve()
    except OSError:
        return ["remote_agent_audit_auto_import_failed"]
    if not resolved_import_dir.is_dir():
        return []

    candidates: list[Path] = []
    try:
        for candidate in resolved_import_dir.glob("*.json"):
            if candidate.is_file() and candidate.name.lower() != ".env":
                candidates.append(candidate)
    except OSError:
        return ["remote_agent_audit_auto_import_failed"]
    if not candidates:
        return []

    try:
        latest = max(candidates, key=lambda path: path.stat().st_mtime_ns)
        latest_stat = latest.stat()
        audit = _load_remote_agent_audit(latest)
        stored_payload = dict(audit)
        stored_payload.setdefault(
            "captured_at",
            datetime.fromtimestamp(latest_stat.st_mtime, timezone.utc).isoformat(),
        )
        _write_remote_agent_audit_file(stored_payload, audit_file)
    except (OSError, json.JSONDecodeError, ValueError, TypeError):
        return ["remote_agent_audit_auto_import_failed"]
    return []


def _remote_observer_agent(
        *,
        checked_at: datetime,
        audit_file: Path,
        import_evidence_gaps: list[str] | None = None,
) -> AdminMonitoringAgentRecord:
    base_summary: dict[str, Any] = {
        "endpoint_count": 9,
        "managed_from_dashboard": False,
        "state_source_connected": False,
        "audit_source": "file",
        "auto_import_enabled": True,
    }
    extra_evidence_gaps = list(import_evidence_gaps or [])
    try:
        audit = _load_remote_agent_audit(audit_file)
    except FileNotFoundError:
        return _remote_observer_record(
            checked_at=checked_at,
            status="unavailable",
            state_updated_at=None,
            state_age_seconds=None,
            stale_after_seconds=REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS,
            summary={
                **base_summary,
                "status_explanation": _remote_status_explanation(
                    heartbeat_status=None,
                    transport_failure_count=None,
                    active_state_count=None,
                    outbox_pending_count=None,
                    state_age_seconds=None,
                    evidence_gaps=[
                        *extra_evidence_gaps,
                        "remote_agent_audit_file_missing",
                    ],
                ),
                "recommended_action": _remote_recommended_action(
                    heartbeat_status=None,
                    transport_failure_count=None,
                    active_state_count=None,
                    outbox_pending_count=None,
                    state_age_seconds=None,
                    evidence_gaps=[
                        *extra_evidence_gaps,
                        "remote_agent_audit_file_missing",
                    ],
                ),
            },
            evidence_gaps=[
                *extra_evidence_gaps,
                "remote_agent_audit_file_missing",
            ],
        )
    except (OSError, json.JSONDecodeError, ValueError, TypeError):
        return _remote_observer_record(
            checked_at=checked_at,
            status="error",
            state_updated_at=None,
            state_age_seconds=None,
            stale_after_seconds=REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS,
            summary={
                **base_summary,
                "status_explanation": _remote_status_explanation(
                    heartbeat_status=None,
                    transport_failure_count=None,
                    active_state_count=None,
                    outbox_pending_count=None,
                    state_age_seconds=None,
                    evidence_gaps=[
                        *extra_evidence_gaps,
                        "remote_agent_audit_file_invalid",
                    ],
                ),
                "recommended_action": _remote_recommended_action(
                    heartbeat_status=None,
                    transport_failure_count=None,
                    active_state_count=None,
                    outbox_pending_count=None,
                    state_age_seconds=None,
                    evidence_gaps=[
                        *extra_evidence_gaps,
                        "remote_agent_audit_file_invalid",
                    ],
                ),
            },
            evidence_gaps=[
                *extra_evidence_gaps,
                "remote_agent_audit_file_invalid",
            ],
        )

    configuration = _mapping(audit.get("configuration"))
    latest_heartbeat = _mapping(audit.get("latest_heartbeat"))
    observations = _mapping(audit.get("observations"))
    cycles = _mapping(audit.get("cycles"))
    timing = _mapping(audit.get("timing"))
    lifecycle = _mapping(audit.get("lifecycle"))
    shadow_incidents = _mapping(audit.get("shadow_incidents"))
    audit_evidence_gaps = _string_list(audit.get("evidence_gaps"))

    state_updated_at = (
        _parse_datetime(audit.get("captured_at"))
        or _parse_datetime(shadow_incidents.get("updated_at"))
    )
    state_age_seconds = _age_seconds(checked_at, state_updated_at)
    endpoint_count = _int_or_none(configuration.get("endpoint_count"))
    transport_failure_count = _int_or_none(
        latest_heartbeat.get("transport_failure_count")
    )
    active_state_count = _int_or_none(shadow_incidents.get("active_state_count"))
    outbox_pending_count = _int_or_none(shadow_incidents.get("outbox_pending_count"))
    heartbeat_status = _string_or_none(latest_heartbeat.get("status"))

    evidence_gaps = [*extra_evidence_gaps, *audit_evidence_gaps]
    if audit.get("captured_at") is None:
        evidence_gaps.append("remote_agent_audit_capture_timestamp_missing")
    if state_age_seconds is not None and (
            state_age_seconds > REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS
    ):
        evidence_gaps.append("remote_agent_audit_stale")
    if lifecycle.get("single_writer_lifecycle_valid") is False:
        evidence_gaps.append("remote_agent_lifecycle_writer_contract_invalid")
    if cycles.get("single_writer_observation_history_valid") is False:
        evidence_gaps.append("remote_agent_observation_writer_contract_invalid")

    summary = {
        **base_summary,
        "state_source_connected": True,
        "status_explanation": _remote_status_explanation(
            heartbeat_status=heartbeat_status,
            transport_failure_count=transport_failure_count,
            active_state_count=active_state_count,
            outbox_pending_count=outbox_pending_count,
            state_age_seconds=state_age_seconds,
            evidence_gaps=evidence_gaps,
        ),
        "recommended_action": _remote_recommended_action(
            heartbeat_status=heartbeat_status,
            transport_failure_count=transport_failure_count,
            active_state_count=active_state_count,
            outbox_pending_count=outbox_pending_count,
            state_age_seconds=state_age_seconds,
            evidence_gaps=evidence_gaps,
        ),
        "audit_contract_version": audit.get("audit_contract_version"),
        "endpoint_count": endpoint_count,
        "endpoint_set_version": configuration.get("endpoint_set_version"),
        "poll_interval_seconds": configuration.get("poll_interval_seconds"),
        "poll_jitter_seconds": configuration.get("poll_jitter_seconds"),
        "complete_cycle_count": observations.get("complete_cycle_count"),
        "latest_heartbeat_status": heartbeat_status,
        "latest_observation_count": latest_heartbeat.get("observation_count"),
        "latest_transport_failure_count": transport_failure_count,
        "in_progress_cycle_count": observations.get("in_progress_cycle_count"),
        "incomplete_cycle_count": observations.get("incomplete_cycle_count"),
        "overlap_count": timing.get("overlap_count"),
        "cross_run_overlap_count": timing.get("cross_run_overlap_count"),
        "process_run_reentry_count": cycles.get("process_run_reentry_count"),
        "shadow_incidents_present": shadow_incidents.get("present"),
        "shadow_incidents_mode": shadow_incidents.get("mode"),
        "delivery_enabled": shadow_incidents.get("delivery_enabled"),
        "active_state_count": active_state_count,
        "outbox_pending_count": outbox_pending_count,
        "outbox_sent_count": shadow_incidents.get("outbox_sent_count"),
        "outbox_dead_letter_count": shadow_incidents.get("outbox_dead_letter_count"),
    }

    return _remote_observer_record(
        checked_at=checked_at,
        status=_remote_observer_status(
            heartbeat_status=heartbeat_status,
            transport_failure_count=transport_failure_count,
            active_state_count=active_state_count,
            outbox_pending_count=outbox_pending_count,
            state_age_seconds=state_age_seconds,
            evidence_gaps=evidence_gaps,
        ),
        state_updated_at=state_updated_at,
        state_age_seconds=state_age_seconds,
        stale_after_seconds=REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS,
        summary=summary,
        evidence_gaps=evidence_gaps,
    )


def _remote_observer_record(
        *,
        checked_at: datetime,
        status: str,
        state_updated_at: datetime | None,
        state_age_seconds: float | None,
        stale_after_seconds: float | None,
        summary: Mapping[str, Any],
        evidence_gaps: list[str],
) -> AdminMonitoringAgentRecord:
    return AdminMonitoringAgentRecord(
        agent_key="external_health",
        name="Vzdaleny dohledovy agent",
        kind="remote_observer",
        location="supervision_center",
        mode="test",
        status=status,
        checked_at=checked_at,
        state_updated_at=state_updated_at,
        state_age_seconds=state_age_seconds,
        stale_after_seconds=stale_after_seconds,
        activity="Externi dohled dashboardu, monitoring facade a verejne stranky.",
        summary=dict(summary),
        evidence_gaps=evidence_gaps,
        capabilities=[
            "read_only_external_probe",
            "read_only_monitoring_facade_polling",
            "shadow_incident_state",
            "test_delivery_gate",
        ],
    )


def _load_remote_agent_audit(audit_file: Path) -> Mapping[str, Any]:
    resolved = audit_file.resolve()
    if resolved.name.lower() == ".env":
        raise ValueError("remote agent audit source cannot be an .env file")
    payload = json.loads(resolved.read_text(encoding="utf-8-sig"))
    return _validated_remote_agent_audit(payload)


def _validated_remote_agent_audit(payload: object) -> Mapping[str, Any]:
    if not isinstance(payload, Mapping):
        raise ValueError("remote agent audit must be a JSON object")
    if payload.get("event") != "agent_state_audit":
        raise ValueError("remote agent audit event is invalid")
    if payload.get("audit_contract_version") != REMOTE_AGENT_AUDIT_CONTRACT_VERSION:
        raise ValueError("remote agent audit contract version is invalid")
    return payload


def _write_remote_agent_audit_file(
        payload: Mapping[str, Any],
        audit_file: Path,
) -> None:
    resolved = audit_file.resolve()
    if resolved.name.lower() == ".env":
        raise ValueError("remote agent audit target cannot be an .env file")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    temporary = resolved.with_name(f".{resolved.name}.{uuid4().hex}.tmp")
    content = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(resolved)


def _remote_observer_status(
        *,
        heartbeat_status: str | None,
        transport_failure_count: int | None,
        active_state_count: int | None,
        outbox_pending_count: int | None,
        state_age_seconds: float | None,
        evidence_gaps: list[str],
) -> str:
    hard_error_gaps = {
        "remote_agent_lifecycle_writer_contract_invalid",
        "remote_agent_observation_writer_contract_invalid",
    }
    if hard_error_gaps.intersection(evidence_gaps):
        return "error"
    if state_age_seconds is None:
        return "unknown"
    if "remote_agent_audit_auto_import_failed" in evidence_gaps:
        return "degraded"
    if state_age_seconds > REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS:
        return "degraded"
    if heartbeat_status != "healthy":
        return "degraded"
    if transport_failure_count not in (0, None):
        return "degraded"
    if active_state_count not in (0, None):
        return "degraded"
    if outbox_pending_count not in (0, None):
        return "degraded"
    return "ok"


def _mapping(value: object) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def _string_or_none(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _int_or_none(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    return None


def _parse_datetime(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = f"{normalized[:-1]}+00:00"
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def _age_seconds(reference: datetime, value: datetime | None) -> float | None:
    if value is None:
        return None
    return max(0.0, (reference - value.astimezone(timezone.utc)).total_seconds())


def _database_availability_agent() -> AdminMonitoringAgentRecord:
    snapshot = load_database_availability_local_agent_facade_snapshot()
    return AdminMonitoringAgentRecord(
        agent_key=snapshot.agent_key,
        name="Dostupnost databazi",
        kind="local_agent",
        location="main_workstation",
        mode=snapshot.mode,
        status=snapshot.status,
        checked_at=snapshot.checked_at,
        state_updated_at=snapshot.state_updated_at,
        state_age_seconds=snapshot.state_age_seconds,
        stale_after_seconds=snapshot.stale_after_seconds,
        activity=(
            "Cte lokalni SQLite stav dostupnosti PostgreSQL/MSSQL "
            "a publikuje agregaty."
        ),
        summary={
            "contract_version": snapshot.contract_version,
            "status_explanation": _database_status_explanation(snapshot),
            "recommended_action": _database_recommended_action(snapshot),
            "delivered_event_count_24h": snapshot.delivered_event_count_24h,
            "pending_event_count": snapshot.pending_event_count,
            "recent_transition_count": snapshot.recent_transition_count,
            "service_count": snapshot.service_count,
            "stale_service_count": snapshot.stale_service_count,
            "unavailable_service_count": snapshot.unavailable_service_count,
        },
        evidence_gaps=list(snapshot.evidence_gaps),
        capabilities=[
            "read_only_scheduler_sqlite",
            "agent_owned_state",
            "safe_facade_projection",
        ],
    )


def _scheduler_metrics_agent() -> AdminMonitoringAgentRecord:
    snapshot = load_scheduler_metrics_local_agent_facade_snapshot()
    return AdminMonitoringAgentRecord(
        agent_key=snapshot.agent_key,
        name="Metriky scheduleru",
        kind="local_agent",
        location="main_workstation",
        mode=snapshot.mode,
        status=snapshot.status,
        checked_at=snapshot.checked_at,
        state_updated_at=snapshot.state_updated_at,
        state_age_seconds=snapshot.state_age_seconds,
        stale_after_seconds=snapshot.heartbeat_ttl_seconds,
        activity="Cte lokalni JSON metriky scheduleru a publikuje agregaty jobu.",
        summary={
            "contract_version": snapshot.contract_version,
            "status_explanation": _scheduler_status_explanation(snapshot),
            "recommended_action": _scheduler_recommended_action(snapshot),
            "degraded_job_count": snapshot.degraded_job_count,
            "error_job_count": snapshot.error_job_count,
            "failure_count_24h": snapshot.failure_count_24h,
            "job_count": snapshot.job_count,
            "scheduler_running": snapshot.scheduler_running,
            "success_count_24h": snapshot.success_count_24h,
        },
        evidence_gaps=list(snapshot.evidence_gaps),
        capabilities=[
            "read_only_scheduler_metrics",
            "agent_owned_state",
            "safe_facade_projection",
        ],
    )


def _overall_status(agents: list[AdminMonitoringAgentRecord]) -> str:
    statuses = [agent.status for agent in agents]
    if not statuses:
        return "error"
    return max(
        statuses,
        key=lambda status: STATUS_ORDER.get(status, STATUS_ORDER["error"]),
    )


def _remote_status_explanation(
        *,
        heartbeat_status: str | None,
        transport_failure_count: int | None,
        active_state_count: int | None,
        outbox_pending_count: int | None,
        state_age_seconds: float | None,
        evidence_gaps: list[str],
) -> str:
    if "remote_agent_audit_file_missing" in evidence_gaps:
        return "Dashboard nema posledni audit JSON ze vzdalene dohledove stanice."
    if "remote_agent_audit_file_invalid" in evidence_gaps:
        return "Dashboard nasel audit JSON, ale soubor neodpovida podporovanemu kontraktu."
    if "remote_agent_audit_auto_import_failed" in evidence_gaps:
        return "Automaticky import noveho auditu selhal; dashboard muze ukazovat starsi stav."
    if state_age_seconds is None:
        return "Cas posledniho auditu neni znamy."
    if state_age_seconds > REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS:
        return "Audit ze vzdalene stanice je starsi nez povoleny limit."
    if heartbeat_status != "healthy":
        return "Posledni cyklus vzdaleneho agenta neni plne zdravy."
    if transport_failure_count not in (0, None):
        return "V poslednim cyklu selhala alespon jedna HTTP kontrola."
    if active_state_count not in (0, None):
        return "Agent eviduje aktivni incident ve stinovem incident store."
    if outbox_pending_count not in (0, None):
        return "Agent ma pripraveny testovaci alert, ktery jeste nebyl dorucen nebo preskocen."
    return "Agent exportuje cerstvy audit a posledni cyklus nehlasi problem."


def _remote_recommended_action(
        *,
        heartbeat_status: str | None,
        transport_failure_count: int | None,
        active_state_count: int | None,
        outbox_pending_count: int | None,
        state_age_seconds: float | None,
        evidence_gaps: list[str],
) -> str:
    if "remote_agent_audit_file_missing" in evidence_gaps:
        return "Na dohledove stanici over Scheduled Task exportu a sdilenou slozku incoming."
    if "remote_agent_audit_file_invalid" in evidence_gaps:
        return "Vygeneruj audit znovu prikazem --audit-state a zkontroluj verzi kontraktu 8."
    if "remote_agent_audit_auto_import_failed" in evidence_gaps:
        return "Zkontroluj prava zapisu do data/monitoring_agents a validitu souboru v incoming."
    if state_age_seconds is None:
        return "Zkontroluj, ze exportni skript pridava captured_at."
    if state_age_seconds > REMOTE_AGENT_AUDIT_STALE_AFTER_SECONDS:
        return "Over, ze Scheduled Task MonitoringAgentAuditExport bezi kazdych 5 minut a konci kodem 0."
    if heartbeat_status != "healthy" or transport_failure_count not in (0, None):
        return "Na dohledove stanici spust --audit-state a z detailniho stavu urci selhavajici endpoint."
    if active_state_count not in (0, None):
        return "Otevri incident state na dohledove stanici a oprav sluzbu uvedenou v aktivnim incidentu."
    if outbox_pending_count not in (0, None):
        return "Zkontroluj test delivery konfiguraci a outbox; pending polozku bud doruc, nebo operator-skipni."
    return "Bez zasahu; pokracuj v beznem dohledu."


def _database_status_explanation(snapshot: object) -> str:
    if snapshot.status == "unavailable":
        return "Lokalni agent nenasel zdrojovy SQLite stav dostupnosti databazi."
    if snapshot.status == "error":
        return "Lokalni agent nedokazal zdroj dostupnosti bezpecne nacist."
    if snapshot.unavailable_service_count:
        return "Jedna nebo vice databazovych sluzeb je aktualne nedostupna."
    if snapshot.stale_service_count:
        return "Jedna nebo vice databazovych sluzeb nema cerstvy check."
    if snapshot.pending_event_count:
        return "Existuji nedorucene udalosti dostupnosti databazi."
    return "PostgreSQL/MSSQL dostupnost je podle lokalniho agenta v poradku."


def _database_recommended_action(snapshot: object) -> str:
    if snapshot.status in {"unavailable", "error"}:
        return "Over lokalni SQLite store dostupnosti databazi a stav scheduleru, ktery ho plni."
    if snapshot.unavailable_service_count:
        return "Zkontroluj pripojeni k nedostupne databazi a navazujici scheduler alert."
    if snapshot.stale_service_count:
        return "Over, ze scheduler stale zapisuje kontroly dostupnosti databazi."
    if snapshot.pending_event_count:
        return "Zkontroluj frontu udalosti dostupnosti a duvod nedoruceni."
    return "Bez zasahu."


def _scheduler_status_explanation(snapshot: object) -> str:
    if snapshot.status == "unavailable":
        return "Lokalni agent nenasel scheduler metrics JSON."
    if snapshot.status == "error":
        return "Lokalni agent nedokazal scheduler metrics JSON bezpecne nacist."
    if not snapshot.scheduler_running:
        return "Scheduler heartbeat neni aktivni."
    if snapshot.error_job_count:
        return "Jeden nebo vice scheduler jobu je v chybovem stavu."
    if snapshot.degraded_job_count:
        return "Jeden nebo vice scheduler jobu ma varovny stav."
    if snapshot.failure_count_24h:
        return "Za poslednich 24 hodin jsou evidovana selhani jobu."
    return "Scheduler metriky jsou podle lokalniho agenta v poradku."


def _scheduler_recommended_action(snapshot: object) -> str:
    if snapshot.status in {"unavailable", "error"}:
        return "Over existenci a format scheduler_metrics.json a zapis heartbeat."
    if not snapshot.scheduler_running:
        return "Zkontroluj proces scheduleru a spusteni hlavni sluzby."
    if snapshot.error_job_count or snapshot.failure_count_24h:
        return "Otevri detail Scheduler Health a oprav konkretni chybujici job."
    if snapshot.degraded_job_count:
        return "Zkontroluj joby ve varovnem stavu v detailu scheduleru."
    return "Bez zasahu."
