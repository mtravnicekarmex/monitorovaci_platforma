# Project component inventory

Paths in backticks are relative to the repository root. See the
[documentation index](../README.md) for the operating rules and domain plans.

## Scheduler and database

- `main.py`: scheduler entry point. Imports and runs the main scheduler.

- `core/db/connect.py`: SQLAlchemy database connections for PostgreSQL and MSSQL, configured through `python-decouple`.
- `core/scheduler/job_schedule.py`: single source of truth for APScheduler cron schedules. As of
  2026-08-28 the scheduled `daily_job` description again includes SOFTLINK
  electric-meter imports after the login/API path was rebuilt around
  `cem_lds_auth` bearer tokens and Playwright request-context API calls.
  As of 2026-11-12, the daily water branch report is scheduled for 07:30:05
  Europe/Prague in source, after the 07:16 quarter-hour import, to allow
  delayed SČVK intervals to arrive before the daily evaluation. The running
  scheduler reported its next run for 2026-11-13 at 07:30:05; first scheduled
  execution proof remains pending.
- `core/scheduler/scheduler.py`: scheduler execution, locks, metrics, manual run specs, and alert emails.
  The `daily_job` now uses an independent-step runner so a failing independent
  step does not prevent later independent steps from running; it raises one
  aggregate `SchedulerContextError` after attempted steps. `daily_job` runs
  `meteo_sync` and `SOFTLINK_save_to_database_all`; the SOFTLINK measurement
  import is also available as a manual internal step locked to `daily_job`.
  `weekly_job` includes `send_weekly_new_elektromery_report` for the
  SOFTLINK device inventory path. Both SOFTLINK fetchers use Playwright
  Chromium only for login/session state and call `cem2.softlink.cz` APIs via
  Playwright request context with the `cem_lds_auth.access_token` bearer token,
  avoiding browser CORS-dependent `fetch` calls. Do not print token values or
  raw SOFTLINK payloads.
- `core/scheduler/metrics.py`: scheduler metrics persistence in `core/scheduler/logs/scheduler_metrics.json`.
- `core/scheduler/database_availability_state.py`: local SQLite state and
  transition-event persistence for PostgreSQL/MSSQL availability.

## Monitoring agents

The independent remote observer lives in `monitoring_agent/`; local agents
live in `local_monitoring_agents/`. For endpoint contracts, standalone checkout
identities, deployment evidence, and test-delivery history, see the
[observer rollout record](../history/archive/MONITORING_AGENT_ROLLOUT_THROUGH_2026-09-09.md).
For current work, see the [implementation roadmap](../plans/monitoring/MONITORING_AGENT_IMPLEMENTATION_ROADMAP.md).

- `local_monitoring_agents/database_availability.py`: first roadmap item-8
  local data-bearing agent. It reads the scheduler database-availability
  SQLite store in read-only mode on the main workstation, writes only its own
  bounded sanitized state under `.local-monitoring-agent-state/`, uses an
  agent-owned writer lock, and exposes no raw reason text, service labels,
  SQLite path, SQL, credentials, delivery, provider execution, process
  control, remediation, or alert replacement.
- `local_monitoring_agents/scheduler_metrics.py`: second roadmap item-8
  local data-bearing agent. It reads the local scheduler metrics JSON
  read-only, interprets naive scheduler timestamps as Europe/Prague local
  time, writes bounded sanitized agent-owned state under
  `.local-monitoring-agent-state/`, and exposes only aggregate scheduler/job
  health without labels, descriptions, raw skipped reasons, logs, file paths,
  delivery, provider execution, process control, remediation, or alert
  replacement.
- `local_monitoring_agents/consumption.py`: first local water-consumption
  supervision agent. It reads current water anomaly events, alert rules and
  delivery records, the prediction-alert state, and stored daily limit results
  without source writes. It compares expected email delivery only for the
  runtime-selected water model version; candidate model events are not
  email-alert inputs. Scheduler completion listeners trigger quarter-hour
  and daily checks; its bounded agent-owned state feeds only the admin agent
  overview. The active-model correction was runtime-verified after a real
  workstation restart and a successful 2026-11-12 quarter-hour cycle;
  it adds no agent email delivery or legacy-alert replacement.
