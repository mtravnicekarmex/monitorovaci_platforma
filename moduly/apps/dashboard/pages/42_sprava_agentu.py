from __future__ import annotations
from datetime import datetime
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from moduly.apps.dashboard.api_client import (
    DashboardApiError,
    get_admin_monitoring_agents as api_get_admin_monitoring_agents,
)
from moduly.apps.dashboard.auth import get_auth_token, require_page_access

st.set_page_config(
    page_title="Sprava agentu",
    page_icon=":material/settings_applications:",
    layout="wide",
)

require_page_access("agent_management")

STATUS_LABELS = {
    "ok": "OK",
    "unknown": "NEZNAMY",
    "degraded": "VAROVANI",
    "unavailable": "NEDOSTUPNY",
    "error": "CHYBA",
}

LOCATION_LABELS = {
    "main_workstation": "Pracovni stanice",
    "supervision_center": "Dohledova stanice",
}

KIND_LABELS = {
    "local_agent": "Lokalni agent",
    "remote_observer": "Vzdaleny dohled",
}

SUMMARY_FIELD_LABELS = {
    "active_state_count": "Aktivni incidenty",
    "audit_contract_version": "Verze audit kontraktu",
    "audit_source": "Zdroj auditu",
    "auto_import_enabled": "Automaticky import",
    "complete_cycle_count": "Dokoncene cykly",
    "contract_version": "Verze kontraktu",
    "cross_run_overlap_count": "Prekryv mezi behy",
    "degraded_job_count": "Joby ve varovani",
    "delivered_event_count_24h": "Dorucene udalosti za 24 h",
    "delivery_enabled": "Test delivery povolena",
    "endpoint_count": "Pocet kontrol",
    "endpoint_set_version": "Verze sady kontrol",
    "error_job_count": "Joby v chybe",
    "failure_count_24h": "Selhani za 24 h",
    "in_progress_cycle_count": "Rozpracovane cykly",
    "incomplete_cycle_count": "Nedokoncene cykly",
    "job_count": "Pocet jobu",
    "latest_heartbeat_status": "Stav posledniho cyklu",
    "latest_observation_count": "Kontroly v poslednim cyklu",
    "latest_transport_failure_count": "Selhane HTTP kontroly",
    "managed_from_dashboard": "Rizeno z dashboardu",
    "outbox_dead_letter_count": "Odlozene alerty",
    "outbox_pending_count": "Cekajici alerty",
    "outbox_sent_count": "Odeslane test alerty",
    "overlap_count": "Prekryv cyklu",
    "pending_event_count": "Cekajici udalosti",
    "poll_interval_seconds": "Interval kontroly",
    "poll_jitter_seconds": "Jitter intervalu",
    "process_run_reentry_count": "Opakovany vstup procesu",
    "recent_transition_count": "Nedavne zmeny",
    "scheduler_running": "Scheduler bezi",
    "service_count": "Pocet sluzeb",
    "shadow_incidents_mode": "Rezim incidentu",
    "shadow_incidents_present": "Incident store dostupny",
    "state_source_connected": "Zdroj stavu pripojen",
    "stale_service_count": "Sluzby bez cerstveho checku",
    "success_count_24h": "Uspesne behy za 24 h",
    "unavailable_service_count": "Nedostupne sluzby",
}

