"""Shared, pure lifecycle for local consumption-supervision adapters."""

from __future__ import annotations

from datetime import datetime, timezone


def merge_check_state(
    state: dict[str, object], *, kind: str, run_id: str,
    checked_at: datetime, successful: bool, counts: dict[str, object],
    findings: list[dict[str, str]], max_findings: int, max_transitions: int,
) -> dict[str, object]:
    """Apply one completed source run without duplicate transitions."""
    if checked_at.tzinfo is None or checked_at.utcoffset() is None:
        raise ValueError("aware checked_at required")
    timestamp = checked_at.astimezone(timezone.utc).isoformat()
    checks = dict(state["checks"])
    if checks.get(kind, {}).get("run_id") == run_id:
        return state
    previous = {item["key"]: item for item in state["findings"] if item["kind"] == kind}
    if not successful:
        findings = list(previous.values()) + findings
    current = {item["key"]: item for item in findings}
    retained = [item for item in state["findings"] if item["kind"] != kind]
    transitions = list(state.get("transitions", []))
    for key, item in current.items():
        old = previous.get(key)
        merged = dict(item)
        merged["first_seen_at"] = old.get("first_seen_at", timestamp) if old else timestamp
        merged["last_seen_at"] = timestamp
        retained.append(merged)
        if old is None:
            transitions.append({"key": key, "action": "opened", "at": timestamp})
    for key in previous.keys() - current.keys():
        transitions.append({"key": key, "action": "resolved", "at": timestamp})
    checks[kind] = {"run_id": run_id, "checked_at": timestamp,
                    "successful": successful, "counts": counts}
    return {"contract_version": state["contract_version"], "checks": checks,
            "findings": retained[-max_findings:], "transitions": transitions[-max_transitions:]}