- `local_monitoring_agents/water_pilot_email.py` and `water_pilot_report.py`
  implement the 2026-11-18 water email pilot. The main workstation's
  `WaterAlertPilotDaily` Windows task sends the previous calendar day's real
  water alert digest at 08:00 Europe/Prague to the Outlook sender mailbox.
  It selects source facts in a read-only transaction and records SMTP
  outcomes in the pilot's private SQLite store. See DEC-247.
- `local_monitoring_agents/consumption_core.py`: pure, meter-neutral lifecycle
  merge for source-run idempotence, bounded findings, and transition history.
- `monitoring_agent/incidents.py`: pure monitoring-agent incident rule and
  lifecycle engine. Rule version 1 consumes normalized observation facts or
  complete-cycle snapshots, returns sanitized states/transitions, and performs
  no persistence, delivery, network access, `.env` reads, target mutation, or
  alert replacement. Persistence/outbox state is implemented separately in
  `monitoring_agent/incident_store.py`; runtime delivery is implemented only
  by the separate gated `monitoring_agent/runtime_delivery.py` bridge.
- `monitoring_agent/incident_store.py`: bounded local monitoring-agent
  incident state and delivery-intent outbox store. It persists only normalized
  incident states, sanitized transition records, report references, and outbox
  retry/dead-letter/claim state in `incident_state.json`. It is not a sender
  and has no recipients, credentials, message body, network access, delivery
  authorization, target mutation, or alert replacement capability.
- `monitoring_agent/interpretation.py`: pure draft-only interpretation
  contract over confirmed monitoring incidents. It uses supplied report
  snapshots and an injected provider object only when explicitly enabled in
  draft mode; it adds no `.env` keys, no provider credentials, no network
  client, no polling-loop integration, no state writes, no delivery, no
  process control, and no alert suppression. Disabled, candidate-only, missing
  provider, provider-failed, invalid, or unsafe output falls back to the
  deterministic report.
- `monitoring_agent/shadow_pilot.py`: pure shadow-pilot comparison contract
  for roadmap item 7. It compares supplied sanitized monitoring-agent and
  legacy-alert detection/recovery events over one reviewed period, reports
  matched detections, delays, recoveries, duplicates, false positives, false
  negatives, and blind spots, and renders a bounded redacted operator summary.
  It performs no `.env` reads, database inspection, endpoint polling,
  delivery, interpretation-provider calls, state writes, process control, or
  alert suppression/replacement.
- `monitoring_agent/runtime_shadow.py`: runtime shadow-only incident
  persistence bridge for roadmap item 7. It evaluates the completed polling
  cycle through the deterministic incident lifecycle, applies it to the
  bounded local `IncidentStateStore`, prints sanitized aggregate
  `shadow_incidents`, and supports audit contract 8. It performs no delivery,
  provider execution, remediation, target mutation, process control, or
  legacy-alert suppression/replacement.
- `monitoring_agent/runtime_delivery.py`: opt-in runtime delivery bridge for
  controlled test email only. It runs after a completed observation cycle only
  when `DELIVERY_AUTOMATION_ENABLED=true`, reads only approved non-prefixed
  delivery keys, sends at most one due pending outbox item per cycle to
  `DELIVERY_TEST_RECIPIENT`, writes only sanitized delivery attempt state
  through `IncidentStateStore`, and performs no production delivery, provider
  execution, target mutation, remediation, process control, or legacy-alert
  replacement.