SUMMARY_FIELD_DESCRIPTIONS = {
    "active_state_count": "Pocet incidentu, ktere agent povazuje za stale aktivni.",
    "auto_import_enabled": "Dashboard pred zobrazenim sam nacita nejnovejsi JSON z incoming slozky.",
    "complete_cycle_count": "Kolik plnych kontrolnich cyklu agent dokoncil od zacatku aktualni evidence.",
    "cross_run_overlap_count": "Prekryv kontrol mezi dvema behy procesu; nenulova hodnota znamena podezreni na soubeh.",
    "degraded_job_count": "Joby, ktere nejsou v chybe, ale vyzaduji pozornost.",
    "delivered_event_count_24h": "Kolik udalosti dostupnosti databazi bylo za poslednich 24 hodin doruceno.",
    "delivery_enabled": "Povoleni automaticke test delivery na agentovi.",
    "endpoint_count": "Kolik endpointu nebo zdroju agent kontroluje v jednom cyklu.",
    "error_job_count": "Pocet scheduler jobu, ktere jsou aktualne v chybovem stavu.",
    "failure_count_24h": "Pocet selhani scheduler jobu za poslednich 24 hodin.",
    "in_progress_cycle_count": "Cykly, ktere byly pri auditu rozpracovane.",
    "incomplete_cycle_count": "Cykly, ktere se nedokoncily korektne.",
    "latest_heartbeat_status": "Souhrnny vysledek posledniho kontrolniho cyklu.",
    "latest_observation_count": "Kolik jednotlivych kontrol obsahoval posledni cyklus.",
    "latest_transport_failure_count": "Kolik HTTP kontrol v poslednim cyklu selhalo na transportu.",
    "managed_from_dashboard": "Zda dashboard umi agenta primo ridit. Pro dohledove agenty zustava false.",
    "outbox_dead_letter_count": "Alerty vyrizene jako historicke nebo operator-skipnute.",
    "outbox_pending_count": "Alerty pripravene k odeslani, ktere jeste nejsou vyrizene.",
    "outbox_sent_count": "Pocet testovacich alertu oznacenych jako odeslane.",
    "overlap_count": "Prekryv kontrolnich cyklu v jednom behu procesu.",
    "pending_event_count": "Udalosti, ktere cekaji na zpracovani nebo doruceni.",
    "poll_interval_seconds": "Zakladni interval mezi kontrolnimi cykly.",
    "poll_jitter_seconds": "Povolene nahodne rozptyleni intervalu mezi cykly.",
    "process_run_reentry_count": "Podezreni, ze se stejny proces vratil do kontrolni smycky soubezne.",
    "scheduler_running": "Zda lokalni heartbeat rika, ze scheduler bezi.",
    "shadow_incidents_mode": "Incidenty jsou zatim vyhodnocovane ve stinovem rezimu.",
    "state_source_connected": "Zda dashboard nasel a precetl zdrojovy stav agenta.",
    "stale_service_count": "Sluzby, ktere nemaji dostatecne cerstvy posledni check.",
    "unavailable_service_count": "Databazove sluzby, ktere agent vidi jako nedostupne.",
}

HIGHLIGHT_SUMMARY_KEYS = {"status_explanation", "recommended_action"}


def _require_access_token() -> str:
    access_token = get_auth_token()
    if not access_token:
        raise DashboardApiError("Chybi bearer token pro dashboard API.")
    return access_token


@st.cache_data(ttl=30)
def load_agent_overview(access_token: str) -> dict[str, object]:
    return api_get_admin_monitoring_agents(access_token)


def _parse_datetime(value: object) -> datetime | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def _format_timestamp(value: object) -> str:
    parsed = _parse_datetime(value)
    if parsed is None:
        return "-"
    try:
        parsed = parsed.astimezone()
    except ValueError:
        pass
    return parsed.strftime("%d.%m.%Y %H:%M:%S")


def _format_seconds(value: object) -> str:
    if value in (None, ""):
        return "-"
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return str(value)
    if seconds < 60:
        return f"{seconds:.0f} s"
    if seconds < 3600:
        return f"{seconds / 60:.1f} min"
    return f"{seconds / 3600:.1f} h"


def _format_summary_value(key: str, value: object) -> str:
    if key.endswith("_seconds") and isinstance(value, (int, float)):
        return _format_seconds(value)
    if isinstance(value, bool):
        return "ano" if value else "ne"
    if value in (None, ""):
        return "-"
    return str(value)


def _status_label(value: object) -> str:
    status = str(value or "unknown").lower()
    return STATUS_LABELS.get(status, status.upper())


def _agent_rows(agents: list[dict[str, object]]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "stav": _status_label(agent.get("status")),
                "agent": str(agent.get("name") or agent.get("agent_key") or "-"),
                "typ": KIND_LABELS.get(
                    str(agent.get("kind") or ""),
                    str(agent.get("kind") or "-"),
                ),
                "umisteni": LOCATION_LABELS.get(
                    str(agent.get("location") or ""),
                    str(agent.get("location") or "-"),
                ),
                "rezim": str(agent.get("mode") or "-"),
                "posledni_data": _format_timestamp(agent.get("state_updated_at")),
                "stari_dat": _format_seconds(agent.get("state_age_seconds")),
                "cinnost": str(agent.get("activity") or "-"),
                "mezery": (
                        ", ".join(str(item) for item in agent.get("evidence_gaps") or ())
                        or "-"
                ),
            }
            for agent in agents
        ]
    )


def _summary_rows(agent: dict[str, object]) -> pd.DataFrame:
    summary = agent.get("summary")
    if not isinstance(summary, dict) or not summary:
        return pd.DataFrame()
    return pd.DataFrame(
        [
            {
                "metrika": SUMMARY_FIELD_LABELS.get(str(key), str(key)),
                "hodnota": _format_summary_value(str(key), value),
                "vyznam": SUMMARY_FIELD_DESCRIPTIONS.get(str(key), ""),
            }
            for key, value in sorted(summary.items())
            if key not in HIGHLIGHT_SUMMARY_KEYS
        ]
    )


