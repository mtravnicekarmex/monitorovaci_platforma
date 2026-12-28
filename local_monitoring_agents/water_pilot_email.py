"""Send the approved water pilot sample or daily digest to the Outlook sender."""
import argparse
from contextlib import closing
from datetime import datetime, time, timedelta, timezone
from email.headerregistry import Address
import hashlib
import json
from pathlib import Path
import smtplib
import socket
import sqlite3
from zoneinfo import ZoneInfo

from decouple import config

from app.channels.email import send_email_outlook


PRAGUE = ZoneInfo("Europe/Prague")
RECEIPTS = Path(__file__).resolve().parents[1] / ".local-monitoring-agent-state/water_pilot/receipts.sqlite3"
# Only this operator-selected, previously generated synthetic draft is approved for the sample.
SAMPLE_SHA256 = "72912648715df97fecc8f860ac34cfe297b3cc783508b3b5efa9cdbfd4e0c529"


def due_report_day(now):
    local = now.astimezone(PRAGUE)
    # A missed trigger can run before today's 07:30 daily limit evaluation.
    days_back = 2 if local.time() < time(8) else 1
    return local.date() - timedelta(days=days_back)


def synthetic_message(path):
    with path.open("rb") as source:
        raw = source.read(32769)
    if hashlib.sha256(raw).hexdigest() != SAMPLE_SHA256:
        raise ValueError("unexpected_sample")
    draft = json.loads(raw)["draft"]
    headings = {"high": "Vysoká závažnost", "undetermined": "Neurčená závažnost"}
    lines = ["Syntetický příklad vodních alertů pro ruční revizi, vytvořený 18. 11. 2026.",
             "Úplný původní návrh je v přiloženém JSONu."]
    for item in draft["situations"]:
        lines.extend(["", headings[item["severity"]] + " (" + ", ".join(item["evidence_refs"]) + ")",
                      item["summary"]])
        if len(item["summary"]) == 500:
            lines.append("[Text končí uprostřed věty na limitu návrhu.]")
        for hypothesis in item["hypotheses"]:
            lines.append("Hypotéza (nízká jistota): " + hypothesis["text"])
        lines.extend("K ověření: " + check for check in item["checks"])
    return ("[TEST] Vodní alerty – syntetický návrh k revizi", "\n".join(lines),
            [("synthetic-draft-20261118T073136Z.json", raw, "application", "json")])


def deliver_once(key, build_message, *, database=RECEIPTS, send=send_email_outlook):
    database.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database, timeout=15)) as db:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS receipts "
                       "(report TEXT PRIMARY KEY, status TEXT NOT NULL, updated_at TEXT NOT NULL)")
        existing = db.execute("SELECT status FROM receipts WHERE report=?", (key,)).fetchone()
        if existing:
            return "already_accepted" if existing[0] == "accepted" else "unconfirmed"
        mailbox = config("O_EMAIL")
        address = Address(addr_spec=mailbox)
        if not address.domain or not address.username or address.addr_spec != mailbox or not config("O_APP"):
            raise ValueError("invalid_pilot_mailbox")
        subject, body, attachments = build_message()
        with db:
            claim = db.execute("INSERT OR IGNORE INTO receipts VALUES (?, 'sending', ?)",
                               (key, datetime.now(timezone.utc).isoformat()))
        if not claim.rowcount:
            return "concurrent_claim"
        try:
            send(email_receiver=mailbox, subject=subject, body=body, attachments=attachments)
        except (smtplib.SMTPAuthenticationError, smtplib.SMTPRecipientsRefused, smtplib.SMTPSenderRefused,
                smtplib.SMTPDataError, smtplib.SMTPConnectError, socket.gaierror, ConnectionRefusedError):
            # Explicit rejection, or the connection was never established.
            with db:
                db.execute("DELETE FROM receipts WHERE report=?", (key,))
            return "rejected"
        except Exception:
            # A disconnect after DATA may already have delivered the message.
            status = "unconfirmed"
        else:
            status = "accepted"
        with db:
            db.execute("UPDATE receipts SET status=?, updated_at=? WHERE report=?",
                       (status, datetime.now(timezone.utc).isoformat(), key))
        return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("sample").add_argument("path", type=Path)
    commands.add_parser("daily")
    args = parser.parse_args()
    try:
        if args.command == "sample":
            result = deliver_once("sample:" + SAMPLE_SHA256, lambda: synthetic_message(args.path))
        else:
            now = datetime.now(PRAGUE)
            day = due_report_day(now)

            def daily_message():
                from local_monitoring_agents.water_pilot_report import read_daily_report
                return f"[TEST] Vodní alerty – denní souhrn za {day:%d.%m.%Y}", read_daily_report(day, now), []

            result = deliver_once("daily:" + day.isoformat(), daily_message)
    except Exception as exc:
        # Exceptions from SMTP, database drivers and address parsing can contain private data.
        print(f"pilot_error={type(exc).__name__}")
        return 1
    print(f"pilot_delivery={result}")
    return 0 if result in {"accepted", "already_accepted"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