- `monitoring_agent/orchestrator.py`: file-only/shadow-only orchestrator v1
  correlation engine. It consumes only registry-approved sanitized snapshot
  files, normalizes agent status/freshness/evidence gaps/counts, computes
  bounded correlation findings, rejects duplicate agent identities, rejects
  `.env` sources, and performs no live polling, `.env` reads, delivery,
  provider execution, state mutation, process control, remediation, or alert
  replacement.
- `monitoring_agent/orchestrator_cli.py`: operator CLI for the file-only
  orchestrator proof. `python -m monitoring_agent.orchestrator_cli run`
  consumes a static registry and sanitized source files and writes bounded JSON
  and/or Markdown outputs; it does not register tasks or change runtime
  configuration.
- `monitoring_agent/orchestrator_export_cli.py`: file-only input preparation
  helper for the orchestrator. `python -m
  monitoring_agent.orchestrator_export_cli wrap-remote-audit` reads a supplied
  sanitized remote `--audit-state` JSON object from a file or stdin, rejects
  `.env` paths and wrong events, adds `captured_at`, and writes wrapped JSON
  for `remote_agent_audit_v8`; it does not poll endpoints, read `.env`, send
  email, mutate state, or control tasks.

- `scripts/update_remote_monitoring_agent_audit.ps1`: operator helper for
  validating a sanitized remote monitoring-agent audit JSON and atomically
  writing `data/monitoring_agents/remote-agent-audit.json` for the dashboard
  overview. It rejects `.env` input, requires audit contract 8, and does not
  contact the network or control the remote Scheduled Task.
- `scripts/export_remote_monitoring_agent_audit.ps1`: supervision-station
  helper intended for scheduling. It runs only the safe
  `run_monitoring_agent.py --audit-state` command in a supplied remote-agent
  checkout, validates audit contract 8, adds `captured_at`, and atomically
  writes the requested output path, normally the main workstation's
  `data/monitoring_agents/incoming/` share.

- `scripts/export_monitoring_orchestrator_local_inputs.py`: file-only
  orchestrator pilot input helper. It exports the two local sanitized
  monitoring facade aggregates into `artifacts/monitoring/orchestrator/...`,
  optionally includes a supplied sanitized remote audit JSON, and writes a
  static orchestrator registry. It does not read `.env`, poll endpoints, send
  email, mutate application state, or control tasks.
- `scripts/run_database_availability_local_agent.py`: manual/Task-ready
  one-shot runner for the first item-8 local data-bearing agent. It reads the
  local scheduler database-availability SQLite store read-only and writes only
  bounded sanitized agent-owned state; it does not register itself, send
  email, read `.env`, or mutate scheduler/application state.
- `scripts/register_database_availability_local_agent_task.ps1`: explicit
  operator-run Scheduled Task registrar for the first item-8 local agent. It
  registers a limited current-user recurring task with `IgnoreNew` and a
  two-minute execution limit; it does not start, stop, or unregister tasks by
  itself.
- `scripts/run_local_monitoring_agents.py`: preferred item-8 shared local
  one-shot runner for all approved local agents. It runs DB availability and
  scheduler metrics sequentially, lets each agent keep its own state/lock, and
  returns only a sanitized aggregate result. Agent-reported `degraded`/`error`
  status is monitoring evidence, not runner failure; the runner fails only on
  execution/schema exceptions.
- `scripts/register_local_monitoring_agents_task.ps1`: preferred item-8
  Scheduled Task registrar for the shared local runner. It registers a limited
  current-user recurring task with `IgnoreNew` and a three-minute execution
  limit; it does not start, stop, or unregister tasks by itself. On
  2026-08-17 the older DB-only local task was retired and the active local
  monitoring task became `MonitoringLocalAgents`. Do not re-register the older
  DB-only task alongside the shared task because that would duplicate
  DB-availability agent executions.
- `scripts/run_scheduler_metrics_local_agent.py`: manual one-shot runner for
  the second item-8 local data-bearing agent. It reads local scheduler metrics
  JSON read-only and writes only bounded sanitized agent-owned state; it does
  not register itself, send email, read `.env`, or mutate scheduler/application
  state.

