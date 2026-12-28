# AGENTS.md

Project: `monitorovaci_platforma`

Purpose: persistent operating context for future agent-assisted sessions. Read this file before making changes.

## Start of Every Session

1. Read `AGENTS.md`, `agents/decisions/DECISIONS.md`, and
   `agents/history/SESSION_NOTES.md`.
2. Run `git status --short` and treat the result as part of the session context.
3. Do not assume a clean working tree. This project can contain user changes and runtime artifacts.
4. Never revert, overwrite, or delete changes you did not make unless the user explicitly approves it.
5. If unexpected changes appear while working, stop and ask the user how to proceed.
6. Keep secrets and runtime data private. Do not print cookie values, tokens, credentials, or raw operational data unless the user explicitly asks and the security impact is clear.
7. Prefer read-only inspection until the user asks for implementation or explicitly approves file writes.

## Repository Root Hygiene

- Keep the repository root clean. Put every new source, document, generated
  artifact, shortcut, backup, and runtime file in the narrowest appropriate
  subdirectory whenever the required tool or runtime permits it.
- The approved root-file allowlist is enforced by
  `tests/test_repository_hygiene.py`. It is limited to conventional repository
  metadata and configuration, dependency manifests, the local `.env` contract,
  and the established root runtime entry points `main.py`, `Caddyfile`, and
  `start_api_dashboard.bat`.
- A new root file is allowed only when an external tool or an existing runtime
  contract requires that exact location. Document the reason and update the
  allowlist in the same reviewed change; convenience alone is not sufficient.
- Store generated output under `artifacts/`, operational data under `data/`,
  operator documentation under `agents/`, reusable commands under `scripts/`,
  and component-owned files inside the component directory. Do not use the
  repository root as temporary storage.
- Keep live secrets out of tracked subdirectories. The currently established
  ignored root `.env` remains an explicit compatibility exception; additional
  secret backups belong in a protected external configuration directory.

## Documentation Contract

These files are part of the daily workflow:

- `AGENTS.md`: operating rules, project map, and practices for future agents.
- `agents/decisions/DECISIONS.md`: durable architectural, product, and workflow decisions.
- `agents/history/SESSION_NOTES.md`: short current baseline, handoff, and
  archive index. Detailed immutable session history lives under
  `agents/history/archive/`.
- `agents/work/`: concise active, backlog, blocked, and completed work indexes.
- `agents/API.MD`: maintained inventory of live FastAPI endpoints for dashboard
  and future frontend integrations. Every new, removed, or behavior-changing
  API endpoint must update this file and
  `tests/test_api_authorization_regression.py` in the same reviewed change.

At the end of every substantive session:

- Propose updates to these files when architecture, workflow, decisions, or project state changed.
- Record concrete dates instead of relative dates.
- Keep notes factual and short enough to be useful.
- Do not silently rewrite historical decisions. Add a new decision or mark the previous one as superseded.
- If the user asks to approve final text before saving, show the exact final version before writing.

## Project Map

Before changing a component, read its reference below. Inventory paths are
relative to the repository root.

