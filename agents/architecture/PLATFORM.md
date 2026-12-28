# Platform architecture and operating rules

Use this reference for changes to the platform and its Windows runtime.
The [component inventory](../inventories/PROJECT_MAP.md) identifies the source
modules and operational scripts. Code paths below are relative to the repository root.

## Database and API boundaries

- PostgreSQL schemas are the main normalized storage layer.
- Project/dashboard application data uses only `dashboard`, `dbo`,
  `evidence`, `monitoring`, `mssql`, `revize`, and `web_search` (DEC-177).
  `qgis` is pending retirement; introduce no new dependencies there.
  System catalogs and the installed `postgis` extension are infrastructure,
  not additional application-data schemas. Before retiring `qgis`, resolve
  data disposition, incoming dependencies and `search_path`; see
  `agents/plans/database/PROJECT_SCHEMA_AUDIT_2026-10-07.md`.
- `monitoring` stores measurements, anomaly scores/events, alerting/outlier tables, SmartFuelPass, and meteo data.
- `dashboard` stores Streamlit users and permissions.
- `web_search` stores search monitors and results.
- `revize` stores revision/evidence data.
- `dbo` contains source or legacy operational tables, including some MSSQL-related structures.
- `evidence` contains QGIS/evidence device metadata.
- FastAPI should be the preferred boundary for new external or frontend-facing capabilities.
- Browser-initiated privileged writes must execute through authenticated
  FastAPI services. Revision and device-list mutations use
  `/api/v1/admin/revize` and `/api/v1/admin/devices/{meter_key}` with both
  route-level and service-level admin checks; do not restore direct
  PostgreSQL/MSSQL writes in Streamlit pages or shared UI modules.
- Dashboard revision renewal preserves history. `Obnovit revizi` must call
  the dedicated admin API renewal operation, create a new revision row, and
  mark the source row through `revize.revize.nahrazena_revizi_id`. The normal
  `Prehled / Revize` list shows only current rows by default; historical
  replaced rows are available only through the explicit record-scope filter.
  Apply `scripts/postgres_revize_replacement_link.sql` before deploying code
  that reads or writes this replacement link.
- FastAPI liveness must not depend on database availability. Dashboard table
  initialization runs as a background retry task; `/health/ready` returns HTTP
  503 until that initialization succeeds.
- Streamlit remains the active dashboard unless a task explicitly targets the experimental Next.js area.
- Shared behavior should live in modules/services, not in duplicated page logic.

## Dashboard

- Streamlit is the active dashboard.
- Navigation and permission definitions belong in `moduly/apps/dashboard/navigation_config.py`.
- Login/session behavior belongs in `moduly/apps/dashboard/auth.py`.
- Dashboard login survives browser reload through the
  `__Host-monitoring_dashboard_session` HttpOnly cookie. The cookie is always
  `Secure`, `SameSite=Lax`, and scoped to `Path=/` without a `Domain`
  attribute. FastAPI owns cookie creation and deletion through
  `/api/v1/auth/browser-session`.
- Dashboard bearer tokens use a 30-minute rolling request-inactivity limit and
  an 8-hour absolute session limit by default. Active Streamlit sessions renew
  at most once every five minutes through `/api/v1/auth/session/refresh`.
- Password, role, activation, section, page, and device-permission changes
  increment `token_version` and revoke existing bearer tokens and browser
  sessions. Email-only changes do not revoke sessions.
- New and changed dashboard passwords use one shared validator: at least 15
  characters, up to 1024 characters, Unicode and spaces allowed, no character
  composition rule, and rejection through the tracked local password
  blocklist. Passwords are NFC-normalized before hashing.
- Dashboard password hashes use PBKDF2-HMAC-SHA256 with 600,000 iterations.
  Older valid PBKDF2 hashes remain accepted and are rehashed after the next
  successful login without forcing a bulk password reset.
- Dashboard database bootstrap belongs in `moduly/apps/dashboard/database/db_init.py`.
- General map UI belongs to `moduly/apps/dashboard/pages/36_mapove_podklady.py`; map-layer administration belongs to `moduly/apps/dashboard/pages/35_mapove_vrstvy.py`.
- Shared map rendering and request helpers belong in `moduly/apps/dashboard/map_shared.py`.
- All active Streamlit dashboard pages use the shared mobile layout from `moduly/apps/dashboard/responsive.py` through the common `login.py` entry point.
- `Health systemu` is an admin-only dashboard page for post-restart and
  operational health checks. It must use authenticated FastAPI endpoints and
  display safe statuses, timestamps, listener summaries, and aggregates only.
  Do not expose secrets, environment values, bearer tokens, cookie values,
  raw process command lines, raw portal rows, or raw device photo paths.