## Metering and SmartFuelPass

- `moduly/mereni/prediction/storage.py`: shared prediction selected-model
  snapshot ORM/storage for per-medium, per-identifier, per-forecast-period
  model selection.
- `moduly/mereni/plynomery/branches.py`: gas branch and billing-meter
  configuration used by the manual billing-reading report workflow.
- `moduly/mereni/plynomery/reporting/monthly_billing_report.py`: manual
  plynomery billing PDF/HTML renderer for `Fakturacni odecty`, including
  optional actual kalorimetry-based allocation for selected gas meters.
- `moduly/mereni/kalorimetry/reporting/model_rebuild_report.py`: pure
  aggregate kalorimetry candidate/selection rebuild report and escaped HTML
  rendering without delivery side effects.
- `moduly/mereni/kalorimetry/production_dry_run.py`: read-only production
  kalorimetry orchestration that preloads observations, runs candidates in
  memory, checks coherent forecast coverage, and returns aggregate results
  without persistence or activation.
- `moduly/mereni/kalorimetry/prediction_backfill.py`: pure weekly historical
  kalorimetry planner/calculator producing leakage-safe candidate metrics,
  decisions, and shared snapshot rows without an apply path.
- `moduly/mereni/kalorimetry/prediction_backfill_workflow.py`: explicit
  dry-run/apply/resume/verify workflow with immutable identity comparison,
  content fingerprints, conflict rejection, and atomic weekly writes.
- `moduly/mereni/kalorimetry/production_backfill.py`: approved-range
  kalorimetry historical backfill orchestration with aggregate preflight,
  controlled apply/resume, and exact post-write verification.
- `moduly/mereni/kalorimetry/active_profile.py`: batched period-valid
  kalorimetry selected-decision and exact profile-slot lookup for scoring and
  future consumers.
- `moduly/mereni/kalorimetry/kalorimetry_anomaly.py`: period-valid
  active-selection anomaly scoring, idempotent score persistence, and atomic
  per-stream checkpoint advancement.
- `moduly/mereni/kalorimetry/events.py`: heat-specific spike/sustained-high
  event state machine, transactional event checkpoint integration, and
  delivery-disabled alert transition planning.
- `moduly/mereni/kalorimetry/reconciliation.py`: bounded, aggregate-only,
  transaction-read-only comparison of expected historical kalorimetry
  scores/events against optional persisted state.
- `scripts/kalorimetry_reconciliation_dry_run.py`: JSON aggregate entry point
  for the kalorimetry historical score/event reconciliation.
- `scripts/kalorimetry_controlled_backfill.py`: explicit-confirmation CLI for
  the controlled kalorimetry historical backfill.

- `moduly/apps/smartfuelpass/service.py`: legacy SmartFuelPass portal-access
  helpers, charge-session report construction, PDF/email rendering, and
  database-backed weekly report assembly.
- `moduly/apps/smartfuelpass/sync.py`: legacy SmartFuelPass charge-session
  portal sync helpers retained for compatibility or historical diagnostics.
- `moduly/apps/smartfuelpass/excel_import.py`: manual SmartFuelPass
  ChargingSessions `.xlsx` parser, preview classifier, and insert-only
  PostgreSQL import for new charge sessions.
- `moduly/apps/smartfuelpass/database/models.py`: SmartFuelPass PostgreSQL
  ORM model for `monitoring.smartfuelpass_relace`.
- `moduly/apps/smartfuelpass/database/db_init.py`: SmartFuelPass table and
  migration bootstrap, including additive schema changes.

## FastAPI

- `services/api/main.py`: FastAPI application entry point and router registration.
- `services/api/core/config.py`: FastAPI runtime settings, including token and CORS configuration.
- `services/api/core/tokens.py`: custom HMAC bearer token implementation.
- `services/api/core/dependencies.py`: API authentication, admin, section, and device access dependencies.
- `services/api/routes/prediction.py`: admin-only prediction performance API
  routes for cross-media candidate and per-identifier selection views.