def _summary_text(agent: dict[str, object], key: str) -> str | None:
    summary = agent.get("summary")
    if not isinstance(summary, dict):
        return None
    value = summary.get(key)
    if value in (None, ""):
        return None
    return str(value)


def _render_overall_status(status: str) -> None:
    if status == "ok":
        st.success("Vsichni pripojeni agenti jsou v ocekavanem stavu.")
    elif status == "unknown":
        st.warning("U nekterych agentu chybi zivy zdroj stavu.")
    elif status == "degraded":
        st.warning("Nektery agent hlasi varovani nebo starou evidenci.")
    else:
        st.error("Nektery agent je nedostupny nebo v chybovem stavu.")


def _render_agent_detail(agent: dict[str, object]) -> None:
    title = str(agent.get("name") or agent.get("agent_key") or "Agent")
    status = str(agent.get("status") or "unknown").lower()
    with st.container(border=True):
        header_cols = st.columns([2, 1, 1, 1])
        header_cols[0].subheader(title)
        header_cols[1].metric("Stav", _status_label(status))
        header_cols[2].metric(
            "Posledni data",
            _format_timestamp(agent.get("state_updated_at")),
        )
        header_cols[3].metric(
            "Stari dat",
            _format_seconds(agent.get("state_age_seconds")),
        )

        st.caption(
            f"{KIND_LABELS.get(str(agent.get('kind') or ''), str(agent.get('kind') or '-'))} | "
            f"{LOCATION_LABELS.get(str(agent.get('location') or ''), str(agent.get('location') or '-'))} | "
            f"rezim: {str(agent.get('mode') or '-')}"
        )
        st.write(str(agent.get("activity") or "-"))

        explanation = _summary_text(agent, "status_explanation")
        action = _summary_text(agent, "recommended_action")
        if explanation:
            if status == "ok":
                st.success(explanation)
            elif status in {"degraded", "unknown"}:
                st.warning(explanation)
            else:
                st.error(explanation)
        if action:
            st.info(f"Kontext zaznamu: {action}")

        summary_dataframe = _summary_rows(agent)
        if not summary_dataframe.empty:
            st.dataframe(summary_dataframe, width="stretch", hide_index=True)

        gaps = [str(item) for item in agent.get("evidence_gaps") or ()]
        if gaps:
            st.caption("Evidence gaps: " + ", ".join(gaps))

        capabilities = [str(item) for item in agent.get("capabilities") or ()]
        if capabilities:
            st.caption("Schopnosti: " + ", ".join(capabilities))


def render_page() -> None:
    access_token = _require_access_token()

    st.title("Sprava agentu")
    st.caption(
        "Admin prehled cinnosti monitoring agentu. Stranka pouze cte bezpecne "
        "souhrny a neposkytuje start, stop, restart ani zmenu konfigurace. "
        "Audit vzdaleneho agenta se nacita automaticky z importni slozky."
    )

    refresh_col, _spacer = st.columns([1, 4])
    with refresh_col:
        if st.button("Obnovit", width="stretch"):
            load_agent_overview.clear()
            st.rerun()

    try:
        payload = load_agent_overview(access_token)
    except DashboardApiError as exc:
        st.error("Nepodarilo se nacist prehled agentu.")
        st.exception(exc)
        return

    status = str(payload.get("status") or "unknown").lower()
    agents = [
        dict(item)
        for item in payload.get("agents") or ()
        if isinstance(item, dict)
    ]
    local_count = sum(
        1 for agent in agents if agent.get("location") == "main_workstation"
    )
    remote_count = sum(
        1 for agent in agents if agent.get("location") == "supervision_center"
    )
    issue_count = sum(
        1 for agent in agents if str(agent.get("status") or "unknown").lower() != "ok"
    )

    status_col, agent_col, local_col, issue_col = st.columns(4)
    status_col.metric("Celkovy stav", _status_label(status))
    agent_col.metric("Agentu", str(payload.get("total") or len(agents)))
    local_col.metric("Na pracovni stanici", str(local_count))
    issue_col.metric("Mimo OK", str(issue_count))

    st.caption(
        f"Posledni kontrola API: {_format_timestamp(payload.get('checked_at'))} | "
        f"vzdalenych agentu: {remote_count}"
    )
    _render_overall_status(status)

    overview_dataframe = _agent_rows(agents)
    if overview_dataframe.empty:
        st.info("Backend nevratil zadne agenty.")
        return

    st.dataframe(overview_dataframe, width="stretch", hide_index=True)
    st.divider()

    for agent in agents:
        _render_agent_detail(agent)


try:
    render_page()
except DashboardApiError as exc:
    st.error("Nepodarilo se nacist spravu agentu.")
    st.exception(exc)