| Task | Read first |
| --- | --- |
| Locate an entry point, module, operational script, or plan | [Component inventory](agents/inventories/PROJECT_MAP.md) |
| Database schemas, API access, dashboard, maps, scheduler, Caddy, or workstation restart | [Platform architecture and operating rules](agents/architecture/PLATFORM.md) |
| Metering, predictions, reports, water-meter identity, or SmartFuelPass | [Measurement rules by domain](agents/architecture/MEASUREMENTS.md) |
| Remote observer or local monitoring agents | [Monitoring components](agents/inventories/PROJECT_MAP.md#monitoring-agents) and [implementation roadmap](agents/plans/monitoring/MONITORING_AGENT_IMPLEMENTATION_ROADMAP.md) |

Keep this file within 24 KiB (loader budget 32 KiB). Put new instructions in
the relevant document. For each new topic, add a section with a link in the
[documentation index](agents/README.md). Record dated results in session history.

## Runtime Surfaces

Current active surfaces:

- Scheduler process started from `main.py`.
- FastAPI service from `services/api/main.py`.
- Streamlit dashboard from `moduly/apps/dashboard/login.py`.
- Local monitoring Scheduled Task `MonitoringLocalAgents`, registered from
  `scripts/register_local_monitoring_agents_task.ps1`, running approved local
  monitoring agents through `scripts/run_local_monitoring_agents.py`.

Experimental or future-facing surface:

- `frontend_next/` is a partial Next.js migration experiment. Do not assume feature parity with Streamlit. Do not use it to infer current production dashboard behavior unless the user explicitly asks about this experimental area.

Browser-initiated privileged writes go through authenticated FastAPI services.
Keep the detailed [API inventory](agents/API.MD) in sync with route permissions.

Before a workstation restart, write and check the dated handoff, including
expected processes, listeners, and verification steps. Follow the
[production runtime rules](agents/architecture/PLATFORM.md#production-runtime-and-restarts).
While the remote observer task is running, its safe concurrent commands are
`--check-config` and `--audit-state`. Its automated delivery is limited to the
configured test recipient.

## Data and Secrets

Treat these as sensitive or operational artifacts:

- Any leftover local `data/smartfuelpass/session_cookies.json` or
  `data/smartfuelpass/auto_login_session.json` files. SmartFuelPass JSON
  session persistence is retired; do not read, restore, or commit these files.
- `C:\ProgramData\monitorovaci_platforma\caddy-dashboard-auth.env`
- `C:\ProgramData\monitorovaci_platforma\dashboard-proxy-credentials.txt`
- Any `.env`, credentials, cookies, tokens, browser sessions, or account data.
- Raw meter data and imported source files unless the user explicitly requests inspection.
- Device photo paths and photo files referenced by source columns such as `foto`; serve them only through authorized API paths.

Known hygiene topics to handle only after explicit approval:

- Historical SmartFuelPass session files exist in Git history; expire portal
  sessions externally if old cookies may still be valid.
- `core/scheduler/locks/*.lock` are tracked runtime lock artifacts.
- `frontend_next/tsconfig.tsbuildinfo` is a tracked build artifact.
- `.gitignore` ignores `moduly/mereni/elektromery/data/*.ts` but not nested files such as `moduly/mereni/elektromery/data/old/*.ts`.

## Time Semantics

Time handling is a core project constraint.

Important modules:

- `moduly/mereni/time_semantics.py`
- `moduly/apps/dashboard/time_semantics.py`

Canonical time columns include:

- `source_date`
- `time_utc`
- `time_basis`
- `source_timezone`
- `source_utc_offset_minutes`
- `time_fold`
- `timestamp_position`

SmartFuelPass intervals use start/end UTC/source semantics. Do not simplify timezone or interval handling without checking existing tests and domain behavior.

## Testing

Prefer targeted tests first, then broader tests when risk justifies it.

- `tests/test_api_authorization_regression.py` is the executable authorization
  inventory for FastAPI. New or changed routes must update its explicit public,
  admin, section/page, and device-scope expectations and preserve unauthenticated
  HTTP 401 and unauthorized HTTP 403 behavior.

Common commands:

```powershell
python -m pytest tests -v --tb=short
python -m pytest tests\test_scheduler.py -v --tb=short
python -m pytest tests\test_vodomery_db_import.py -v --tb=short
python -m pytest tests\test_dashboard_navigation_config.py -v --tb=short
.venv\Scripts\python.exe -m pytest tests\test_map_routes.py tests\test_map_layers_service.py tests\test_dashboard_map_shared.py tests\test_dashboard_navigation_config.py tests\test_device_map_service.py tests\test_dashboard_responsive.py -v --tb=short
```

Experimental frontend command:

```powershell
cd frontend_next
npm run typecheck
```

Use the frontend command only for work that actually touches `frontend_next/`.

## Implementation Rules

- Use `rg` / `rg --files` for search when available.
- Prefer `apply_patch` for small single-file edits.
- Do not use destructive git commands unless explicitly requested and approved.
- Do not amend commits unless explicitly requested.
- Keep changes scoped to the user request.
- Preserve existing Czech/domain terminology in UI and reports.
- Add comments only when they clarify non-obvious behavior.
- For new code touching time semantics, imports, anomaly/event logic, permissions, or scheduler behavior, look for existing tests before editing.

## Session Closeout

Before final response on substantive work:

1. Check `git status --short`.
2. Summarize changed files and why they changed.
3. State what verification was run.
4. State what was not run and why.
5. Propose updates to `agents/decisions/DECISIONS.md` or
   `agents/history/SESSION_NOTES.md` if needed.
