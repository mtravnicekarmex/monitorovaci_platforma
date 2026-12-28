"""Bounded, read-only consumption summaries for water alert evidence."""
from datetime import timedelta, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import bindparam, text


MAX_ROWS = 100000
MEASUREMENTS = text('''
    SELECT identifikace, time_utc, interval_minutes, delta, platne, reset_detected
    FROM monitoring."Mereni_vodomery_vse"
    WHERE identifikace IN :identifiers AND time_utc > :start_at AND time_utc <= :end_at
    ORDER BY identifikace, time_utc
    LIMIT :row_limit
''').bindparams(bindparam("identifiers", expanding=True))


def _window(rows, start, end):
    """Sum only valid, non-overlapping intervals that exactly cover the window."""
    pieces = []
    for row in rows:
        stamp, minutes = row.time_utc, row.interval_minutes
        if stamp is None or stamp.tzinfo is None:
            return {"status": "incomplete", "consumption_m3": None}
        stamp = stamp.astimezone(timezone.utc)
        if stamp <= start:
            continue
        if not isinstance(minutes, int) or minutes <= 0:
            return {"status": "incomplete", "consumption_m3": None}
        interval_start = stamp - timedelta(minutes=minutes)
        left, right = max(start, interval_start), min(end, stamp)
        if left >= right:
            continue
        try:
            value = Decimal(str(row.delta))
        except (InvalidOperation, ValueError, TypeError):
            return {"status": "incomplete", "consumption_m3": None}
        if row.platne is not True or row.reset_detected is not False or not value.is_finite() or value < 0:
            return {"status": "incomplete", "consumption_m3": None}
        fraction = Decimal(str((right - left).total_seconds())) / Decimal(str((stamp - interval_start).total_seconds()))
        pieces.append((left, right, value * fraction))
    cursor, total = start, Decimal(0)
    for left, right, amount in sorted(pieces):
        if left != cursor:
            return {"status": "incomplete", "consumption_m3": None}
        cursor, total = right, total + amount
    if cursor != end:
        return {"status": "incomplete", "consumption_m3": None}
    return {"status": "complete", "consumption_m3": float(round(total, 3))}


def summarize_meter(rows, *, observed_at):
    """Return one 24-hour window and seven prior windows, anchored at last reading."""
    usable_times = [r.time_utc.astimezone(timezone.utc) for r in rows
                    if r.time_utc is not None and r.time_utc.tzinfo is not None
                    and r.time_utc <= observed_at]
    if not usable_times:
        return {"status": "unavailable", "anchor_at": None, "age_seconds": None, "windows": []}
    anchor = max(usable_times)
    windows = []
    for offset in range(8):
        end = anchor - timedelta(hours=24 * offset)
        start = end - timedelta(hours=24)
        windows.append({"start_at": start.isoformat(), "end_at": end.isoformat(),
                        **_window(rows, start, end)})
    return {"status": "complete" if all(w["status"] == "complete" for w in windows) else "partial",
            "anchor_at": anchor.isoformat(), "age_seconds": (observed_at - anchor).total_seconds(),
            "windows": windows}


def read_trends(conn, identifiers, *, observed_at):
    identifiers = sorted(set(identifiers))
    if not identifiers:
        return {}
    rows = conn.execute(MEASUREMENTS, {"identifiers": identifiers,
        "start_at": observed_at - timedelta(days=9), "end_at": observed_at,
        "row_limit": MAX_ROWS + 1}).all()
    if len(rows) > MAX_ROWS:
        return None
    grouped = {ident: [] for ident in identifiers}
    for row in rows:
        grouped[row.identifikace].append(row)
    return {ident: summarize_meter(items, observed_at=observed_at) for ident, items in grouped.items()}
