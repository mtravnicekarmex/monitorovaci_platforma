"""
Scheduler pro automatizované úlohy monitorovací platformy.

Tento modul obsahuje implementace jednotlivých jobů a registraci do APScheduleru.
Časování jobů je centralizované v ``core.scheduler.job_schedule``.
"""

import html
import hashlib
import os
import re
import socket
import sys
import urllib.request
from datetime import datetime, timedelta
from dataclasses import dataclass
from functools import wraps
from itertools import groupby
from zoneinfo import ZoneInfo
from moduly.mereni.vodomery.SCVK.SCVK_to_database import SCVK_save_to_database_all
from core.db.connect import ENGINE_MS, ENGINE_PG, get_session_pg
from moduly.apps.web_search.service import hledat_nove_vyskyt, notify_new_results_for_monitor
from moduly.apps.web_search.database.models import *
import json
import threading
import time
import logging
from pathlib import Path
from logging.handlers import TimedRotatingFileHandler
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED, EVENT_JOB_MAX_INSTANCES, EVENT_JOB_MISSED
from sqlalchemy import text
from app.channels.email import send_email_outlook
from app.czech_business_calendar import is_last_czech_business_day
from app.time_utils import prague_today, utc_now_naive
from core.scheduler.job_schedule import SCHEDULER_TIMEZONE_NAME, get_scheduler_job_specs
from core.scheduler.database_availability_state import (
    DatabaseAvailabilityEvent,
    DatabaseAvailabilityObservation,
    DatabaseAvailabilityStore,
)
from core.scheduler.metrics import SCHEDULER_HEARTBEAT_TTL_SECONDS, get_metrics_store
from decouple import config
from moduly.mereni.vodomery.database.vodomery_db_vse import vodomery_db_import
from moduly.mereni.elektromery.database.elektromery_db_vse import (
    backfill_softlink_tariff_columns,
    elektromery_db_import,
)
from moduly.mereni.manometry.database.manometry_db_vse import manometry_db_import
from moduly.mereni.kalorimetry.database.kalorimetry_db_vse import kalorimetry_db_import
from moduly.mereni.kalorimetry.current_snapshot_activation import (
    rebuild_current_kalorimetry_snapshots,
)
from moduly.mereni.kalorimetry.kalorimetry_anomaly import (
    score_new_measurements as score_new_kalorimetry_measurements,
)
from moduly.mereni.kalorimetry.events import (
    detect_events_from_scores as detect_kalorimetry_events_from_scores,
)
from moduly.mereni.vodomery.vodomery_prediction import (
    get_candidate_model_versions,
    get_runtime_model_version,
    rebuild_profiles,
)
from moduly.mereni.vodomery.vodomery_anomaly import score_new_measurements
from moduly.mereni.prediction import SELECTION_MODE_ACTIVE
from moduly.mereni.vodomery.alerting import process_vodomery_alerts
from services.api.services.vodomery import (
    BranchLimitProjectionAlert,
    load_branch_limit_projection_alerts,
)
from moduly.mereni.vodomery.reporting import (
    send_daily_vodomery_branch_report,
    send_daily_vodomery_billing_summary_report,
    send_weekly_vodomery_branch_report,
    send_weekly_vodomery_billing_summary_report,
    send_monthly_vodomery_branch_report,
    send_monthly_vodomery_billing_summary_report,
    send_monthly_b1_consumption_report,
    send_monthly_b1_v1_consumption_report,
    send_monthly_jordan_consumption_report,
    send_vodomery_model_rebuild_report,
    send_monthly_vodomery_consumption_report,
)
from moduly.mereni.vodomery.reporting._email_config import filter_placeholder_recipients
from moduly.mereni.elektromery.reporting import (
    send_monthly_elektromery_branch_report,
    send_weekly_elektromery_branch_report,
)
from moduly.mereni.elektromery.softlink_devices import send_weekly_new_elektromery_report
from moduly.mereni.vodomery.vodomery_events import detect_events_from_scores
from moduly.mereni.plynomery.database.plynomery_db_vse import plynomery_db_import
from moduly.mereni.plynomery.plynomery_anomaly import score_new_measurements as score_new_plynomery_measurements
from moduly.mereni.plynomery.plynomery_prediction import (
    get_candidate_model_versions as get_plynomery_candidate_model_versions,
    get_runtime_model_version as get_plynomery_runtime_model_version,
    rebuild_profiles as rebuild_plynomery_profiles,
)
from moduly.mereni.plynomery.plynomery_events import detect_events_from_scores as detect_plynomery_events_from_scores
from moduly.mereni.plynomery.alerting import process_plynomery_alerts
from moduly.mereni.plynomery.reporting import send_plynomery_model_rebuild_report
from moduly.apps.meteo.meteo_sync import meteo_sync
from moduly.apps.smartfuelpass import send_charge_sessions_report_email

if os.name == "nt":
    import msvcrt
else:
    import fcntl


# -------------------------
# Logger
# -------------------------

SCHEDULER_DIR = Path(__file__).resolve().parent
SCHEDULER_LOGS_DIR = SCHEDULER_DIR / "logs"
SCHEDULER_LOCKS_DIR = SCHEDULER_DIR / "locks"
SCHEDULER_LOG_PATH = SCHEDULER_LOGS_DIR / "scheduler.log"
ADMIN_ALERT_EMAIL_CACHE_PATH = SCHEDULER_LOGS_DIR / "admin_alert_email_hashes.json"
ADMIN_ALERT_EMAIL_CACHE_MAX_AGE_SECONDS = 24 * 60 * 60
SCHEDULER_MISFIRE_GRACE_SECONDS = config("SCHEDULER_MISFIRE_GRACE_SECONDS", default=900, cast=int)
DATABASE_ERROR_RECIPIENTS_ENV_KEY = "DATABASE_ERROR_RECIPIENTS"
RUNTIME_ERROR_RECIPIENTS_ENV_KEY = "RUNTIME_ERROR_RECIPIENTS"
VODOMERY_BRANCH_LIMIT_ALERT_RECIPIENTS_ENV_KEY = "VETVE_PREKROCENI_ALERT"
DATABASE_AVAILABILITY_MONITOR_JOB_ID = "quarter_hour_job"
DATABASE_AVAILABILITY_CHECKS = (
    ("postgres", "PostgreSQL", ENGINE_PG),
    ("mssql", "MS SQL", ENGINE_MS),
)
DATABASE_AVAILABILITY_QUERY = text("SELECT 1")
ACTIVE_ADMIN_EMAIL_QUERY = text(
    'SELECT email FROM dashboard."Streamlit_Users" '
    "WHERE is_admin IS TRUE AND is_active IS TRUE "
    "AND email IS NOT NULL AND btrim(email) <> ''"
)
RUNTIME_HTTP_TIMEOUT_SECONDS = 2
RUNTIME_TCP_TIMEOUT_SECONDS = 2
RUNTIME_CHECK_ATTEMPTS = 2
RUNTIME_CHECK_RETRY_DELAY_SECONDS = 1
VODOMERY_BRANCH_LIMIT_ALERT_STATE_PATH = (
    SCHEDULER_DIR / "data" / "vodomery_branch_limit_alerts.json"
)
_ADMIN_ALERT_EMAIL_CACHE_GUARD = threading.Lock()
_ALERT_URI_CREDENTIALS_PATTERN = re.compile(
    r"(?P<scheme>[a-z][a-z0-9+.-]*://)(?P<credentials>[^/@\s]+)@",
    flags=re.IGNORECASE,
)
_ALERT_SECRET_ASSIGNMENT_PATTERN = re.compile(
    r"(?P<key>\b(?:password|passwd|pwd|token|secret)\b\s*[=:]\s*)"
    r"(?P<value>[^\s;,]+)",
    flags=re.IGNORECASE,
)
RUNTIME_AVAILABILITY_CHECKS = (
    ("api", "Nedostupnost API", "http", "http://127.0.0.1:8000/health/live"),
    (
        "dashboard",
        "Nedostupnost DASHBOARD",
        "http",
        "http://127.0.0.1:8001/_stcore/health",
    ),
    ("caddy", "Nedostupnost CADDY", "tcp", ("127.0.0.1", 2019)),
)