- `services/api/services/prediction_performance.py`: read-only cross-media
  prediction performance aggregation for candidate runs, selected-model
  snapshots, and candidate catalogs.
- `services/api/services/plynomery_billing.py`: dashboard-facing service for
  append-only gas billing readings and monthly billing report input assembly.
- `services/api/routes/kalorimetry.py`: admin outlier-review routes plus
  authenticated kalorimetry measurement and period-valid profile reads.
- `services/api/services/kalorimetry.py`: section/device-scoped kalorimetry
  measurement series and current/historical active profile availability.
- `services/api/routes/system_health.py`: admin-only system health API routes
  for safe post-restart/runtime checks.
- `services/api/services/system_health.py`: sanitized Windows runtime probes
  for boot time, startup task, expected listeners, and temporary listeners.
- `services/api/routes/monitoring.py`: dedicated authenticated, GET-only
  monitoring facade with the eight strict safe Health projections for the
  remote agent plus item-8 local-agent safe aggregate projections for database
  availability and scheduler metrics.
- `services/api/routes/smartfuelpass_excel_import.py`: admin-only raw `.xlsx`
  upload endpoints for SmartFuelPass preview and insert-only import.
- `services/api/schemas/monitoring.py`: allowlisted response contracts for the
  monitoring facade; unsafe/transient Health fields are excluded before
  network serialization.
- `services/api/services/monitoring_facade.py`: explicit projectors from the
  existing Health collectors and approved local-agent snapshots into the safe
  monitoring response contracts.
- `services/api/routes/admin.py`: admin-only operational API routes,
  including the read-only `/api/v1/admin/monitoring-agents` overview and the
  `/api/v1/admin/monitoring-agents/remote-audit` validated audit update
  endpoint for automation clients.
- `services/api/services/agent_management.py`: dashboard-facing read-only
  agent overview. It aggregates the remote observer from sanitized audit-v8
  file input at `data/monitoring_agents/remote-agent-audit.json` plus the
  local DB-availability and scheduler-metrics agent facades. On each overview
  call it automatically imports the newest valid JSON from
  `data/monitoring_agents/incoming/`, rejects invalid remote audit files, and
  exposes only safe summaries; it does not poll the supervision station or
  control agent processes.
- `services/api/services/scheduler_health.py`: shared detailed Scheduler Health
  collector reused by the administrator route and safe monitoring facade.
- `services/api/routes/map.py`: general map API for layer catalog, features, filter options, and authorized device images.
- `services/api/services/map_layers.py`: map-layer metadata, access checks,
  filtering, distinct filter options, and image proxy orchestration. Filter
  option queries exclude source rows whose normalized geometry is empty so UI
  filters stay aligned with drawable map features.
- `services/api/services/device_map.py`: GeoJSON map feature loading, device
  detail enrichment, and map image file resolution. Feature queries convert
  curved geometries to lines and exclude empty normalized geometries before
  serializing GeoJSON so one invalid source feature cannot stop Leaflet from
  drawing later features.

## Dashboard and proxy

- `moduly/apps/dashboard/login.py`: main Streamlit dashboard entry point.
- `moduly/apps/dashboard/navigation_config.py`: authoritative Streamlit navigation and permissions configuration.
- `moduly/apps/dashboard/auth.py`: Streamlit authentication/session state and API login flow.
- `moduly/apps/dashboard/responsive.py`: shared mobile breakpoint and responsive page styles for pilot dashboard pages.
- `moduly/apps/dashboard/map_shared.py`: shared Leaflet map HTML rendering and map API payload helpers.
- `moduly/apps/dashboard/database/models.py`: dashboard user and permission model.
- `moduly/apps/dashboard/database/db_init.py`: dashboard and feature table bootstrap.
- `moduly/apps/dashboard/pages/37_system_health.py`: Streamlit admin page for
  safe system health and post-restart verification checks.
