"""Daily pilot email from the water alert and daily evaluation stores."""
from collections import Counter
from datetime import date, datetime, time, timedelta

from sqlalchemy import and_, case, func, or_, select, text
from sqlalchemy.orm import Session

from core.db.connect import ENGINE_PG
from local_monitoring_agents.consumption import PRAGUE
from local_monitoring_agents.water_model_context import read_model_context
from moduly.mereni.vodomery.database.model_validation import read_active_vodomery_model_version
from moduly.mereni.vodomery.database.models import VodomeryAnomalyEvent, VodomeryDailyLimitEvaluation
from moduly.mereni.vodomery.vodomery_prediction import DEFAULT_MODEL_VERSION
from services.api.services.vodomery import BRANCH_DASHBOARD_CONFIGS


MAX_DETAILS = 20
LEVELS = {"CRITICAL": "kritická", "HIGH": "vysoká", "MEDIUM": "střední", "LOW": "nízká"}
TYPES = {
    "NIGHT_USAGE": "noční odběr", "SPIKE": "výkyv odběru", "LONG_LEAK": "podezření na únik",
    "SUSTAINED_HIGH_USAGE": "setrvale vysoký odběr", "ZERO_FLOW": "nulový průtok",
    "EXPECTED_ZERO_USAGE": "odběr při očekávané nule",
}


def _overlap(model_version, start, end):
    event = VodomeryAnomalyEvent
    return and_(event.model_version == model_version, event.start_time < end,
                or_(event.resolved_at > start,
                    and_(event.is_active.is_(True), event.resolved_at.is_(None))))


def read_daily_report(day: date, observed_at: datetime) -> str:
    start = datetime.combine(day, time.min)
    end = start + timedelta(days=1)
    event = VodomeryAnomalyEvent
    daily = VodomeryDailyLimitEvaluation
    with Session(ENGINE_PG) as session:
        session.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        session.execute(text("SET LOCAL statement_timeout = '30s'"))
        version = read_active_vodomery_model_version(session, default=DEFAULT_MODEL_VERSION)
        overlap = _overlap(version, start, end)
        totals = dict(session.execute(select(event.severity, func.count()).where(overlap)
                                      .group_by(event.severity)).all())
        priority = case({level: rank for rank, level in enumerate(LEVELS)}, value=event.severity, else_=9)
        details = list(session.scalars(select(event).where(overlap)
                           .order_by(priority, event.start_time.desc(), event.id).limit(MAX_DETAILS)))
        scores = read_model_context(session, details, model_version=version, observed_at=observed_at)
        results = dict(session.execute(select(daily.branch_key, daily.status)
                            .where(daily.report_date == day)).all())
        return format_daily_report(day, observed_at, version, totals, details, scores, results,
                                   {branch.key for branch in BRANCH_DASHBOARD_CONFIGS})


def format_daily_report(day, observed_at, version, totals, details, scores, results, expected):
    count = sum(totals.values())
    stamp = observed_at.astimezone(PRAGUE).strftime("%d.%m.%Y %H:%M")
    lines = [
        f"Vodní alerty za {day:%d.%m.%Y} (Europe/Prague)",
        f"Zkušební denní report sestavený {stamp} ze záznamů modelu v{version}, aktivního při sestavení.",
        "", f"Počet událostí zasahujících do sledovaného dne: {count}.",
    ]
    if count:
        lines.append("Závažnost při sestavení: " + ", ".join(
            f"{LEVELS.get(level, 'neurčená')} {totals[level]}" for level in [*LEVELS, *sorted(totals.keys() - LEVELS.keys())]
            if totals.get(level)))
        lines.append(f"Podrobnosti podle závažnosti ({len(details)} z {count}):")
    for event in details:
        state = (f"uzavřeno {event.resolved_at:%d.%m. %H:%M}" if event.resolved_at
                 else "stále aktivní při sestavení")
        lines.extend(["", f"#{event.id} · {TYPES.get(event.event_type, 'neurčený typ')} · "
                      f"{LEVELS.get(event.severity, 'neurčená')} závažnost",
                      f"Začátek {event.start_time:%d.%m. %H:%M}, {state}."])
        fact = scores.get((event.identifikace, event.last_score_time), {})
        if fact.get("status") == "available" and not fact["gap_detected"]:
            lines.append(f"Poslední vyhodnocený interval ({event.last_score_time:%d.%m. %H:%M}, "
                         f"{fact['interval_minutes']} min): {fact['actual_m3']:.3f} m³, "
                         f"očekávané pásmo P10–P90 {fact['expected_p10_m3']:.3f}–{fact['expected_p90_m3']:.3f} m³.")
        else:
            lines.append("Pro poslední interval chybí ověřené srovnání s modelem.")
    statuses = Counter(results.values())
    lines.extend(["", "Denní limity větví", f"V limitu: {statuses['within_limit']}. "
                  f"Překročeno: {statuses['exceeded']}. Nevyhodnotitelné: {statuses['unevaluable']}. "
                  f"Chybí výsledek u {len(expected - results.keys())} očekávaných větví."])
    for code, label in (("exceeded", "Překročeno"), ("unevaluable", "Nevyhodnotitelné")):
        branches = sorted(key for key, status in results.items() if status == code)
        if branches:
            lines.append(f"{label}: {', '.join(branches)}.")
    lines.extend(["", "Podrobnosti lze dohledat podle čísla události ve vodních alertech. "
                  "Srovnání s modelem se vztahuje k uvedenému intervalu. Příčina vyžaduje provozní ověření."])
    return "\n".join(lines)