def setup_logging(*, enable_file: bool = False):
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    has_console_handler = any(
        isinstance(handler, logging.StreamHandler) and getattr(handler, "stream", None) is sys.stdout
        for handler in logger.handlers
    )
    if not has_console_handler:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    if enable_file:
        SCHEDULER_LOGS_DIR.mkdir(parents=True, exist_ok=True)
        has_file_handler = any(
            isinstance(handler, TimedRotatingFileHandler)
            and Path(getattr(handler, "baseFilename", "")).resolve() == SCHEDULER_LOG_PATH.resolve()
            for handler in logger.handlers
        )
        if not has_file_handler:
            file_handler = TimedRotatingFileHandler(
                SCHEDULER_LOG_PATH,
                when="midnight",
                interval=1,
                backupCount=14,
                encoding="utf-8"
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    # potlačí SQLAlchemy spam
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

    return logging.getLogger(__name__)


logger = setup_logging()


def _ensure_scheduler_file_logging() -> None:
    setup_logging(enable_file=True)




# -------------------------
# Job listeners
# -------------------------


@dataclass(frozen=True)
class SkippedJobResult:
    reason: str
    lock_names: tuple[str, ...]


@dataclass(frozen=True)
class ManualJobTriggerResult:
    job_id: str
    status: str
    detail: str
    requested_at: datetime


@dataclass(frozen=True)
class ManualRunnableSpec:
    id: str
    label: str
    description: str
    run_fn: object
    lock_names: tuple[str, ...]
    is_scheduled: bool
    kind: str


@dataclass(frozen=True)
class DatabaseCheckFailure:
    key: str
    label: str
    reason: str


@dataclass(frozen=True)
class RuntimeCheckFailure:
    key: str
    alert_text: str
    target: str = ""
    reason: str = ""


@dataclass(frozen=True)
class _ProcessLockHandle:
    lock_name: str
    lock_path: Path
    file_handle: object


@dataclass(frozen=True)
class _AcquiredJobLocks:
    lock_names: tuple[str, ...]
    thread_locks: tuple[object, ...]
    process_locks: tuple[_ProcessLockHandle, ...]


class SchedulerContextError(RuntimeError):
    def __init__(
        self,
        message: str,
        *,
        alert_targets=(),
        alert_reason: str | None = None,
    ) -> None:
        super().__init__(message)
        self.alert_targets = _normalize_alert_targets(alert_targets)
        self.alert_reason = alert_reason.strip() if isinstance(alert_reason, str) else alert_reason


def _normalize_alert_targets(targets) -> tuple[str, ...]:
    if not targets:
        return ()

    normalized_targets = []
    for target in targets:
        target_text = str(target).strip()
        if target_text and target_text not in normalized_targets:
            normalized_targets.append(target_text)

    return tuple(normalized_targets)


def _format_scheduler_reason(error) -> str | None:
    if error is None:
        return None
    explicit_reason = getattr(error, "alert_reason", None)
    if isinstance(explicit_reason, str):
        explicit_reason = explicit_reason.strip()
        if explicit_reason:
            return explicit_reason
    reason = str(error).strip()
    if reason:
        return reason
    return type(error).__name__


def _sanitize_alert_technical_text(value: object) -> str:
    text_value = str(value or "").strip()
    if not text_value:
        return ""
    text_value = _ALERT_URI_CREDENTIALS_PATTERN.sub(
        lambda match: f"{match.group('scheme')}***@",
        text_value,
    )
    return _ALERT_SECRET_ASSIGNMENT_PATTERN.sub(
        lambda match: f"{match.group('key')}***",
        text_value,
    )


def _format_scheduler_time(value) -> str:
    if value is None:
        return "-"
    if isinstance(value, datetime):
        try:
            value = value.astimezone()
        except ValueError:
            pass
        return value.strftime("%Y-%m-%d %H:%M:%S %Z").strip()
    return str(value)


def _extract_scheduler_targets(error) -> tuple[str, ...]:
    return _normalize_alert_targets(getattr(error, "alert_targets", ()))


def _format_monitor_failures(failures, *, max_items: int = 5) -> str:
    if not failures:
        return "-"

    parts = []
    for target, reason in failures[:max_items]:
        if reason:
            parts.append(f"{target} ({reason})")
        else:
            parts.append(target)

    remaining = len(failures) - max_items
    if remaining > 0:
        parts.append(f"... a dalsich {remaining}")

    return "; ".join(parts)


def _format_database_availability_failures(failures: tuple[DatabaseCheckFailure, ...]) -> str:
    if not failures:
        return "-"
    return "; ".join(
        f"{failure.label}: {failure.reason}"
        for failure in failures
    )


def _normalize_alert_email(value: object) -> str:
    return str(value or "").strip().casefold()


def _hash_alert_email(value: object) -> str:
    normalized_email = _normalize_alert_email(value)
    if not normalized_email:
        return ""
    return hashlib.sha256(normalized_email.encode("utf-8")).hexdigest()


def _write_active_admin_email_cache(email_values) -> frozenset[str]:
    email_hashes = frozenset(
        email_hash
        for email_hash in (_hash_alert_email(value) for value in email_values)
        if email_hash
    )
    payload = {
        "version": 1,
        "refreshed_at_epoch": time.time(),
        "admin_email_hashes": sorted(email_hashes),
    }

    with _ADMIN_ALERT_EMAIL_CACHE_GUARD:
        ADMIN_ALERT_EMAIL_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        temp_path = ADMIN_ALERT_EMAIL_CACHE_PATH.with_suffix(".tmp")
        temp_path.write_text(
            json.dumps(payload, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )
        temp_path.replace(ADMIN_ALERT_EMAIL_CACHE_PATH)

    return email_hashes


def _refresh_active_admin_email_cache(connection) -> frozenset[str]:
    rows = connection.execute(ACTIVE_ADMIN_EMAIL_QUERY)
    return _write_active_admin_email_cache(
        row[0]
        for row in rows
        if row and row[0]
    )


def _load_cached_active_admin_email_hashes() -> frozenset[str]:
    with _ADMIN_ALERT_EMAIL_CACHE_GUARD:
        try:
            payload = json.loads(
                ADMIN_ALERT_EMAIL_CACHE_PATH.read_text(encoding="utf-8")
            )
        except FileNotFoundError:
            return frozenset()
        except (OSError, ValueError, TypeError):
            logger.warning("ADMIN ALERT RECIPIENT CACHE INVALID")
            return frozenset()

    try:
        refreshed_at_epoch = float(payload["refreshed_at_epoch"])
        cache_age_seconds = time.time() - refreshed_at_epoch
        raw_hashes = payload["admin_email_hashes"]
    except (KeyError, TypeError, ValueError):
        logger.warning("ADMIN ALERT RECIPIENT CACHE INVALID")
        return frozenset()

    if cache_age_seconds < 0 or cache_age_seconds > ADMIN_ALERT_EMAIL_CACHE_MAX_AGE_SECONDS:
        logger.warning("ADMIN ALERT RECIPIENT CACHE STALE")
        return frozenset()
    if not isinstance(raw_hashes, list):
        logger.warning("ADMIN ALERT RECIPIENT CACHE INVALID")
        return frozenset()

    valid_hashes = frozenset(
        str(value).lower()
        for value in raw_hashes
        if isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdefABCDEF" for character in value)
    )
    if len(valid_hashes) != len(raw_hashes):
        logger.warning("ADMIN ALERT RECIPIENT CACHE INVALID")
        return frozenset()
    return valid_hashes


def _recipient_is_active_admin(
    recipient: str,
    admin_email_hashes: frozenset[str],
) -> bool:
    recipient_hash = _hash_alert_email(recipient)
    return bool(recipient_hash and recipient_hash in admin_email_hashes)


def _database_alert_texts(
    failures: tuple[DatabaseCheckFailure, ...],
) -> tuple[str, ...]:
    alert_text_by_key = {
        "postgres": "Nedostupnost POSTGRES",
        "mssql": "Nedostupnost MSSQL",
    }
    return tuple(
        dict.fromkeys(
            alert_text_by_key[failure.key]
            for failure in failures
            if failure.key in alert_text_by_key
        )
    )


class DatabaseAvailabilityError(SchedulerContextError):
    def __init__(self, failures: tuple[DatabaseCheckFailure, ...]) -> None:
        self.failures = tuple(failures)
        failure_summary = _format_database_availability_failures(self.failures)
        super().__init__(
            f"Nedostupne databaze: {failure_summary}",
            alert_targets=tuple(failure.label for failure in self.failures),
            alert_reason=failure_summary,
        )


def check_database_availability() -> None:
    failures: list[DatabaseCheckFailure] = []

    for key, label, engine in DATABASE_AVAILABILITY_CHECKS:
        try:
            with engine.connect() as connection:
                connection.execute(DATABASE_AVAILABILITY_QUERY)
                if key == "postgres":
                    try:
                        _refresh_active_admin_email_cache(connection)
                    except Exception as cache_error:
                        logger.warning(
                            "ADMIN ALERT RECIPIENT CACHE REFRESH FAILED | reason=%s",
                            _format_scheduler_reason(cache_error),
                        )
        except Exception as exc:
            reason = _sanitize_alert_technical_text(
                _format_scheduler_reason(exc) or type(exc).__name__
            )
            failures.append(DatabaseCheckFailure(key=key, label=label, reason=reason))
            logger.error(
                "DATABASE CHECK FAILED | db=%s | reason=%s",
                key,
                reason,
                exc_info=True,
            )

    if failures:
        raise DatabaseAvailabilityError(tuple(failures))

    logger.info(
        "DATABASE CHECK OK | targets=%s",
        ",".join(label for _, label, _ in DATABASE_AVAILABILITY_CHECKS),
    )


def _check_http_endpoint(url: str) -> None:
    with urllib.request.urlopen(url, timeout=RUNTIME_HTTP_TIMEOUT_SECONDS) as response:
        status_code = int(getattr(response, "status", response.getcode()))
        if status_code < 200 or status_code >= 300:
            raise RuntimeError(f"HTTP {status_code}")


def _check_tcp_listener(address: tuple[str, int]) -> None:
    with socket.create_connection(address, timeout=RUNTIME_TCP_TIMEOUT_SECONDS):
        return


def check_runtime_availability() -> tuple[RuntimeCheckFailure, ...]:
    failures: list[RuntimeCheckFailure] = []

    for key, alert_text, check_kind, target in RUNTIME_AVAILABILITY_CHECKS:
        last_error = None
        for attempt in range(RUNTIME_CHECK_ATTEMPTS):
            try:
                if check_kind == "http":
                    _check_http_endpoint(str(target))
                elif check_kind == "tcp":
                    _check_tcp_listener(target)
                else:
                    raise ValueError(f"Unsupported runtime check kind: {check_kind}")
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                if attempt + 1 < RUNTIME_CHECK_ATTEMPTS:
                    time.sleep(RUNTIME_CHECK_RETRY_DELAY_SECONDS)

        if last_error is not None:
            failures.append(
                RuntimeCheckFailure(
                    key=key,
                    alert_text=alert_text,
                    target=_format_runtime_check_target(target),
                    reason=_sanitize_alert_technical_text(
                        _format_scheduler_reason(last_error)
                        or type(last_error).__name__
                    ),
                )
            )
            logger.error(
                "RUNTIME CHECK FAILED | service=%s | reason=%s",
                key,
                _format_scheduler_reason(last_error),
                exc_info=(
                    type(last_error),
                    last_error,
                    last_error.__traceback__,
                ),
            )

    if not failures:
        logger.info(
            "RUNTIME CHECK OK | targets=%s",
            ",".join(key for key, _, _, _ in RUNTIME_AVAILABILITY_CHECKS),
        )

    return tuple(failures)


def _format_runtime_check_target(target) -> str:
    if isinstance(target, tuple) and len(target) == 2:
        return f"{target[0]}:{target[1]}"
    return str(target)


def _build_scheduler_alert_body(
    *,
    job_id: str,
    status_text: str,
    description: str,
    scheduled_time,
    reason: str | None = None,
    targets: tuple[str, ...] = (),
) -> str:
    value_cell_style = (
        "padding:6px 10px;border:1px solid #d0d7de;background:#ffffff;color:#1f2328;"
    )
    label_cell_style = (
        "padding:6px 10px;border:1px solid #d0d7de;background:#f6f8fa;color:#1f2328;"
    )
    detail_rows = [
        ("Job", job_id),
        ("Stav", status_text),
        ("Planovany cas", _format_scheduler_time(scheduled_time)),
        ("Detekovano", _format_scheduler_time(datetime.now().astimezone())),
    ]

    row_html = "".join(
        (
            "<tr>"
            f"<td style='{label_cell_style}'><strong>{html.escape(label)}</strong></td>"
            f"<td style='{value_cell_style}'>{html.escape(value)}</td>"
            "</tr>"
        )
        for label, value in detail_rows
    )

    reason_html = ""
    if reason:
        reason_html = (
            "<div style='margin:16px 0 0;padding:12px;border:1px solid #d0d7de;background:#ffffff;color:#1f2328;'>"
            "<p style='margin:0 0 6px;'><strong>Duvod</strong></p>"
            f"<p style='margin:0;'>{html.escape(reason)}</p>"
            "</div>"
        )

    targets_html = ""
    if targets:
        target_items = "".join(
            f"<li>{html.escape(target)}</li>"
            for target in targets
        )
        targets_html = (
            "<div style='margin:16px 0 0;padding:12px;border:1px solid #d0d7de;background:#ffffff;color:#1f2328;'>"
            "<p style='margin:0 0 6px;'><strong>Cile</strong></p>"
            f"<ul style='margin:0 0 0 18px;padding:0;color:#1f2328;'>{target_items}</ul>"
            "</div>"
        )

    return (
        "<html><body style='font-family:Segoe UI,Arial,sans-serif;background:#ffffff;color:#1f2328;'>"
        "<h2 style='margin:0 0 12px;'>Scheduler alert</h2>"
        f"<p style='margin:0 0 16px;'>{html.escape(description)}</p>"
        "<table style='border-collapse:collapse;font-size:14px;background:#ffffff;color:#1f2328;'>"
        f"{row_html}"
        "</table>"
        f"{reason_html}"
        f"{targets_html}"
        "</body></html>"
    )


def _send_scheduler_alert(
    *,
    job_id: str,
    status_text: str,
    description: str,
    scheduled_time,
    reason: str | None = None,
    targets: tuple[str, ...] = (),
) -> None:
    recipient = config("MY_EMAIL")
    admin_email_hashes = _load_cached_active_admin_email_hashes()
    include_technical_details = _recipient_is_active_admin(
        recipient,
        admin_email_hashes,
    )
    if include_technical_details:
        body = _build_scheduler_alert_body(
            job_id=job_id,
            status_text=status_text,
            description=description,
            scheduled_time=scheduled_time,
            reason=_sanitize_alert_technical_text(reason),
            targets=tuple(
                _sanitize_alert_technical_text(target)
                for target in targets
            ),
        )
    else:
        body = description

    send_email_outlook(
        email_receiver=recipient,
        sender_alias=config('O_EMAIL_ALARM'),
        subject=f"[ALERT] Scheduler | {job_id} | {status_text.upper()}",
        body=body,
        is_html=include_technical_details,
    )


def _load_database_error_recipients() -> tuple[str, ...]:
    raw_recipients = str(config(DATABASE_ERROR_RECIPIENTS_ENV_KEY, default="") or "").strip()
    if not raw_recipients:
        return ()
    return filter_placeholder_recipients(
        _normalize_alert_targets(raw_recipients.split(",")),
        context_label=DATABASE_ERROR_RECIPIENTS_ENV_KEY,
    )


def _load_runtime_error_recipients() -> tuple[str, ...]:
    raw_recipients = str(config(RUNTIME_ERROR_RECIPIENTS_ENV_KEY, default="") or "").strip()
    if not raw_recipients:
        return _load_database_error_recipients()
    return filter_placeholder_recipients(
        _normalize_alert_targets(raw_recipients.split(",")),
        context_label=RUNTIME_ERROR_RECIPIENTS_ENV_KEY,
    )


def _load_vodomery_branch_limit_recipients() -> tuple[str, ...]:
    raw_recipients = str(
        config(VODOMERY_BRANCH_LIMIT_ALERT_RECIPIENTS_ENV_KEY, default="")
        or ""
    ).strip()
    context_label = VODOMERY_BRANCH_LIMIT_ALERT_RECIPIENTS_ENV_KEY
    if not raw_recipients:
        raw_recipients = str(config("MY_EMAIL", default="") or "").strip()
        context_label = "MY_EMAIL"
    return filter_placeholder_recipients(
        _normalize_alert_targets(raw_recipients.split(",")),
        context_label=context_label,
    )


def _load_vodomery_branch_limit_alert_state() -> dict[str, object]:
    try:
        return json.loads(
            VODOMERY_BRANCH_LIMIT_ALERT_STATE_PATH.read_text(encoding="utf-8")
        )
    except FileNotFoundError:
        return {}
    except Exception as exc:
        logger.warning(
            "VODOMERY BRANCH LIMIT ALERT STATE IGNORED | path=%s | error=%s",
            VODOMERY_BRANCH_LIMIT_ALERT_STATE_PATH,
            exc,
        )
        return {}


def _save_vodomery_branch_limit_alert_state(state: dict[str, object]) -> None:
    VODOMERY_BRANCH_LIMIT_ALERT_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp_path = VODOMERY_BRANCH_LIMIT_ALERT_STATE_PATH.with_suffix(".tmp")
    temp_path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    temp_path.replace(VODOMERY_BRANCH_LIMIT_ALERT_STATE_PATH)


def _vodomery_branch_limit_alert_key(alert: BranchLimitProjectionAlert) -> str:
    return f"{alert.target_date.isoformat()}|{alert.billing_ident}"


def _format_vodomery_volume(value: float) -> str:
    return f"{value:.3f} m3"


def _format_vodomery_branch_limit_time(value: datetime | None) -> str:
    if value is None:
        return "-"
    if value.tzinfo is None:
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return value.astimezone(ZoneInfo(SCHEDULER_TIMEZONE_NAME)).strftime(
        "%Y-%m-%d %H:%M:%S %Z"
    )


def _build_vodomery_branch_limit_alert_body(
    alerts: tuple[BranchLimitProjectionAlert, ...],
) -> str:
    lines = [
        "Predikce spotreby vodomernych vetvi predpoklada prekroceni denniho limitu.",
        "",
    ]
    for alert in alerts:
        lines.extend(
            [
                f"Vetev: {alert.title} ({alert.billing_ident})",
                f"Den: {alert.target_date.strftime('%d.%m.%Y')}",
                f"Denni limit: {_format_vodomery_volume(alert.daily_limit)}",
                (
                    "Ocekavana spotreba na konci dne: "
                    f"{_format_vodomery_volume(alert.expected_end_of_day)}"
                ),
                f"Predikovane prekroceni: {_format_vodomery_volume(alert.expected_vs_limit)}",
                f"Skutecna spotreba zatim: {_format_vodomery_volume(alert.actual_total)}",
                (
                    "Posledni skutecne mereni: "
                    f"{_format_vodomery_branch_limit_time(alert.last_actual_timestamp)}"
                ),
                "",
            ]
        )
    lines.append("Alert byl vyhodnocen v quarter_hour_job.")
    return "\n".join(lines)


def _send_vodomery_branch_limit_alerts(
    alerts: tuple[BranchLimitProjectionAlert, ...],
) -> bool:
    if not alerts:
        return False
    recipients = _load_vodomery_branch_limit_recipients()
    if not recipients:
        logger.warning(
            "VODOMERY BRANCH LIMIT ALERT SKIPPED | env=%s or MY_EMAIL not configured",
            VODOMERY_BRANCH_LIMIT_ALERT_RECIPIENTS_ENV_KEY,
        )
        return False

    if len(alerts) == 1:
        subject_detail = f"{alerts[0].title} {alerts[0].target_date.strftime('%d.%m.%Y')}"
    else:
        subject_detail = f"{len(alerts)} vetve {alerts[0].target_date.strftime('%d.%m.%Y')}"
    subject = f"[ALERT] Vodomery | Predikce prekroceni denniho limitu | {subject_detail}"
    body = _build_vodomery_branch_limit_alert_body(alerts)

    for recipient in recipients:
        send_email_outlook(
            email_receiver=recipient,
            sender_alias=config("O_EMAIL_ALARM", default=None),
            subject=subject,
            body=body,
            is_html=False,
        )
    return True


def process_vodomery_branch_limit_prediction_alerts() -> dict[str, int]:
    target_date = prague_today()
    alerts = tuple(load_branch_limit_projection_alerts(target_date=target_date))
    current_keys = {
        _vodomery_branch_limit_alert_key(alert)
        for alert in alerts
    }
    state = _load_vodomery_branch_limit_alert_state()
    active_state = state.get("active")
    if not isinstance(active_state, dict):
        active_state = {}

    pending_alerts = tuple(
        alert
        for alert in alerts
        if _vodomery_branch_limit_alert_key(alert) not in active_state
    )
    emails_sent = 0
    if pending_alerts and _send_vodomery_branch_limit_alerts(pending_alerts):
        emails_sent = 1
        notified_at = datetime.now(ZoneInfo(SCHEDULER_TIMEZONE_NAME)).isoformat()
        for alert in pending_alerts:
            active_state[_vodomery_branch_limit_alert_key(alert)] = {
                "notified_at": notified_at,
                "title": alert.title,
                "billing_ident": alert.billing_ident,
                "expected_vs_limit": alert.expected_vs_limit,
                "expected_end_of_day": alert.expected_end_of_day,
            }

    retained_active_state = {
        key: value
        for key, value in active_state.items()
        if key in current_keys or not key.startswith(f"{target_date.isoformat()}|")
    }
    state["active"] = retained_active_state
    state["last_checked_at"] = datetime.now(
        ZoneInfo(SCHEDULER_TIMEZONE_NAME)
    ).isoformat()
    state["last_target_date"] = target_date.isoformat()
    _save_vodomery_branch_limit_alert_state(state)

    return {
        "active": len(alerts),
        "new": len(pending_alerts),
        "emails_sent": emails_sent,
    }


def _send_database_availability_alert(
    failures: tuple[DatabaseCheckFailure, ...],
    *,
    job_id: str,
) -> bool:
    recipients = _load_database_error_recipients()
    if not recipients:
        logger.warning(
            "DATABASE ALERT SKIPPED | id=%s | env=%s not configured",
            job_id,
            DATABASE_ERROR_RECIPIENTS_ENV_KEY,
        )
        return False

    alert_texts = _database_alert_texts(failures)
    if not alert_texts:
        return False
    subject = f"[ALERT] {' / '.join(alert_texts)}"
    brief_body = "\n".join(alert_texts)
    detailed_body = _build_database_availability_detail_body(
        failures,
        job_id=job_id,
        brief_body=brief_body,
    )
    admin_email_hashes = _load_cached_active_admin_email_hashes()

    for recipient in recipients:
        include_technical_details = _recipient_is_active_admin(
            recipient,
            admin_email_hashes,
        )
        send_email_outlook(
            email_receiver=recipient,
            sender_alias=config("O_EMAIL_ALARM", default=None),
            subject=subject,
            body=detailed_body if include_technical_details else brief_body,
            is_html=False,
        )
    return True


def _send_database_recovery_alert(
    events: tuple[DatabaseAvailabilityEvent, ...],
    *,
    job_id: str,
) -> bool:
    recipients = _load_database_error_recipients()
    if not recipients:
        logger.warning(
            "DATABASE RECOVERY ALERT SKIPPED | id=%s | env=%s not configured",
            job_id,
            DATABASE_ERROR_RECIPIENTS_ENV_KEY,
        )
        return False
    if not events:
        return False

    restored_texts = tuple(
        f"Obnovena dostupnost {_database_service_alert_name(event.service_key)}"
        for event in events
    )
    subject = f"[INFO] {' / '.join(restored_texts)}"
    brief_body = _build_database_recovery_body(
        events,
        include_technical_details=False,
        job_id=job_id,
    )
    detailed_body = _build_database_recovery_body(
        events,
        include_technical_details=True,
        job_id=job_id,
    )
    admin_email_hashes = _load_cached_active_admin_email_hashes()

    for recipient in recipients:
        include_technical_details = _recipient_is_active_admin(
            recipient,
            admin_email_hashes,
        )
        send_email_outlook(
            email_receiver=recipient,
            sender_alias=config("O_EMAIL_ALARM", default=None),
            subject=subject,
            body=detailed_body if include_technical_details else brief_body,
            is_html=False,
        )
    return True


def _send_runtime_availability_alert(
    failures: tuple[RuntimeCheckFailure, ...],
) -> bool:
    recipients = _load_runtime_error_recipients()
    if not recipients:
        logger.warning(
            "RUNTIME ALERT SKIPPED | env=%s or %s not configured",
            RUNTIME_ERROR_RECIPIENTS_ENV_KEY,
            DATABASE_ERROR_RECIPIENTS_ENV_KEY,
        )
        return False

    alert_texts = tuple(
        dict.fromkeys(failure.alert_text for failure in failures)
    )
    if not alert_texts:
        return False
    subject = f"[ALERT] {' / '.join(alert_texts)}"
    brief_body = "\n".join(alert_texts)
    detailed_body = _build_runtime_availability_detail_body(
        failures,
        brief_body=brief_body,
    )
    admin_email_hashes = _load_cached_active_admin_email_hashes()

    for recipient in recipients:
        include_technical_details = _recipient_is_active_admin(
            recipient,
            admin_email_hashes,
        )
        send_email_outlook(
            email_receiver=recipient,
            sender_alias=config("O_EMAIL_ALARM", default=None),
            subject=subject,
            body=detailed_body if include_technical_details else brief_body,
            is_html=False,
        )
    return True


def _build_database_availability_detail_body(
    failures: tuple[DatabaseCheckFailure, ...],
    *,
    job_id: str,
    brief_body: str,
) -> str:
    detail_lines = [
        brief_body,
        "",
        "Technicke detaily",
        f"Job: {job_id}",
        f"Detekovano: {_format_scheduler_time(datetime.now().astimezone())}",
    ]
    detail_lines.extend(
        f"{failure.label}: {failure.reason}"
        for failure in failures
    )
    return "\n".join(detail_lines)


def _database_service_alert_name(service_key: str) -> str:
    return {
        "postgres": "POSTGRES",
        "mssql": "MSSQL",
    }.get(service_key, service_key.upper())


def _format_database_event_time(value: datetime) -> str:
    return value.astimezone(
        ZoneInfo(SCHEDULER_TIMEZONE_NAME)
    ).strftime("%Y-%m-%d %H:%M:%S %Z")


def _format_database_outage_duration(
    started_at: datetime,
    ended_at: datetime,
) -> str:
    total_seconds = max(0, int((ended_at - started_at).total_seconds()))
    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    parts = []
    if days:
        parts.append(f"{days} d")
    if hours or days:
        parts.append(f"{hours} h")
    if minutes or hours or days:
        parts.append(f"{minutes} min")
    parts.append(f"{seconds} s")
    return " ".join(parts)


def _build_database_recovery_body(
    events: tuple[DatabaseAvailabilityEvent, ...],
    *,
    include_technical_details: bool,
    job_id: str,
) -> str:
    sections = []
    for event in events:
        ended_at = event.outage_ended_at or event.occurred_at
        lines = [
            f"Dostupnost {_database_service_alert_name(event.service_key)} obnovena",
            f"Nedostupnost od: {_format_database_event_time(event.outage_started_at)}",
            f"Dostupnost od: {_format_database_event_time(ended_at)}",
            (
                "Doba nedostupnosti: "
                f"{_format_database_outage_duration(event.outage_started_at, ended_at)}"
            ),
        ]
        if include_technical_details:
            lines.extend(
                (
                    f"Job: {job_id}",
                    f"Pocet neuspesnych kontrol: {event.failed_check_count}",
                    f"Posledni duvod: {event.reason or '-'}",
                )
            )
        sections.append("\n".join(lines))
    return "\n\n".join(sections)


def _build_runtime_availability_detail_body(
    failures: tuple[RuntimeCheckFailure, ...],
    *,
    brief_body: str,
) -> str:
    detail_lines = [
        brief_body,
        "",
        "Technicke detaily",
        f"Detekovano: {_format_scheduler_time(datetime.now().astimezone())}",
    ]
    for failure in failures:
        details = [failure.alert_text]
        if failure.target:
            details.append(f"cil={failure.target}")
        if failure.reason:
            details.append(f"duvod={failure.reason}")
        detail_lines.append(" | ".join(details))
    return "\n".join(detail_lines)


def _deliver_database_availability_alert(
    failures: tuple[DatabaseCheckFailure, ...],
    *,
    job_id: str,
) -> bool:
    try:
        return _send_database_availability_alert(failures, job_id=job_id)
    except Exception as alert_error:
        logger.error(
            "DATABASE ALERT FAILED | id=%s | reason=%s",
            job_id,
            _format_scheduler_reason(alert_error),
            exc_info=True,
        )
        return False


def _deliver_database_recovery_alert(
    events: tuple[DatabaseAvailabilityEvent, ...],
    *,
    job_id: str,
) -> bool:
    try:
        return _send_database_recovery_alert(events, job_id=job_id)
    except Exception as alert_error:
        logger.error(
            "DATABASE RECOVERY ALERT FAILED | id=%s | reason=%s",
            job_id,
            _format_scheduler_reason(alert_error),
            exc_info=True,
        )
        return False


def _deliver_runtime_availability_alert(
    failures: tuple[RuntimeCheckFailure, ...],
) -> bool:
    try:
        return _send_runtime_availability_alert(failures)
    except Exception as alert_error:
        logger.error(
            "RUNTIME ALERT FAILED | reason=%s",
            _format_scheduler_reason(alert_error),
            exc_info=True,
        )
        return False


def _deliver_scheduler_alert(**kwargs) -> None:
    try:
        _send_scheduler_alert(**kwargs)
    except Exception as alert_error:
        logger.error(
            "SCHEDULER ALERT FAILED | id=%s | scheduled=%s | reason=%s",
            kwargs.get("job_id"),
            kwargs.get("scheduled_time"),
            _format_scheduler_reason(alert_error),
            exc_info=True,
        )


def _run_consumption_supervision(event, *, successful: bool) -> None:
    """Observe completed water jobs without changing their result or alerts."""
    if event.job_id not in {"quarter_hour_job", "daily_vodomery_branch_report_job"}:
        return
    try:
        from local_monitoring_agents.consumption import PRAGUE, record_check

        scheduled = event.scheduled_run_time
        kind = "quarter_hour" if event.job_id == "quarter_hour_job" else "daily"
        report_date = (scheduled.astimezone(PRAGUE).date() - timedelta(days=1)) if kind == "daily" else None
        record_check(
            kind, f"{event.job_id}:{scheduled.isoformat()}",
            successful=successful, report_date=report_date,
        )
    except Exception:
        logger.exception("WATER CONSUMPTION SUPERVISION FAILED | id=%s", event.job_id)


def job_success_listener(event):
    metrics = get_metrics_store()
    try:
        if isinstance(event.retval, SkippedJobResult):
            metrics.record_job_skipped(event.job_id, event.retval.reason)
            _sync_job_next_run(event.job_id)
            _run_consumption_supervision(event, successful=False)
            logger.warning(
                "JOB SKIPPED | id=%s | scheduled=%s | reason=%s | locks=%s",
                event.job_id,
                event.scheduled_run_time,
                event.retval.reason,
                ",".join(event.retval.lock_names),
            )
            return
        metrics.record_job_success(event.job_id)
        _sync_job_next_run(event.job_id)
        _run_consumption_supervision(event, successful=True)
        logger.info(
            "JOB SUCCESS | id=%s | scheduled=%s",
            event.job_id,
            event.scheduled_run_time
        )
    except Exception as e:
        logger.error("JOB SUCCESS LISTENER FAILED | id=%s | reason=%s", event.job_id, e, exc_info=True)



def job_error_listener(event):
    metrics = get_metrics_store()
    if event.exception:
        metrics.record_job_error(event.job_id)
        _sync_job_next_run(event.job_id)
        _run_consumption_supervision(event, successful=False)
        reason = _format_scheduler_reason(event.exception)
        targets = _extract_scheduler_targets(event.exception)
        log_message = "JOB ERROR | id=%s | scheduled=%s | reason=%s"
        log_args = [
            event.job_id,
            event.scheduled_run_time,
            reason or "-",
        ]
        if targets:
            log_message += " | targets=%s"
            log_args.append(",".join(targets))

        event_traceback = (getattr(event, "traceback", None) or "").strip()
        if event_traceback:
            log_message = f"{log_message}\n%s"
            log_args.append(event_traceback)

        logger.error(log_message, *log_args)

        _deliver_scheduler_alert(
            job_id=event.job_id,
            status_text="spadl",
            description="Naplanovany job scheduleru skoncil chybou a vyzaduje kontrolu.",
            scheduled_time=event.scheduled_run_time,
            reason=reason,
            targets=targets,
        )

    elif event.code == EVENT_JOB_MISSED:
        metrics.record_job_error(event.job_id)
        _sync_job_next_run(event.job_id)
        _run_consumption_supervision(event, successful=False)
        logger.error(
            "JOB MISSED | id=%s | scheduled=%s",
            event.job_id,
            event.scheduled_run_time
        )

        _deliver_scheduler_alert(
            job_id=event.job_id,
            status_text="nebyl spusten",
            description="Job scheduleru nebyl spusten v planovanem case.",
            scheduled_time=event.scheduled_run_time,
            reason="job byl zmeskan (misfire)",
        )


def job_max_instances_listener(event):
    get_metrics_store().record_job_skipped(event.job_id, "max_instances")
    _sync_job_next_run(event.job_id)
    logger.warning(
        "JOB SKIPPED | id=%s | scheduled=%s | reason=max_instances",
        event.job_id,
        ",".join(str(run_time) for run_time in event.scheduled_run_times),
    )



def SOFTLINK_save_to_database_all():
    from moduly.mereni.elektromery.SOFTLINK.SOFTLINK_data_z_dotazu import SOFTLINK_dotaz
    from moduly.mereni.elektromery.SOFTLINK.SOFTLINK_to_database import SOFTLINK_to_database_mereni

    mssql_result = SOFTLINK_to_database_mereni(SOFTLINK_dotaz())
    postgres_result = elektromery_db_import()
    return {
        "mssql_import": mssql_result,
        "postgres_import": postgres_result,
    }


def elektromery_softlink_monitoring_import():
    return elektromery_db_import()


def daily_web_monitor_job():
    session = get_session_pg()
    failures = []
    failure_causes = []

    try:
        monitory = session.query(Monitor).all()
        for monitor in monitory:
            try:
                vyrazy = json.loads(monitor.vyrazy)
                if not vyrazy:
                    monitor.last_run =utc_now_naive()
                    session.commit()
                    continue

                # Hledání nových výskytů
                nove_vyskyt = hledat_nove_vyskyt(monitor, vyrazy, session)

                # Aktualizace last_run vždy
                monitor.last_run = utc_now_naive()

                if nove_vyskyt:
                    notified_count = notify_new_results_for_monitor(session, monitor, nove_vyskyt)
                    logger.info(f'Nové výskyty na "{monitor.url}": {notified_count}')

                session.commit()

            except Exception as exc:
                session.rollback()  # reset session po chybě v transakci
                failures.append((monitor.url, _format_scheduler_reason(exc)))
                failure_causes.append(exc)

        if failures:
            failure_summary = _format_monitor_failures(failures)
            error = SchedulerContextError(
                f"Web monitor selhal pro {len(failures)} cil(e): {failure_summary}",
                alert_targets=tuple(url for url, _ in failures),
                alert_reason=failure_summary,
            )
            if len(failure_causes) == 1:
                raise error from failure_causes[0]
            raise error

    finally:
        session.close()

    logger.info("Web monitor job dokončen")







def safe_call(fn, *args, step_id: str | None = None, **kwargs):
    resolved_step_id = fn.__name__ if step_id is None else str(step_id).strip()
    if not resolved_step_id:
        raise ValueError("Scheduler step_id must not be empty")
    start = time.time()
    try:
        logger.info("START %s", resolved_step_id)
        result = fn(*args, **kwargs)
        get_metrics_store().record_job_success(
            resolved_step_id,
            round(time.time() - start, 2),
        )
        return result
    except SchedulerContextError:
        get_metrics_store().record_job_error(
            resolved_step_id,
            round(time.time() - start, 2),
        )
        raise
    except Exception as exc:
        get_metrics_store().record_job_error(
            resolved_step_id,
            round(time.time() - start, 2),
        )
        raise SchedulerContextError(
            f"Selhal krok '{resolved_step_id}'",
            alert_targets=(resolved_step_id,),
            alert_reason=_format_scheduler_reason(exc),
        ) from exc
    finally:
        duration = round(time.time() - start, 2)
        logger.info("DONE %s | duration=%ss", resolved_step_id, duration)


def _run_independent_scheduler_steps(*steps) -> None:
    failures = []
    for step in steps:
        try:
            safe_call(step)
        except SchedulerContextError as exc:
            step_name = getattr(step, "__name__", str(step))
            failure_targets = exc.alert_targets or (step_name,)
            logger.warning(
                "SCHEDULER STEP FAILED | step=%s | reason=%s | continuing=true",
                step_name,
                exc.alert_reason or str(exc),
            )
            failures.append((failure_targets, exc))

    if not failures:
        return

    alert_targets = []
    alert_reasons = []
    for failure_targets, exc in failures:
        for target in failure_targets:
            if target not in alert_targets:
                alert_targets.append(target)
        reason = exc.alert_reason or _format_scheduler_reason(exc)
        alert_reasons.append(f"{','.join(failure_targets)} ({reason})")

    error = SchedulerContextError(
        f"Selhaly nezavisle kroky jobu: {', '.join(alert_targets)}",
        alert_targets=tuple(alert_targets),
        alert_reason="; ".join(alert_reasons),
    )
    raise error from failures[0][1]




# -------------------------
# Wrapper pro zamezení paralelního běhu
# -------------------------
def _resolve_job_lock_names(fn, decorator_lock_names=()) -> tuple[str, ...]:
    configured_lock_names = tuple(decorator_lock_names or ())
    if configured_lock_names:
        return tuple(dict.fromkeys(configured_lock_names))

    existing_lock_names = tuple(getattr(fn, "__scheduler_lock_names__", ()) or ())
    if existing_lock_names:
        return tuple(dict.fromkeys(existing_lock_names))

    return (fn.__name__,)


def _build_locked_job(fn, decorator_lock_names):
    resolved_lock_names = _resolve_job_lock_names(fn, decorator_lock_names)

    @wraps(fn)
    def wrapper(*args, **kwargs):
        acquired_locks = _try_acquire_job_locks(resolved_lock_names)
        if acquired_locks is None:
            return SkippedJobResult(reason="lock_busy", lock_names=resolved_lock_names)
        get_metrics_store().record_job_started(fn.__name__)
        try:
            return fn(*args, **kwargs)
        finally:
            _release_job_locks(acquired_locks)

    wrapper.__scheduler_lock_names__ = resolved_lock_names
    wrapper.__scheduler_unlocked_fn__ = fn
    return wrapper


def locked_job(*decorator_args):
    if decorator_args and callable(decorator_args[0]) and len(decorator_args) == 1:
        return _build_locked_job(decorator_args[0], ())
    return lambda fn: _build_locked_job(fn, decorator_args)


def _database_availability_observations(
    failures: tuple[DatabaseCheckFailure, ...],
) -> tuple[DatabaseAvailabilityObservation, ...]:
    failure_by_key = {failure.key: failure for failure in failures}
    return tuple(
        DatabaseAvailabilityObservation(
            service_key=key,
            service_label=label,
            is_available=key not in failure_by_key,
            reason=(
                failure_by_key[key].reason
                if key in failure_by_key
                else None
            ),
        )
        for key, label, _engine in DATABASE_AVAILABILITY_CHECKS
    )


def _database_failures_from_events(
    events: tuple[DatabaseAvailabilityEvent, ...],
) -> tuple[DatabaseCheckFailure, ...]:
    return tuple(
        DatabaseCheckFailure(
            key=event.service_key,
            label=event.service_label,
            reason=event.reason or "database unavailable",
        )
        for event in events
    )


def _record_and_deliver_database_availability_transitions(
    failures: tuple[DatabaseCheckFailure, ...],
    *,
    job_id: str,
) -> None:
    store = DatabaseAvailabilityStore()
    try:
        store.record_observations(
            _database_availability_observations(failures)
        )
        pending_events = store.load_pending_events()
    except Exception as state_error:
        logger.error(
            "DATABASE AVAILABILITY STATE FAILED | id=%s | reason=%s",
            job_id,
            _format_scheduler_reason(state_error),
            exc_info=True,
        )
        return

    for event_type, grouped_events in groupby(
        pending_events,
        key=lambda event: event.event_type,
    ):
        events = tuple(grouped_events)
        if event_type == "unavailable":
            delivered = _deliver_database_availability_alert(
                _database_failures_from_events(events),
                job_id=job_id,
            )
        elif event_type == "recovered":
            delivered = _deliver_database_recovery_alert(
                events,
                job_id=job_id,
            )
        else:
            logger.error(
                "DATABASE AVAILABILITY EVENT INVALID | id=%s | type=%s",
                job_id,
                event_type,
            )
            delivered = False

        if not delivered:
            continue
        try:
            store.mark_events_delivered(event.id for event in events)
        except Exception as state_error:
            logger.error(
                "DATABASE AVAILABILITY DELIVERY STATE FAILED | id=%s | reason=%s",
                job_id,
                _format_scheduler_reason(state_error),
                exc_info=True,
            )


def _run_database_preflight_or_skip(job_id: str) -> SkippedJobResult | None:
    _run_runtime_availability_monitor()
    try:
        safe_call(check_database_availability)
    except DatabaseAvailabilityError as exc:
        if job_id == DATABASE_AVAILABILITY_MONITOR_JOB_ID:
            _record_and_deliver_database_availability_transitions(
                exc.failures,
                job_id=job_id,
            )
        logger.warning(
            "JOB SKIPPED | id=%s | reason=database_unavailable | failures=%s",
            job_id,
            _format_database_availability_failures(exc.failures),
        )
        return SkippedJobResult(reason="database_unavailable", lock_names=(job_id,))

    if job_id == DATABASE_AVAILABILITY_MONITOR_JOB_ID:
        _record_and_deliver_database_availability_transitions(
            (),
            job_id=job_id,
        )
    return None







# -------------------------
# Definice jednotlivých jobů
# -------------------------
#
# Přesné časy běhu jsou definované v `core.scheduler.job_schedule`.

# Import SCVK vodomeru, konsolidace vodomeru, plynomeru, kalorimetru a manometru,
# scoring, eventy a alerting.
@locked_job
def quarter_hour_job():
    preflight_result = _run_database_preflight_or_skip("quarter_hour_job")
    if preflight_result is not None:
        return preflight_result

    safe_call(SCVK_save_to_database_all)
    safe_call(vodomery_db_import)
    active_model_version = safe_call(get_runtime_model_version)
    active_event_result = {
        "active_event_ids": [],
        "resolved_event_ids": [],
    }

    for model_version in get_candidate_model_versions():
        safe_call(
            score_new_measurements,
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
            use_per_identifier_selection=model_version == active_model_version,
            selection_mode=SELECTION_MODE_ACTIVE,
        )
        event_result = safe_call(
            detect_events_from_scores,
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
        )
        if model_version == active_model_version:
            active_event_result = event_result

    safe_call(
        process_vodomery_alerts,
        active_event_ids=active_event_result.get("active_event_ids", []),
        resolved_event_ids=active_event_result.get("resolved_event_ids", []),
    )
    safe_call(process_vodomery_branch_limit_prediction_alerts)
    safe_call(plynomery_db_import)
    active_plynomery_model_version = safe_call(
        get_plynomery_runtime_model_version,
        step_id="get_plynomery_runtime_model_version",
    )
    active_plynomery_event_result = {
        "active_event_ids": [],
        "resolved_event_ids": [],
    }
    for model_version in get_plynomery_candidate_model_versions():
        safe_call(
            score_new_plynomery_measurements,
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
            use_per_identifier_selection=(
                model_version == active_plynomery_model_version
            ),
            selection_mode=SELECTION_MODE_ACTIVE,
            step_id="score_new_plynomery_measurements",
        )
        plynomery_event_result = safe_call(
            detect_plynomery_events_from_scores,
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
            step_id="detect_plynomery_events_from_scores",
        )
        if model_version == active_plynomery_model_version:
            active_plynomery_event_result = plynomery_event_result
    safe_call(
        process_plynomery_alerts,
        active_event_ids=active_plynomery_event_result.get("active_event_ids", []),
        resolved_event_ids=active_plynomery_event_result.get("resolved_event_ids", []),
    )
    safe_call(kalorimetry_db_import)
    safe_call(
        score_new_kalorimetry_measurements,
        bootstrap_to_latest_if_missing=True,
        selection_mode=SELECTION_MODE_ACTIVE,
        step_id="score_new_kalorimetry_measurements",
    )
    safe_call(
        detect_kalorimetry_events_from_scores,
        model_version=1,
        bootstrap_to_latest_if_missing=True,
        step_id="detect_kalorimetry_events_from_scores",
    )
    safe_call(manometry_db_import)

# Denní web monitoring.
@locked_job
def daily_seven_and_two_job():
    preflight_result = _run_database_preflight_or_skip("daily_seven_and_two_job")
    if preflight_result is not None:
        return preflight_result

    safe_call(daily_web_monitor_job)


# Nocni synchronizace meteo dat a SOFTLINK elektromeru.
@locked_job
def daily_job():
    preflight_result = _run_database_preflight_or_skip("daily_job")
    if preflight_result is not None:
        return preflight_result

    _run_independent_scheduler_steps(
        meteo_sync,
        SOFTLINK_save_to_database_all,
    )


# Denní email report větví vodoměrů.
@locked_job
def daily_vodomery_branch_report_job():
    preflight_result = _run_database_preflight_or_skip("daily_vodomery_branch_report_job")
    if preflight_result is not None:
        return preflight_result

    safe_call(send_daily_vodomery_branch_report)
    safe_call(send_daily_vodomery_billing_summary_report)


# Týdenní rebuild profilů vodoměrů i plynoměrů a report větví vodoměrů.
@locked_job
def weekly_job():
    preflight_result = _run_database_preflight_or_skip("weekly_job")
    if preflight_result is not None:
        return preflight_result

    rebuild_result = safe_call(rebuild_profiles)
    plynomery_rebuild_result = safe_call(
        rebuild_plynomery_profiles,
        step_id="rebuild_plynomery_profiles",
    )
    safe_call(rebuild_current_kalorimetry_snapshots)
    safe_call(send_vodomery_model_rebuild_report, rebuild_result)
    safe_call(send_plynomery_model_rebuild_report, plynomery_rebuild_result)
    safe_call(send_weekly_vodomery_branch_report)
    safe_call(send_weekly_vodomery_billing_summary_report)
    safe_call(send_weekly_elektromery_branch_report)
    safe_call(send_weekly_new_elektromery_report)


# Týdenní email report SmartFuelPass.
@locked_job
def smartfuelpass_weekly_report_job():
    preflight_result = _run_database_preflight_or_skip("smartfuelpass_weekly_report_job")
    if preflight_result is not None:
        return preflight_result

    safe_call(send_charge_sessions_report_email)


# Měsíční reporty spotřeb.
@locked_job
def monthly_job():
    preflight_result = _run_database_preflight_or_skip("monthly_job")
    if preflight_result is not None:
        return preflight_result

    safe_call(send_monthly_vodomery_consumption_report)
    safe_call(send_monthly_vodomery_branch_report)
    safe_call(send_monthly_vodomery_billing_summary_report)
    safe_call(send_monthly_b1_consumption_report)
    safe_call(send_monthly_jordan_consumption_report)
    safe_call(send_monthly_elektromery_branch_report)


@locked_job
def monthly_b1_v1_consumption_report_job():
    reference_date = prague_today()
    if not is_last_czech_business_day(reference_date):
        logger.info(
            "JOB SKIPPED | id=monthly_b1_v1_consumption_report_job "
            "| reason=not_last_czech_business_day | date=%s",
            reference_date.isoformat(),
        )
        return SkippedJobResult(
            reason="not_last_czech_business_day",
            lock_names=("monthly_b1_v1_consumption_report_job",),
        )

    preflight_result = _run_database_preflight_or_skip(
        "monthly_b1_v1_consumption_report_job"
    )
    if preflight_result is not None:
        return preflight_result

    safe_call(vodomery_db_import)
    return safe_call(
        send_monthly_b1_v1_consumption_report,
        reference_date=reference_date,
    )


def _run_vodomery_scoring_step() -> None:
    active_model_version = get_runtime_model_version()
    for model_version in get_candidate_model_versions():
        score_new_measurements(
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
            use_per_identifier_selection=model_version == active_model_version,
            selection_mode=SELECTION_MODE_ACTIVE,
        )


def _run_vodomery_event_detection_step() -> None:
    for model_version in get_candidate_model_versions():
        detect_events_from_scores(
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
        )


def _run_vodomery_alerting_step() -> None:
    active_model_version = get_runtime_model_version()
    score_new_measurements(
        model_version=active_model_version,
        bootstrap_to_latest_if_missing=True,
        use_per_identifier_selection=True,
        selection_mode=SELECTION_MODE_ACTIVE,
    )
    event_result = detect_events_from_scores(
        model_version=active_model_version,
        bootstrap_to_latest_if_missing=True,
    )
    process_vodomery_alerts(
        active_event_ids=event_result.get("active_event_ids", []),
        resolved_event_ids=event_result.get("resolved_event_ids", []),
    )


def _run_plynomery_scoring_step() -> None:
    active_model_version = get_plynomery_runtime_model_version()
    for model_version in get_plynomery_candidate_model_versions():
        score_new_plynomery_measurements(
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
            use_per_identifier_selection=model_version == active_model_version,
            selection_mode=SELECTION_MODE_ACTIVE,
        )


def _run_plynomery_event_detection_step() -> None:
    for model_version in get_plynomery_candidate_model_versions():
        detect_plynomery_events_from_scores(
            model_version=model_version,
            bootstrap_to_latest_if_missing=True,
        )


def _run_plynomery_alerting_step() -> None:
    active_model_version = get_plynomery_runtime_model_version()
    score_new_plynomery_measurements(
        model_version=active_model_version,
        bootstrap_to_latest_if_missing=True,
        use_per_identifier_selection=True,
        selection_mode=SELECTION_MODE_ACTIVE,
    )
    event_result = detect_plynomery_events_from_scores(
        model_version=active_model_version,
        bootstrap_to_latest_if_missing=True,
    )
    process_plynomery_alerts(
        active_event_ids=event_result.get("active_event_ids", []),
        resolved_event_ids=event_result.get("resolved_event_ids", []),
    )


def _run_kalorimetry_scoring_step() -> None:
    score_new_kalorimetry_measurements(
        bootstrap_to_latest_if_missing=True,
        selection_mode=SELECTION_MODE_ACTIVE,
    )


def _run_kalorimetry_event_detection_step() -> None:
    detect_kalorimetry_events_from_scores(
        model_version=1,
        bootstrap_to_latest_if_missing=True,
    )


def _run_vodomery_model_rebuild_report_step() -> None:
    rebuild_result = rebuild_profiles()
    send_vodomery_model_rebuild_report(rebuild_result)


def _run_plynomery_model_rebuild_report_step() -> None:
    rebuild_result = rebuild_plynomery_profiles()
    send_plynomery_model_rebuild_report(rebuild_result)


def _run_elektromery_softlink_vt_nt_backfill_dry_run() -> dict[str, object]:
    return backfill_softlink_tariff_columns(apply=False)


def _get_job_functions():
    return {
        "quarter_hour_job": quarter_hour_job,
        "daily_seven_and_two_job": daily_seven_and_two_job,
        "daily_job": daily_job,
        "daily_vodomery_branch_report_job": daily_vodomery_branch_report_job,
        "weekly_job": weekly_job,
        "smartfuelpass_weekly_report_job": smartfuelpass_weekly_report_job,
        "monthly_job": monthly_job,
        "monthly_b1_v1_consumption_report_job": monthly_b1_v1_consumption_report_job,
    }


def _get_manual_run_specs() -> dict[str, ManualRunnableSpec]:
    manual_specs: dict[str, ManualRunnableSpec] = {}

    job_functions = _get_job_functions()
    for job_spec in get_scheduler_job_specs():
        job_fn = job_functions[job_spec.id]
        manual_specs[job_spec.id] = ManualRunnableSpec(
            id=job_spec.id,
            label=job_spec.label,
            description=job_spec.description,
            run_fn=getattr(job_fn, "__scheduler_unlocked_fn__", job_fn),
            lock_names=_resolve_job_lock_names(job_fn),
            is_scheduled=True,
            kind="job",
        )

    internal_step_specs = (
        ManualRunnableSpec(
            id="check_database_availability",
            label="Kontrola dostupnosti databazi",
            description="Preflight kontrola dostupnosti PostgreSQL a MS SQL.",
            run_fn=check_database_availability,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="vodomery_db_import",
            label="Import vodomeru",
            description="Import aktualnich vodomernych mereni do databaze.",
            run_fn=vodomery_db_import,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="get_runtime_model_version",
            label="Aktivni model vodomeru",
            description="Nacteni aktivni runtime verze modelu vodomeru.",
            run_fn=get_runtime_model_version,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="score_new_measurements",
            label="Scoring vodomeru",
            description="Scoring novych vodomernych mereni pro vsechny kandidacni modely.",
            run_fn=_run_vodomery_scoring_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="detect_events_from_scores",
            label="Detekce eventu vodomeru",
            description="Detekce eventu z naskorovanych vodomernych mereni pro vsechny kandidacni modely.",
            run_fn=_run_vodomery_event_detection_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="process_vodomery_alerts",
            label="Zpracovani alertu vodomeru",
            description="Zpracovani vodomernych alertu pro aktivni model vcetne potrebneho score a event detection.",
            run_fn=_run_vodomery_alerting_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="plynomery_db_import",
            label="Import plynomeru",
            description="Import aktualnich plynomernych mereni do databaze.",
            run_fn=plynomery_db_import,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="get_plynomery_runtime_model_version",
            label="Aktivni model plynomeru",
            description="Nacteni aktivni runtime verze modelu plynomeru.",
            run_fn=get_plynomery_runtime_model_version,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="score_new_plynomery_measurements",
            label="Scoring plynomeru",
            description="Scoring novych plynomernych mereni pro vsechny kandidacni modely.",
            run_fn=_run_plynomery_scoring_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="detect_plynomery_events_from_scores",
            label="Detekce eventu plynomeru",
            description="Detekce eventu z naskorovanych plynomernych mereni pro vsechny kandidacni modely.",
            run_fn=_run_plynomery_event_detection_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="process_plynomery_alerts",
            label="Zpracovani alertu plynomeru",
            description="Zpracovani plynomernych alertu pro aktivni model vcetne potrebneho score a event detection.",
            run_fn=_run_plynomery_alerting_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="kalorimetry_db_import",
            label="Import kalorimetru",
            description="Import aktualnich kalorimetrickych mereni z MSSQL do monitoring.Mereni_kalorimetry_vse.",
            run_fn=kalorimetry_db_import,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="score_new_kalorimetry_measurements",
            label="Scoring kalorimetru",
            description="Scoring novych kalorimetrickych mereni pres aktivni periodicke snapshoty.",
            run_fn=_run_kalorimetry_scoring_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="detect_kalorimetry_events_from_scores",
            label="Detekce eventu kalorimetru",
            description="Detekce kalorimetrickych SPIKE a SUSTAINED_HIGH_USAGE eventu bez alert delivery.",
            run_fn=_run_kalorimetry_event_detection_step,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="manometry_db_import",
            label="Import manometru",
            description="Import aktualnich tlakovych mereni manometru do monitoring.Mereni_manometry_vse.",
            run_fn=manometry_db_import,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="SCVK_save_to_database_all",
            label="Import SCVK vodomeru",
            description="Ctvrt hodinovy import SCVK vodomernych dat do databaze pred konsolidaci vodomeru.",
            run_fn=SCVK_save_to_database_all,
            lock_names=("quarter_hour_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="daily_web_monitor_job",
            label="Web monitoring",
            description="Denni kontrola monitorovanych webu a notifikace novych vyskytu.",
            run_fn=daily_web_monitor_job,
            lock_names=("daily_seven_and_two_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="meteo_sync",
            label="Synchronizace meteo dat",
            description="Synchronizace meteorologickych dat pro dalsi vyhodnoceni.",
            run_fn=meteo_sync,
            lock_names=("daily_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="SOFTLINK_save_to_database_all",
            label="Import SOFTLINK elektromeru",
            description="Denni import SOFTLINK elektromernych mereni vcetne VT/NT/TOTAL do databaze.",
            run_fn=SOFTLINK_save_to_database_all,
            lock_names=("daily_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="elektromery_softlink_monitoring_import",
            label="Import SOFTLINK elektromeru do PostgreSQL",
            description=(
                "Kontrolovany import novych SOFTLINK elektromernych mereni z MSSQL "
                "do monitoring.Mereni_elektromery_vse vcetne VT/NT/TOTAL bez volani SOFTLINK API."
            ),
            run_fn=elektromery_softlink_monitoring_import,
            lock_names=("daily_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="elektromery_softlink_vt_nt_backfill_dry_run",
            label="Kontrola VT/NT backfillu elektromeru",
            description="Bezpecny dry-run doplneni historickych SOFTLINK VT/NT/TOTAL sloupcu bez zapisu.",
            run_fn=_run_elektromery_softlink_vt_nt_backfill_dry_run,
            lock_names=("daily_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_daily_vodomery_branch_report",
            label="Denni report vetvi vodomeru",
            description="Odeslani denniho email reportu vetvi vodomeru.",
            run_fn=send_daily_vodomery_branch_report,
            lock_names=("daily_vodomery_branch_report_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_daily_vodomery_billing_summary_report",
            label="Denni souhrn SCVK vs. odberna mista",
            description="Odeslani denniho souhrnneho reportu SČVK vodomeru proti odbernym mistum.",
            run_fn=send_daily_vodomery_billing_summary_report,
            lock_names=("daily_vodomery_branch_report_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="rebuild_profiles",
            label="Rebuild modelu vodomeru",
            description="Tydenni rebuild profilu a modelovych podkladu pro vodomery.",
            run_fn=rebuild_profiles,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="rebuild_plynomery_profiles",
            label="Rebuild modelu plynomeru",
            description="Tydenni rebuild profilu a modelovych podkladu pro plynomery.",
            run_fn=rebuild_plynomery_profiles,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_vodomery_model_rebuild_report",
            label="Report rebuildu vodomeru",
            description="Odeslani reportu z rebuildu vodomeru vcetne pripravy potrebnych vystupu.",
            run_fn=_run_vodomery_model_rebuild_report_step,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_plynomery_model_rebuild_report",
            label="Report rebuildu plynomeru",
            description="Odeslani reportu z rebuildu plynomeru vcetne pripravy potrebnych vystupu.",
            run_fn=_run_plynomery_model_rebuild_report_step,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_weekly_vodomery_branch_report",
            label="Tydenni report vetvi vodomeru",
            description="Odeslani tydenniho email reportu vetvi vodomeru.",
            run_fn=send_weekly_vodomery_branch_report,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_weekly_vodomery_billing_summary_report",
            label="Tydenni souhrn SCVK vs. odberna mista",
            description="Odeslani tydenniho souhrnneho reportu SČVK vodomeru proti odbernym mistum.",
            run_fn=send_weekly_vodomery_billing_summary_report,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_weekly_elektromery_branch_report",
            label="Tydenni report elektromeru",
            description="Odeslani tydenniho email reportu spotreby elektromeru po trafostanicich.",
            run_fn=send_weekly_elektromery_branch_report,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_weekly_new_elektromery_report",
            label="Tydenni kontrola novych elektromeru",
            description="Kontrola novych SOFTLINK zarizeni a odeslani email reportu.",
            run_fn=send_weekly_new_elektromery_report,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_charge_sessions_report_email",
            label="Odeslani SmartFuelPass PDF emailu",
            description="Odeslani tydenniho PDF email reportu SmartFuelPass.",
            run_fn=send_charge_sessions_report_email,
            lock_names=("smartfuelpass_weekly_report_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_vodomery_consumption_report",
            label="Mesicni report spotreby vodomeru",
            description="Odeslani mesicniho reportu spotreby vodomeru.",
            run_fn=send_monthly_vodomery_consumption_report,
            lock_names=("monthly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_vodomery_branch_report",
            label="Mesicni report vetvi vodomeru",
            description="Odeslani mesicniho reportu vetvi vodomeru.",
            run_fn=send_monthly_vodomery_branch_report,
            lock_names=("monthly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_vodomery_billing_summary_report",
            label="Mesicni souhrn SCVK vs. odberna mista",
            description="Odeslani mesicniho souhrnneho reportu SČVK vodomeru proti odbernym mistum.",
            run_fn=send_monthly_vodomery_billing_summary_report,
            lock_names=("monthly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_b1_consumption_report",
            label="Mesicni report spotreby B1",
            description="Odeslani mesicniho reportu spotreby objektu B1.",
            run_fn=send_monthly_b1_consumption_report,
            lock_names=("monthly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="rebuild_current_kalorimetry_snapshots",
            label="Rebuild modelu kalorimetru",
            description="Tydenni idempotentni rebuild aktivnich kalorimetrickych snapshotu po forecast preflightu.",
            run_fn=rebuild_current_kalorimetry_snapshots,
            lock_names=("weekly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_b1_v1_consumption_report",
            label="Mesicni report spotreby B1_V1",
            description=(
                "Odeslani reportu B1_V1 za posledni uzavreny interval "
                "ceskych pracovnich dni."
            ),
            run_fn=send_monthly_b1_v1_consumption_report,
            lock_names=("monthly_b1_v1_consumption_report_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_jordan_consumption_report",
            label="Mesicni report spotreby JORDAN",
            description="Odeslani mesicniho reportu spotreby objektu JORDAN.",
            run_fn=send_monthly_jordan_consumption_report,
            lock_names=("monthly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
        ManualRunnableSpec(
            id="send_monthly_elektromery_branch_report",
            label="Mesicni report elektromeru",
            description="Odeslani mesicniho email reportu spotreby elektromeru po trafostanicich.",
            run_fn=send_monthly_elektromery_branch_report,
            lock_names=("monthly_job",),
            is_scheduled=False,
            kind="internal_step",
        ),
    )

    manual_specs.update({spec.id: spec for spec in internal_step_specs})
    return manual_specs


def get_manual_run_specs() -> dict[str, ManualRunnableSpec]:
    return _get_manual_run_specs()


def get_current_scheduler_metric_ids() -> set[str]:
    # This automatic step intentionally has no standalone manual-run entry.
    return set(get_manual_run_specs()) | {
        "process_vodomery_branch_limit_prediction_alerts",
    } | {spec.id for spec in get_scheduler_job_specs()}


def _run_manual_job(manual_spec: ManualRunnableSpec, *, requested_at: datetime) -> None:
    metrics = get_metrics_store()
    started_at = datetime.now().astimezone()
    start = time.time()
    logger.info(
        "JOB MANUAL START | id=%s | requested=%s | started=%s",
        manual_spec.id,
        requested_at,
        started_at,
    )

    try:
        result = manual_spec.run_fn()
        duration = round(time.time() - start, 2)
        if isinstance(result, SkippedJobResult):
            metrics.record_job_skipped(manual_spec.id, result.reason)
            _sync_job_next_run(manual_spec.id)
            logger.warning(
                "JOB MANUAL SKIPPED | id=%s | reason=%s | locks=%s",
                manual_spec.id,
                result.reason,
                ",".join(result.lock_names),
            )
            return

        metrics.record_job_success(manual_spec.id, duration)
        _sync_job_next_run(manual_spec.id)
        logger.info(
            "JOB MANUAL SUCCESS | id=%s | duration=%ss",
            manual_spec.id,
            duration,
        )
    except Exception as exc:
        duration = round(time.time() - start, 2)
        metrics.record_job_error(manual_spec.id, duration)
        _sync_job_next_run(manual_spec.id)
        reason = _format_scheduler_reason(exc)
        targets = _extract_scheduler_targets(exc)
        logger.error(
            "JOB MANUAL ERROR | id=%s | requested=%s | duration=%ss | reason=%s",
            manual_spec.id,
            requested_at,
            duration,
            reason or "-",
            exc_info=True,
        )
        _deliver_scheduler_alert(
            job_id=manual_spec.id,
            status_text="manual run error",
            description="Rucne spusteny job scheduleru skoncil chybou.",
            scheduled_time=requested_at,
            reason=reason,
            targets=targets,
        )


def _run_manual_job_worker(
    manual_spec: ManualRunnableSpec,
    acquired_locks: _AcquiredJobLocks,
    *,
    requested_at: datetime,
) -> None:
    try:
        _ensure_scheduler_file_logging()
        _run_manual_job(manual_spec, requested_at=requested_at)
    finally:
        _release_job_locks(acquired_locks)


def trigger_manual_job(job_id: str) -> ManualJobTriggerResult:
    manual_spec = get_manual_run_specs().get(job_id)
    if manual_spec is None:
        raise KeyError(job_id)

    requested_at = datetime.now().astimezone()
    acquired_locks = _try_acquire_job_locks(manual_spec.lock_names)
    if acquired_locks is None:
        return ManualJobTriggerResult(
            job_id=job_id,
            status="busy",
            detail="Job uz prave bezi nebo ceka na uvolneni sdileneho locku.",
            requested_at=requested_at,
        )

    worker = threading.Thread(
        target=_run_manual_job_worker,
        name=f"scheduler-manual-{job_id}",
        args=(manual_spec, acquired_locks),
        kwargs={"requested_at": requested_at},
        daemon=True,
    )

    try:
        worker.start()
    except Exception:
        _release_job_locks(acquired_locks)
        raise

    return ManualJobTriggerResult(
        job_id=job_id,
        status="started",
        detail="Jednorazovy manualni beh byl prijat a spusten na pozadi.",
        requested_at=requested_at,
    )














# -------------------------
# Hlavní funkce scheduleru
# -------------------------
def main_scheduler():
    global logger

    scheduler_process_lock = _try_acquire_process_lock("scheduler_process")
    if scheduler_process_lock is None:
        logger.warning("Scheduler uz bezi v jinem procesu; dalsi instance nebude spustena.")
        return

    try:
        logger = setup_logging(enable_file=True)
        _run_main_scheduler_loop()
    finally:
        _set_scheduler_instance(None)
        _release_process_lock(scheduler_process_lock)


def _run_main_scheduler_loop():
    scheduler = BackgroundScheduler(
        timezone=SCHEDULER_TIMEZONE_NAME,
        job_defaults={
            "coalesce": True,
            "misfire_grace_time": SCHEDULER_MISFIRE_GRACE_SECONDS,
            "max_instances": 1
        }
    )


    # -------------------------
    # Naplánování jobů podle centrální specifikace v core.scheduler.job_schedule
    # -------------------------
    job_functions = _get_job_functions()
    for job_spec in get_scheduler_job_specs():
        scheduler.add_job(
            job_functions[job_spec.id],
            job_spec.build_trigger(),
            id=job_spec.id,
            **job_spec.scheduler_kwargs,
        )



    # --- Listeners ---
    scheduler.add_listener(job_error_listener, EVENT_JOB_ERROR | EVENT_JOB_MISSED)
    scheduler.add_listener(job_success_listener, EVENT_JOB_EXECUTED)
    scheduler.add_listener(job_max_instances_listener, EVENT_JOB_MAX_INSTANCES)

    # --- Start scheduleru ---
    _set_scheduler_instance(scheduler)
    scheduler.start()
    scheduler_metrics = get_metrics_store()
    scheduler_metrics.mark_scheduler_started()
    _sync_all_job_next_runs()
    logger.info("Scheduler spuštěn")

    try:
        while True:
            scheduler_metrics.heartbeat()
            _sync_all_job_next_runs()
            time.sleep(SCHEDULER_HEARTBEAT_TTL_SECONDS)
    except KeyboardInterrupt:
        logger.info("Ukončuji scheduler...")
        scheduler.shutdown()
        scheduler_metrics.mark_scheduler_stopped()
        _set_scheduler_instance(None)





# -------------------------
# Lock
# -------------------------
_LOCK_REGISTRY_GUARD = threading.Lock()
_JOB_LOCKS = {}
_SCHEDULER_INSTANCE = None
_RUNTIME_MONITOR_GUARD = threading.Lock()
_RUNTIME_ALERTED_FAILURE_KEYS: set[str] = set()


def _run_runtime_availability_monitor() -> None:
    global _RUNTIME_ALERTED_FAILURE_KEYS

    with _RUNTIME_MONITOR_GUARD:
        try:
            failures = check_runtime_availability()
        except Exception as exc:
            logger.error(
                "RUNTIME CHECK FAILED | service=monitor | reason=%s",
                _format_scheduler_reason(exc),
                exc_info=True,
            )
            return

        current_failure_keys = {failure.key for failure in failures}
        new_failures = tuple(
            failure
            for failure in failures
            if failure.key not in _RUNTIME_ALERTED_FAILURE_KEYS
        )

        if new_failures:
            if _deliver_runtime_availability_alert(new_failures):
                _RUNTIME_ALERTED_FAILURE_KEYS = current_failure_keys
            else:
                _RUNTIME_ALERTED_FAILURE_KEYS.intersection_update(
                    current_failure_keys
                )
            return

        _RUNTIME_ALERTED_FAILURE_KEYS = current_failure_keys


def _sanitize_lock_name(lock_name: str) -> str:
    return "".join(
        character if character.isalnum() or character in ("-", "_") else "_"
        for character in str(lock_name)
    )


def _lock_file_path(lock_name: str) -> Path:
    return SCHEDULER_LOCKS_DIR / f"{_sanitize_lock_name(lock_name)}.lock"


def _try_acquire_process_lock(lock_name: str) -> _ProcessLockHandle | None:
    SCHEDULER_LOCKS_DIR.mkdir(parents=True, exist_ok=True)
    lock_path = _lock_file_path(lock_name)
    file_handle = lock_path.open("a+b")

    try:
        file_handle.seek(0, 2)
        if file_handle.tell() == 0:
            file_handle.write(b"0")
            file_handle.flush()
        file_handle.seek(0)

        if os.name == "nt":
            msvcrt.locking(file_handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(file_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        file_handle.close()
        return None

    return _ProcessLockHandle(
        lock_name=lock_name,
        lock_path=lock_path,
        file_handle=file_handle,
    )


def _release_process_lock(lock_handle: _ProcessLockHandle) -> None:
    try:
        lock_handle.file_handle.seek(0)
        if os.name == "nt":
            msvcrt.locking(lock_handle.file_handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            fcntl.flock(lock_handle.file_handle.fileno(), fcntl.LOCK_UN)
    finally:
        lock_handle.file_handle.close()


def _try_acquire_job_locks(lock_names) -> _AcquiredJobLocks | None:
    resolved_lock_names = tuple(dict.fromkeys(sorted(lock_names or ())))
    acquired_thread_locks = []
    acquired_process_locks = []

    for lock_name in resolved_lock_names:
        thread_lock = _get_lock(lock_name)
        if not thread_lock.acquire(blocking=False):
            if acquired_thread_locks or acquired_process_locks:
                _release_job_locks(
                    _AcquiredJobLocks(
                        lock_names=resolved_lock_names,
                        thread_locks=tuple(acquired_thread_locks),
                        process_locks=tuple(acquired_process_locks),
                    )
                )
            return None
        acquired_thread_locks.append(thread_lock)

        process_lock = _try_acquire_process_lock(lock_name)
        if process_lock is None:
            _release_job_locks(
                _AcquiredJobLocks(
                    lock_names=resolved_lock_names,
                    thread_locks=tuple(acquired_thread_locks),
                    process_locks=tuple(acquired_process_locks),
                )
            )
            return None
        acquired_process_locks.append(process_lock)

    return _AcquiredJobLocks(
        lock_names=resolved_lock_names,
        thread_locks=tuple(acquired_thread_locks),
        process_locks=tuple(acquired_process_locks),
    )


def _release_job_locks(acquired_locks: _AcquiredJobLocks | None) -> None:
    if acquired_locks is None:
        return

    for process_lock in reversed(acquired_locks.process_locks):
        _release_process_lock(process_lock)
    for thread_lock in reversed(acquired_locks.thread_locks):
        thread_lock.release()


def _get_lock(lock_name):
    with _LOCK_REGISTRY_GUARD:
        job_lock = _JOB_LOCKS.get(lock_name)
        if job_lock is None:
            job_lock = threading.Lock()
            _JOB_LOCKS[lock_name] = job_lock
        return job_lock


def _set_scheduler_instance(scheduler_instance):
    global _SCHEDULER_INSTANCE
    _SCHEDULER_INSTANCE = scheduler_instance


def _sync_job_next_run(job_id: str) -> None:
    scheduler_instance = _SCHEDULER_INSTANCE
    if scheduler_instance is None or not hasattr(scheduler_instance, "get_job"):
        return

    job = scheduler_instance.get_job(job_id)
    next_run = None if job is None else getattr(job, "next_run_time", None)
    get_metrics_store().set_job_next_run(job_id, next_run)


def _sync_all_job_next_runs() -> None:
    scheduler_instance = _SCHEDULER_INSTANCE
    if scheduler_instance is None or not hasattr(scheduler_instance, "get_jobs"):
        return

    get_metrics_store().update_job_next_runs(
        {
            job.id: getattr(job, "next_run_time", None)
            for job in scheduler_instance.get_jobs()
        }
    )


# -------------------------
# Start
# -------------------------
if __name__ == "__main__":
    main_scheduler()


