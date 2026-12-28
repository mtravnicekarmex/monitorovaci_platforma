# Agent workspace

This directory is the project control center for agent-assisted work and
future monitoring agents.

## Layout

- [Platform architecture](architecture/PLATFORM.md) covers database and API
  boundaries, dashboard access, scheduler behavior, deployment, and restarts.
- [Measurement architecture](architecture/MEASUREMENTS.md) covers prediction,
  scoring, reporting, and water-meter identity by domain.
- [Project component inventory](inventories/PROJECT_MAP.md) maps these areas
  to source files, tools, plans, and operational records.
- `registry/`: definitions and ownership of future monitoring agents.
- `work/`: small status indexes for active, blocked, queued, and completed work.
- `plans/`: stable implementation plans grouped by application domain.
- `runbooks/`: operational procedures and restart/deployment checklists.
- `inventories/`: reviewed consumer, security, and system inventories.
  The current PostgreSQL and MSSQL object maps are `inventories/database.md`.
- `security/`: active security remediation and verification documents.
- `decisions/`: durable architectural, product, and workflow decisions.
- `history/`: short current handoff, templates, and immutable monthly session
  archives.
- `API.MD`: maintained inventory of live FastAPI endpoints for dashboard and
  future frontend integrations.

Plans keep stable paths throughout their lifecycle. Their current state belongs
in the files under `work/`; completed plans are not moved merely to express a
status change.

## Ohřev vzduchotechnických jednotek

[Způsob ohřevu VZT](decisions/DECISIONS.md#dec-252--způsob-ohřevu-vzt)
určuje zadání topných přípojek a význam sloupce `bez_tepla`.

## Označení místností

[Plán přeznačení místností](plans/database/MISTNOST_ID_PREZNACENI_2026-11-27.md)
popisuje formát `budova_místnost`, přenos změny do zařízení a výměnu čísel při novém pasportu.

## Adding instructions

The root [AGENTS.md](../AGENTS.md) points here. For an existing topic, update
the linked document. For a new topic, write the instructions in the appropriate
document under `agents/` and add a short section here with the topic name and
a link to that document. This keeps the root file stable as topics are added.
Record dated results in the [session history](history/SESSION_NOTES.md).