- `moduly/apps/dashboard/pages/42_sprava_agentu.py`: Streamlit admin-only
  agent-management page. It displays the remote observer and local monitoring
  agents from `/api/v1/admin/monitoring-agents`, including status, freshness,
  activity, evidence gaps, safe summary fields, and explicit non-management
  capabilities. The remote-audit import is automatic through the backend
  import directory.
- `moduly/apps/dashboard/pages/38_prediction_performance.py`: Streamlit
  admin page for cross-media prediction candidate performance and
  per-identifier selected-model snapshots.
- `moduly/apps/dashboard/pages/34_plynomery_fakturacni_odecty.py`: Streamlit
  admin page for manual plynomery billing readings and manual PDF creation.
- `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`: Streamlit admin page for map layer configuration.
- `moduly/apps/dashboard/pages/36_mapove_podklady.py`: Streamlit `Mapove podklady / Mapa` page,
  including the full-viewport map layout CSS and the Streamlit sidebar toggle
  preservation while Leaflet owns in-map controls.

- `frontend_next/`: experimental Next.js MVP. It is not the active production dashboard and is not currently used in daily operation. Treat it as a future migration/prototype area, not as the source of truth for current dashboard behavior.
- `.streamlit/config.toml`: Streamlit server and navigation settings.
- `Caddyfile`: tracked mirror of the deployed public proxy configuration at `C:\Program Files\Caddy\Caddyfile`.

## Plans, runbooks, and inventories

- `agents/security/DASHBOARD_SECURITY_CHECKLIST.md`: tracked public dashboard security
  remediation plan and status.
- `agents/plans/prediction/PREDICTION_PIPELINE_PLAN.md`: target architecture and rollout plan for the
  shared prediction pipeline, candidate plugins, forecast horizons, and
  per-identifier model selection.
- `agents/plans/plynomery/PLYNOMERY_PREDICTION_PIPELINE_PLAN.md`: active step-by-step implementation
  and verification plan for per-identifier plynomery prediction, scoring,
  dashboard, and report integration.
- `agents/inventories/PLYNOMERY_REPORT_CONSUMER_INVENTORY.md`: reviewed classification of every
  gas report/output and direct prediction-profile consumer, including
  intentionally actual-only outputs and the step 20 direct-read review queue.
- `agents/runbooks/PLYNOMERY_POST_RESTART_RUNBOOK.md`: mandatory gas-pipeline restart,
  post-boot verification, score/event reconciliation safety contract, and
  aggregate completion checks.
- `agents/plans/kalorimetry/KALORIMETRY_PREDICTION_PIPELINE_PLAN.md`: active step-by-step plan for the
  complete kalorimetry import, profile, selection, historical backfill,
  scoring, API, dashboard, and downstream-consumer lifecycle.
- `agents/inventories/KALORIMETRY_CONSUMER_INVENTORY.md`: reviewed classification of every
  kalorimetry prediction-bearing, actual-only, anomaly/event, model-rebuild,
  device/inventory, report, and scheduler consumer.
- `agents/runbooks/KALORIMETRY_ACTIVATION_RUNBOOK.md`: mandatory Monday 2026-08-03 forecast
  preflight, approval, current-snapshot activation, scoring/event pilot,
  scheduler, regression, restart, and post-rollout checklist.
- `agents/plans/monitoring/SCHEDULER_MONITORING_AGENT_PLAN.md`: approved
  step-by-step design for the first independent read-only monitoring agent,
  its deterministic incident lifecycle, test-mode reporting, and the
  separately gated path toward eventual alert-layer replacement.
- `agents/plans/monitoring/MONITORING_AGENT_IMPLEMENTATION_ROADMAP.md`:
  approved nine-step live checklist from safe observation expansion through
  incident/report/delivery/interpretation work, shadow validation, local
  agents, and the later evidence-driven orchestrator design.
