import asyncio
import json
from types import SimpleNamespace as Row

from local_monitoring_agents.water_codex_synthetic import run_synthetic_probe


OUTPUT = {"situations": [{"severity": "high", "summary": "Nulový průtok je pod očekáváním.",
    "evidence_refs": ["event-1", "daily-1"], "hypotheses": [], "checks": ["Ověřit měření."]}]}


def fake_sdk(*, items=None, response=None, fail=False, delay=0, servers=(), cursor=None, preflight_fail=False):
    class Client:
        id = "synthetic-thread"
        @property
        def _client(self): return self
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def request(self, method, params, *, response_model):
            assert method == "mcpServerStatus/list" and params["threadId"] == self.id
            if preflight_fail: raise RuntimeError("private")
            return Row(data=list(servers), next_cursor=cursor)
        async def thread_start(self, **kwargs):
            assert kwargs["sandbox"] == "read_only"
            assert kwargs["approval_mode"] == "deny_all"
            assert kwargs["ephemeral"] is True
            assert kwargs["config"]["features"]["shell_tool"] is False
            assert kwargs["config"]["features"]["view_image"] is False
            assert kwargs["config"]["features"]["apps"] is False
            assert kwargs["config"]["features"]["multi_agent"] is False
            return self
        async def run(self, prompt, **kwargs):
            assert "event-1" in prompt and kwargs["output_schema"]["type"] == "object"
            if fail: raise RuntimeError("private internal details")
            if delay: await asyncio.sleep(delay)
            return Row(status="completed", items=items or [Row(type="userMessage"), Row(type="agentMessage")],
                       final_response=json.dumps(OUTPUT) if response is None else response)
    return Row(AsyncCodex=Client, Sandbox=Row(read_only="read_only"), ApprovalMode=Row(deny_all="deny_all"),
               generated=Row(v2_all=Row(ListMcpServerStatusResponse=object)), __version__="0.169.0")


def test_synthetic_probe_validates_output():
    result = asyncio.run(run_synthetic_probe(sdk=fake_sdk()))
    assert result["status"] == "draft_requires_review"
    assert result["draft"]["important_source_refs"] == ["daily-1", "event-1"]


def test_synthetic_probe_rejects_tool_item_and_invalid_response():
    tool = fake_sdk(items=[Row(type="commandExecution")])
    assert asyncio.run(run_synthetic_probe(sdk=tool))["reason"] == "unexpected_turn_item"
    assert asyncio.run(run_synthetic_probe(sdk=fake_sdk(response="{}")))["reason"] == "invalid_draft"


def test_provider_error_and_timeout_are_sanitized():
    failed = asyncio.run(run_synthetic_probe(sdk=fake_sdk(fail=True)))
    assert failed == {"status": "unavailable", "reason": "provider_failed"}
    timed = asyncio.run(run_synthetic_probe(sdk=fake_sdk(delay=0.1), timeout_seconds=0.01))
    assert timed == {"status": "unavailable", "reason": "timeout"}


def test_mcp_preflight_blocks_prompt_before_provider_call():
    assert asyncio.run(run_synthetic_probe(sdk=fake_sdk(servers=["server"], fail=True)))["reason"] == "mcp_servers_present"
    assert asyncio.run(run_synthetic_probe(sdk=fake_sdk(cursor="more", fail=True)))["reason"] == "mcp_servers_present"
    assert asyncio.run(run_synthetic_probe(sdk=fake_sdk(preflight_fail=True, fail=True)))["reason"] == "mcp_preflight_failed"


def test_unverified_sdk_version_fails_closed():
    sdk = fake_sdk()
    sdk.__version__ = "future"
    assert asyncio.run(run_synthetic_probe(sdk=sdk))["reason"] == "sdk_version_unverified"
