"""Offline draft prompt and output contract for water-alert interpretation.

This module does not call a provider, persist data, or send messages. A valid
draft still requires human review; schema validation cannot prove its claims.
"""
import json


MAX_EVIDENCE_CHARS = 200_000
MAX_OUTPUT_CHARS = 16_000
MAX_SITUATIONS = 20
SEVERITIES = {"high", "medium", "informational", "undetermined"}
CONFIDENCE = {"low", "medium", "high", "undetermined"}


def _references(evidence):
    if not isinstance(evidence, dict) or evidence.get("contract_version") != 7 or evidence.get("domain") != "water":
        raise ValueError("unsupported evidence")
    refs = []
    for key, prefix, limit in (("events", "event-", 500), ("daily", "daily-", 200)):
        items = evidence.get(key)
        if not isinstance(items, list) or len(items) > limit:
            raise ValueError("invalid evidence list")
        for item in items:
            ref = item.get("ref") if isinstance(item, dict) else None
            if not isinstance(ref, str) or not ref.startswith(prefix) or not ref[len(prefix):].isdigit():
                raise ValueError("invalid evidence reference")
            refs.append(ref)
    if len(set(refs)) != len(refs):
        raise ValueError("duplicate evidence reference")
    if not isinstance(evidence.get("evidence_gaps"), list):
        raise ValueError("missing evidence gaps")
    return set(refs)


def build_draft_prompt(evidence):
    """Create a bounded Czech draft request from an already sanitized snapshot."""
    _references(evidence)
    payload = json.dumps(evidence, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))
    if len(payload) > MAX_EVIDENCE_CHARS:
        raise ValueError("evidence too large")
    return (
        "Navrhni český výklad vodních alertů pro ruční kontrolu. Hodnoť závažnost, "
        "souvislosti a možné příčiny. U každého závěru a hypotézy uveď odkazy na "
        "podklady. Hypotézu neuváděj jako skutečnost, nedostatek údajů přiznej; "
        "současná pravidla nejsou důkazem historických pravidel, SENT nedokládá "
        "přijetí a shodná větev ani čas neprokazují příčinu. Zastaralé nebo "
        "neúplné trendy nepovažuj za aktuální úplné údaje. Každý aktivní alert "
        "posuď v kontextu očekávaného chování daného měřidla z uloženého skóre "
        "aktivního modelu pro poslední vyhodnocený interval a porovnání průběhu "
        "události, pokud je úplné; u částečného či zkráceného průběhu přiznej "
        "mezeru. Poslední interval nereprezentuje automaticky celou událost. Pokud skóre není "
        "jednoznačné či aktuální, jeho omezení uveď. Dlouhodobý souhrn před "
        "událostí je založen na skórech tehdy platných profilů, pokrytí historie "
        "není ověřeno; při malém vzorku z něj nevyvozuj jisté závěry. "
        "Do evidence_refs alespoň jedné situace vždy zahrň každou aktivní "
        "událost HIGH nebo CRITICAL a každý denní výsledek missing, unevaluable "
        "nebo exceeded. Nedávej příkazy ani neprováděj žádné akce. "
        "Vrať pouze JSON: {situations:[{severity: high|medium|informational|undetermined, "
        "summary: text, evidence_refs: [event-N nebo daily-N], hypotheses: "
        "[{text: text, confidence: low|medium|high|undetermined, evidence_refs: [...]}], "
        "checks: [text]}]}. Pokud nejsou podklady, vrať prázdný seznam.\n"
        "PODKLADY:\n" + payload
    )


def _text(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 500:
        raise ValueError("invalid draft text")
    return value.strip()


def _checked_refs(value, refs):
    if not isinstance(value, list) or not value or len(value) > 30:
        raise ValueError("invalid draft references")
    if any(not isinstance(ref, str) or ref not in refs for ref in value):
        raise ValueError("unknown evidence reference")
    return list(dict.fromkeys(value))


def validate_draft(evidence, output):
    """Validate supplied draft and retain source gaps outside model control."""
    refs = _references(evidence)
    if not isinstance(output, dict) or set(output) != {"situations"}:
        raise ValueError("invalid draft")
    if len(json.dumps(output, ensure_ascii=False, allow_nan=False)) > MAX_OUTPUT_CHARS:
        raise ValueError("draft too large")
    situations = output["situations"]
    if not isinstance(situations, list) or len(situations) > MAX_SITUATIONS:
        raise ValueError("invalid situations")
    clean = []
    for item in situations:
        if not isinstance(item, dict) or set(item) != {"severity", "summary", "evidence_refs", "hypotheses", "checks"}:
            raise ValueError("invalid situation")
        if not isinstance(item["severity"], str) or item["severity"] not in SEVERITIES:
            raise ValueError("invalid severity")
        hypotheses, checks = item["hypotheses"], item["checks"]
        if not isinstance(hypotheses, list) or len(hypotheses) > 5 or not isinstance(checks, list) or len(checks) > 5:
            raise ValueError("draft items exceed limit")
        clean_hypotheses = []
        for hypothesis in hypotheses:
            if not isinstance(hypothesis, dict) or set(hypothesis) != {"text", "confidence", "evidence_refs"}:
                raise ValueError("invalid hypothesis")
            if not isinstance(hypothesis["confidence"], str) or hypothesis["confidence"] not in CONFIDENCE:
                raise ValueError("invalid confidence")
            clean_hypotheses.append({"text": _text(hypothesis["text"]), "confidence": hypothesis["confidence"],
                                     "evidence_refs": _checked_refs(hypothesis["evidence_refs"], refs)})
        clean.append({"severity": item["severity"], "summary": _text(item["summary"]),
                      "evidence_refs": _checked_refs(item["evidence_refs"], refs),
                      "hypotheses": clean_hypotheses, "checks": [_text(check) for check in checks]})
    mandatory = {item["ref"] for item in evidence["events"]
                 if item.get("active") is True and item.get("severity") in {"HIGH", "CRITICAL"}}
    mandatory.update(item["ref"] for item in evidence["daily"] if item.get("status") in {"missing", "unevaluable", "exceeded"})
    covered = {ref for item in clean for ref in item["evidence_refs"]}
    if not mandatory.issubset(covered):
        raise ValueError("important evidence omitted")
    return {"status": "draft_requires_review", "situations": clean,
            "important_source_refs": sorted(mandatory),
            "evidence_gaps": list(evidence["evidence_gaps"])}