- `agents/plans/monitoring/SCHEDULER_MONITORING_AGENT_REMOTE_RUNTIME_DESIGN.md`:
  selected cross-workstation boundary, private monitoring API facade,
  network/authentication constraints, known blind spots, and the required
  remote failure-isolation proof.
- `agents/plans/monitoring/AGENTIC_SUPERVISION_CENTER_ARCHITECTURE.md`:
  hub-and-spoke boundary for the clean remote supervision center, minimal
  distribution bundle, local data-bearing agents, Tailscale facade, packaging,
  installation, self-monitoring, and future-agent onboarding.
- `agents/plans/monitoring/MONITORING_ORCHESTRATOR_DESIGN.md`: accepted
  roadmap item 9 architecture baseline for the first supervision-center
  orchestrator, based on the verified remote observer plus DB-availability
  and scheduler-metrics local agents. It inventories observed shared
  contracts, failure isolation, allowed read-only correlation, explicit
  non-goals, and the next approved file-only/shadow-only CLI scope before any
  runtime-contract change.
- `agents/plans/monitoring/MONITORING_AGENT_REPORTING_LAYER_HANDOFF.md`:
  verified deployed 0.7 task/restart baseline, local 0.8 observation-contract
  candidate, audit interpretation rules, safe reporting inputs, and known
  activation gaps before deterministic reporting work.
- `agents/inventories/MONITORING_AGENT_HEALTH_ENDPOINT_INVENTORY.md`: reviewed
  allowlist and retention classification for every Health API field available
  to the first monitoring agent, including explicitly excluded log and
  manual-run surfaces.
- `agents/inventories/MONITORING_AGENT_REMOTE_WORKSTATION_INVENTORY.md`:
  non-secret Windows 11/Python 3.14 remote-station baseline, selected Tailscale
  pilot direction, remaining ownership questions, and staged verification
  sequence.
- `agents/inventories/SECURITY_SECRET_INVENTORY.md`: non-secret inventory of production secret,
  credential, session, and sensitive runtime artifact locations.

## Dependencies, operational scripts, and tests

- `requirements-production.in`: reviewed direct production dependency pins.
- `requirements-production.lock.txt`: exact production direct and transitive
  dependency set for CPython 3.14 on Windows.
- `requirements-security.in`: reviewed direct dependency pins for the isolated
  local security-tooling environment.
- `requirements-security.lock.txt`: exact dependency set for `.venv-security`.
- `requirements-api.txt`: compatibility entry point that installs the
  production lock.
- `scripts/bootstrap_production_environment.ps1`: creates and verifies the
  isolated `.venv-production` runtime.
- `scripts/bootstrap_security_toolchain.ps1`: creates the isolated
  `.venv-security` audit-tooling environment.
- `scripts/run_dependency_audit.ps1`: audits the production dependency lock
  and installed `.venv-production` packages through `.venv-security`.
- `scripts/register_dependency_audit_task.ps1`: registers the daily Windows
  dependency vulnerability audit scheduled task.
- `scripts/secret_hygiene_scan.py`: redacted scanner for tracked files and Git
  history; reports sensitive paths and likely secret assignments without
  printing values.
- `scripts/code_integrity_scan.py`: creates and checks the approved code
  integrity SHA-256 manifest for tracked code/deployment files.
- `scripts/run_code_integrity_scan.ps1`: production PowerShell entry point for
  manual or scheduled code integrity baseline/scan runs.
- `scripts/register_code_integrity_scan_task.ps1`: idempotent helper for
  registering the daily Windows code integrity scheduled task.

- `scripts/run_with_rotating_log.py`: captures API, Streamlit, and Caddy
  stdout/stderr into size-rotated ProgramData logs.
- `tests/`: pytest suite for scheduler, imports, dashboards, reports, auth/navigation, anomaly handling, and supporting services.
- `tests/test_monitoring_agent.py`: focused safety and synthetic-contract tests
  for the unregistered remote observer skeleton.
