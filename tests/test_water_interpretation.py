import pytest

from local_monitoring_agents.water_interpretation import build_draft_prompt, validate_draft


def evidence():
    return {"contract_version": 7, "domain": "water", "events": [
        {"ref": "event-1", "active": True, "severity": "HIGH", "type": "LONG_LEAK"}],
        "daily": [{"ref": "daily-1", "status": "unevaluable"}],
        "evidence_gaps": ["historical_rule_state_unavailable"]}


def draft():
    return {"situations": [{"severity": "high", "summary": "Trvající odchylka vyžaduje kontrolu.",
        "evidence_refs": ["event-1", "daily-1"],
        "hypotheses": [{"text": "Možný únik, potřebuje ověření.", "confidence": "low",
                        "evidence_refs": ["event-1"]}], "checks": ["Ověřit měření."]}]}


def test_prompt_and_draft_preserve_facts_and_uncertainty():
    prompt = build_draft_prompt(evidence())
    assert 'event-1' in prompt and "historických pravidel" in prompt.lower()
    result = validate_draft(evidence(), draft())
    assert result["status"] == "draft_requires_review"
    assert result["situations"][0]["hypotheses"][0]["confidence"] == "low"
    assert result["important_source_refs"] == ["daily-1", "event-1"]
    assert result["evidence_gaps"] == ["historical_rule_state_unavailable"]


def test_unknown_reference_and_omitted_important_facts_are_rejected():
    output = draft()
    output["situations"][0]["hypotheses"][0]["evidence_refs"] = ["event-999"]
    with pytest.raises(ValueError, match="unknown evidence"):
        validate_draft(evidence(), output)
    with pytest.raises(ValueError, match="important evidence omitted"):
        validate_draft(evidence(), {"situations": []})


def test_invalid_schema_and_oversized_payload_are_rejected():
    bad = evidence()
    bad["contract_version"] = 99
    with pytest.raises(ValueError, match="unsupported"):
        build_draft_prompt(bad)
    huge = evidence()
    huge["extra"] = "x" * 200_001
    with pytest.raises(ValueError, match="too large"):
        build_draft_prompt(huge)


def test_no_alerts_can_have_empty_draft_with_evidence_gaps():
    data = {"contract_version": 7, "domain": "water", "events": [], "daily": [],
            "evidence_gaps": ["measurement_trend_unavailable"]}
    assert validate_draft(data, {"situations": []})["evidence_gaps"] == ["measurement_trend_unavailable"]