- Desktop remains the default layout; mobile rules apply below the shared `720px` breakpoint.
- On mobile, general page columns stack vertically, metric rows use two cards per row, and tables, charts, forms, dialogs, tabs, images, and action buttons must remain usable without page-level horizontal overflow.
- Mobile map geolocation stays in the browser, is requested only after a user action, and must not be persisted or sent to the API.
- Browser geolocation on a remote phone requires the dashboard to be opened through a trusted HTTPS origin; plain LAN HTTP is not sufficient.
- For dashboard page changes, prefer small helpers and tested filtering/formatting behavior.
- For visual or UX changes, preserve existing project patterns unless the user explicitly asks for redesign.
- Branch overview hourly graphs plot the current incomplete hour at the latest real measurement timestamp so the chart does not appear stale.
- Vodomery overview graphs build the prediction series independently across
  the complete selected date range. Actual and cumulative-actual series stop
  at the last available measurement and must not be extended into future
  buckets with zero consumption.
- Vodomery photo paths stored under `P:\` require a server-side fallback to `\\SERVER1A\Company\`, because service processes may not inherit interactive mapped drives.
- Map GeoJSON should expose only photo availability such as `has_photo`; raw and resolved filesystem paths must remain server-side.
- The `B1_V1` monthly report runs on the last Czech business day at 13:03 and uses the interval from 13:15 on the previous month's last Czech business day through 13:00 on the current month's last Czech business day.

## Map layers and browser access

- `Mapove podklady` uses general FastAPI map endpoints and admin-configured metadata in `dashboard.Map_Layers`.
- `Mapove podklady / Mapa` uses a full-width Streamlit iframe where Leaflet owns base-layer, overlay, location, and visible-layer filter controls. Streamlit prepares the safe catalog, filter-option, and feature payload with bearer authentication; iframe JavaScript receives no bearer token and currently does not call map feature/filter APIs directly.
- Hidden map overlays are registered empty in Leaflet and lazy-initialize their GeoJSON only after the first `overlayadd`. The in-map filter panel shows only currently visible filterable overlays and groups filters per layer.
- The expanded Leaflet layers panel keeps its natural Leaflet/content width.
  The in-map `Filtry` panel measures that expanded layer-control width in
  `map_shared.py` and applies it through `--map-filter-panel-width`; do not
  force the main layer panel wider just to align the two controls.
- The map page intentionally removes Streamlit page padding and sizes the
  iframe/Leaflet map to the browser viewport height. Preserve the Streamlit
  header as transparent, fixed, zero-height, and overflow-visible rather than
  hiding it with `display:none`, because the sidebar open/collapse controls
  live there and must remain visible/clickable above the map. In Streamlit
  1.57, the expanded-sidebar control is `stSidebarCollapseButton`, while the
  collapsed-sidebar open control is `stExpandSidebarButton` inside
  `stToolbar`; do not hide `stToolbar` as a whole on this page. When
  `stExpandSidebarButton` is present, the page intentionally keeps only a
  narrow `--map-sidebar-toggle-gutter` left gutter for that button; otherwise
  the map block's left padding remains zero.
- Map layer `style.conditionalStyle` supports backward-compatible single
  conditions (`property`/`operator`/`value`) plus compound rule conditions
  using `all` for AND and `any` for OR. Rules are evaluated in order and the
  first matching rule supplies the style override; `fallback` semantics remain
  unchanged. Keep conditional-style property collection in sync between
  `services/api/services/map_layers.py` and
  `moduly/apps/dashboard/pages/35_mapove_vrstvy.py` so all referenced source
  columns are included in GeoJSON properties.
- Map feature images must be resolved server-side from `layer_id` and device identifier; do not expose an endpoint that serves arbitrary client-supplied file paths.
- Browser map image loading must use same-origin `/api/v1/map/images` through Caddy, which routes `/api/*` to FastAPI and other requests to Streamlit.
- Map iframe JavaScript must never receive the main API bearer token. The image endpoint authenticates through HttpOnly dashboard cookies; other API routes continue to require bearer authentication.
- Map image loading may also use the dedicated HttpOnly
  `__Secure-monitoring_map_image_session` cookie, scoped to
  `/api/v1/map/images` with `SameSite=None`, so Streamlit iframe fetches can
  authenticate without exposing the main bearer token to JavaScript.
- Do not restore a cross-origin map image API override. Deployments must expose the image endpoint under the dashboard origin so the browser can use the protected session cookie without disclosing it to JavaScript.
- Leaflet `1.9.4` JavaScript, CSS, images, license, and source metadata are vendored under `moduly/apps/dashboard/assets/leaflet/1.9.4` and embedded by `map_shared.py`; do not restore runtime executable-code loading from a public CDN.

## Scheduler

- Keep schedule definitions in `core/scheduler/job_schedule.py`.
- Scheduler execution, locks, manual jobs, metrics, and alert emails are handled in `core/scheduler/scheduler.py`.
- Metrics are persisted by `core/scheduler/metrics.py`.
- Avoid adding schedule definitions directly inside feature modules.
- When changing scheduler behavior, run targeted scheduler tests and check manual-run compatibility.
- Dashboard refreshes tied to `quarter_hour_job` must derive its exact run minutes from the central scheduler specification and refresh after those slots; do not assume regular 15-minute spacing.
- Scheduled database jobs check API, Streamlit dashboard, and Caddy availability
  before the database preflight. Runtime outages do not stop the data job, but
  send one transition alert per unavailable service until it recovers.
- Scheduler alert content is selected per recipient. An address assigned to an
  active dashboard admin account receives technical details; all other
  recipients receive only the existing brief description. Database brief
  alerts contain only `Nedostupnost POSTGRES` and/or `Nedostupnost MSSQL`.
  Runtime brief alerts contain only `Nedostupnost API`,
  `Nedostupnost DASHBOARD`, and/or `Nedostupnost CADDY`.
- Admin-recipient classification uses a short-lived local cache of SHA-256
  email hashes refreshed after successful PostgreSQL preflight checks. Missing,
  invalid, or stale classification must fail closed to the brief alert.
- Only `quarter_hour_job` records PostgreSQL/MSSQL availability transitions in
  local SQLite under `core/scheduler/data/database_availability.sqlite3`.
  Send one alert when a database first becomes unavailable, suppress repeated
  outage emails, and send one recovery summary after the first successful
  check. Other scheduled jobs still skip on failed database preflight but do
  not emit database availability emails.
- Recovery summaries report the first failed and first successful
  `quarter_hour_job` observations and the observed outage duration. These times
  are scheduler observation boundaries, not exact network-transition times.
- Pending SQLite transition events are marked delivered only after successful
  email delivery. SQLite failures must not fail or unblock the data job; log
  them and suppress database availability email rather than reverting to
  repeated stateless alerts.

Known job families:

- `quarter_hour_job`
- `hourly_job`
- `daily_seven_and_two_job`
- `daily_job`
- `daily_vodomery_branch_report_job`
- `weekly_job`
- `smartfuelpass_weekly_report_job`
- `monthly_job`
- `monthly_b1_v1_consumption_report_job`

## Production runtime and restarts

- Public dashboard HTTPS is served at `https://monitoring.armexholding.cz`.
- Caddy adds the reviewed public security headers. HSTS, `nosniff`,
  `Referrer-Policy`, `X-Frame-Options`, and `Permissions-Policy` are enforced;
  the Streamlit-compatible CSP remains report-only until authenticated browser
  workflows have been reviewed against collected violations.
- The public `Permissions-Policy` must preserve same-origin geolocation for the
  map page. Do not change it to `geolocation=()` while mobile map location is a
  supported dashboard feature.
- Caddy removes public `Server` and `Via` response headers. Do not restore
  upstream or proxy fingerprinting headers without an operational reason.
- Caddy uses an explicit HTTP listener for HTTP-to-HTTPS redirects and disables
  automatic redirects so `Server`/`Via` stripping also applies to redirect
  responses.
- Public `/docs`, `/redoc`, and `/openapi.json` must return HTTP 404 at the
  Caddy layer before the Streamlit fallback. Do not let documentation-looking
  paths fall through to the Streamlit shell.
- Caddy exposes the Streamlit login page directly without a second browser
  authentication prompt. FastAPI rate-limits `/api/v1/auth/login` by normalized
  account identifier and trusted client IP with temporary increasing lockouts.
- Authentication events are written as rotated JSONL audit records under
  `C:\ProgramData\monitorovaci_platforma\logs\auth_audit.jsonl` by default.
  Audit records contain normalized identifiers, trusted source IPs, result and
  reason categories, and security-alert counters; they must never contain
  passwords, bearer tokens, or cookie values.
- Uvicorn accepts forwarded client information only from the loopback Caddy
  proxy; application code uses the trusted request scope rather than parsing
  raw `X-Forwarded-For` headers.
- `https://monitoring.armexholding.cz` is the only supported public client entry point; direct client access through the public IP address is not required or supported.
- This multi-homed production workstation cannot validate the public dashboard
  through its own public address because the Internet path has no working
  hairpin route. Post-restart checks must use local Caddy TLS/SNI for on-host
  routing and an actual external client for independent public reachability;
  an on-host public-hostname timeout alone is not a dashboard outage.
- `start_api_dashboard.bat` starts or reloads `C:\Program Files\Caddy\caddy.exe` only after FastAPI and Streamlit health checks pass.
- Production FastAPI, Streamlit, and scheduler processes use the isolated
  `.venv-production` environment. Startup fails closed if Python is not 3.14,
  pip is not the reviewed version, a locked package is missing or mismatched,
  or an unlocked package is present.
- Dependency vulnerability scanning uses the separate `.venv-security`
  environment. Do not install `pip-audit` or security-tooling packages into
  `.venv-production`; that would break the production exact-lock invariant.
- Production Uvicorn uses one worker without `--reload`. Development reload
  behavior belongs only in explicitly named `*_dev.ps1` launchers that use
  `.venv`.
- API and Streamlit remain bound to `127.0.0.1`; Caddy is the only public
  application listener and its admin API remains on `127.0.0.1:2019`.
- API, Streamlit, and fresh-start Caddy output is written under
  `C:\ProgramData\monitorovaci_platforma\logs` with 10 MiB files and 10 rotated
  backups. Scheduler logs remain daily rotated with 14 backups; authentication
  audit records retain their separately configured 90-day rotation.
- Code integrity baselines are stored outside the repository at
  `C:\ProgramData\monitorovaci_platforma\security\code_integrity_manifest.json`
  by default. Scan reports are written under
  `C:\ProgramData\monitorovaci_platforma\logs\security`. Create a new baseline
  only after the current code state is reviewed and either committed or
  explicitly approved; do not baseline a dirty working tree silently.
- The code integrity scan is a local drift detector for tracked code and
  deployment configuration. It is not tamper-proof against an actor who can
  modify both the repository and the scheduled scan mechanism.
- Secret hygiene scan reports must remain redacted. Do not print raw scanner
  match values, cookie payloads, token strings, passwords, or credential file
  contents.
- The runtime Caddy configuration is `C:\Program Files\Caddy\Caddyfile`; keep the tracked root `Caddyfile` synchronized with it.
- On the Windows production workstation, `start_api_dashboard.bat` is launched
  by Windows Task Scheduler with the trigger `At system startup`. This allows
  FastAPI, Streamlit, the scheduler, and Caddy to start without an interactive
  user login.
- Processes started by that scheduled task run in a non-interactive session;
  their console windows are not available for later operational control.
- The current supported way to renew or restart the complete runtime process
  set is to restart the whole Windows workstation. Do not assume that an agent
  can safely stop and recreate individual production processes from the current
  interactive session.
- The startup task retries launcher-level failures three times at one-minute
  intervals, but it does not supervise a child process after the launcher has
  completed. A later API, Streamlit, scheduler, or Caddy process exit therefore
  requires the supported full-workstation recovery procedure.
- The current scheduled task runs as `tra` with password logon and
  `RunLevel=Highest`. This is an accepted least-privilege gap. Do not change
  the task account or elevation without verifying access to the project,
  protected environment, ProgramData state/logs, databases, network shares,
  ports 80/443, and Caddy certificate storage. A future dedicated
  non-interactive service account should receive only those rights.
- Changes to the launcher or process startup arguments take effect only after
  the scheduled task runs again, normally after a workstation restart. Do not
  redesign this startup/recovery model without explicit user approval.
- Before every workstation restart, append a dated restart handoff to
  `agents/history/SESSION_NOTES.md`. The handoff must preserve the current
  conversation/task
  state, completed and pending work, changed/uncommitted files, deployment
  state, reason for restart, and any sensitive artifacts that must not be
  printed or modified.
- The same handoff must list the expected post-restart processes and listeners,
  plus exact health, scheduler, Caddy, routing, authentication, and
  change-specific verification steps. Do not request or initiate a restart
  until this handoff has been written and checked.
