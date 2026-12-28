"""Isolated synthetic-only Codex probe; never reads or accepts live evidence."""
import asyncio
import json
import tempfile

from local_monitoring_agents.water_interpretation import build_draft_prompt, validate_draft

SUPPORTED_SDK_VERSION = "0.169.0"

# Deliberately fixed synthetic input: this entry point cannot accept source data.
SYNTHETIC_EVIDENCE = {
    "contract_version": 7, "domain": "water", "observed_at": "2026-01-05T10:00:00+00:00",
    "report_date": "2026-01-04", "active_model_version": 2,
    "events": [{"ref": "event-1", "meter": "meter-1", "type": "ZERO_FLOW", "severity": "HIGH",
                "active": True, "duration_minutes": 60,
                "usual_behavior": {"status": "available", "actual_m3": 0.0,
                                   "expected_p10_m3": 0.1, "expected_p90_m3": 0.3},
                "model_comparison_over_event": {"status": "partial"},
                "historical_baseline": {"status": "unavailable"}}],
    "daily": [{"ref": "daily-1", "status": "unevaluable"}],
    "evidence_gaps": ["event_model_history_incomplete", "historical_baseline_unavailable"],
}

OUTPUT_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["situations"],
    "properties": {"situations": {"type": "array", "maxItems": 20, "items": {
        "type": "object", "additionalProperties": False,
        "required": ["severity", "summary", "evidence_refs", "hypotheses", "checks"],
        "properties": {
            "severity": {"type": "string", "enum": ["high", "medium", "informational", "undetermined"]},
            "summary": {"type": "string", "minLength": 1, "maxLength": 500},
            "evidence_refs": {"type": "array", "minItems": 1, "maxItems": 30, "items": {"type": "string"}},
            "hypotheses": {"type": "array", "maxItems": 5, "items": {"type": "object", "additionalProperties": False,
                "required": ["text", "confidence", "evidence_refs"], "properties": {
                    "text": {"type": "string", "minLength": 1, "maxLength": 500},
                    "confidence": {"type": "string", "enum": ["low", "medium", "high", "undetermined"]},
                    "evidence_refs": {"type": "array", "minItems": 1, "maxItems": 30, "items": {"type": "string"}}}}},
            "checks": {"type": "array", "maxItems": 5, "items": {"type": "string", "minLength": 1, "maxLength": 500}},
        }}}},
}


async def _run(sdk, *, timeout_seconds):
    prompt = build_draft_prompt(SYNTHETIC_EVIDENCE)
    with tempfile.TemporaryDirectory(prefix="water-codex-synthetic-") as workdir:
        async with sdk.AsyncCodex() as codex:
            thread = await codex.thread_start(
                cwd=workdir, sandbox=sdk.Sandbox.read_only, approval_mode=sdk.ApprovalMode.deny_all,
                ephemeral=True, config={"features": {"shell_tool": False, "view_image": False, "apps": False,
                    "plugins": False, "hooks": False, "memories": False, "multi_agent": False,
                    "code_mode": {"enabled": False}}, "web_search": "disabled"},
                developer_instructions="Interpret only supplied synthetic data. Do not use tools or read files.",
            )
            # The resource-list tools are built into Codex even when shell and
            # image viewing are disabled. Inspect this exact thread's MCP
            # inventory before submitting any prompt. Private SDK interface:
            # fail closed if unavailable or if pagination prevents a full check.
            try:
                response_model = sdk.generated.v2_all.ListMcpServerStatusResponse
                inventory = await codex._client.request(
                    "mcpServerStatus/list", {"threadId": thread.id, "limit": 100},
                    response_model=response_model,
                )
            except Exception:
                return {"status": "unavailable", "reason": "mcp_preflight_failed"}
            if inventory.data or inventory.next_cursor is not None:
                return {"status": "unavailable", "reason": "mcp_servers_present"}
            result = await asyncio.wait_for(thread.run(prompt, output_schema=OUTPUT_SCHEMA), timeout_seconds)
            if getattr(result.status, "value", result.status) != "completed":
                return {"status": "rejected", "reason": "turn_not_completed"}
            items = [getattr(item, "root", item) for item in result.items]
            if any(getattr(item, "type", None) not in {"userMessage", "agentMessage", "reasoning"} for item in items):
                return {"status": "rejected", "reason": "unexpected_turn_item"}
            if not isinstance(result.final_response, str) or len(result.final_response) > 16000:
                return {"status": "rejected", "reason": "invalid_response"}
            try:
                draft = validate_draft(SYNTHETIC_EVIDENCE, json.loads(result.final_response))
            except (ValueError, TypeError) as error:
                allowed = {"invalid draft", "draft too large", "invalid situations", "invalid situation",
                           "invalid severity", "draft items exceed limit", "invalid hypothesis", "invalid confidence",
                           "invalid draft references", "unknown evidence reference", "invalid draft text",
                           "important evidence omitted"}
                detail = str(error) if str(error) in allowed else "invalid_json_or_type"
                return {"status": "rejected", "reason": "invalid_draft", "validation": detail}
            return {"status": "draft_requires_review", "draft": draft}


async def run_synthetic_probe(*, timeout_seconds=120, sdk=None):
    """Run only the fixed synthetic example; no implicit live-mode switch exists."""
    if not isinstance(timeout_seconds, (int, float)) or not 0 < timeout_seconds <= 300:
        raise ValueError("invalid timeout")
    if sdk is None:
        try:
            import openai_codex as sdk
        except ImportError:
            return {"status": "unavailable", "reason": "sdk_missing"}
    if getattr(sdk, "__version__", None) != SUPPORTED_SDK_VERSION:
        return {"status": "unavailable", "reason": "sdk_version_unverified"}
    try:
        return await asyncio.wait_for(_run(sdk, timeout_seconds=timeout_seconds), timeout_seconds)
    except TimeoutError:
        return {"status": "unavailable", "reason": "timeout"}
    except Exception:
        return {"status": "unavailable", "reason": "provider_failed"}
