# API.MD

Purpose: maintained inventory of live FastAPI endpoints for dashboard and future
frontend integrations.

Last reviewed: 2026-10-12

Source of truth:

- Runtime app: `services/api/main.py`
- Route modules: `services/api/routes/*.py`
- Authorization inventory: `tests/test_api_authorization_regression.py`

Maintenance rule:

- Every new, removed, or behavior-changing API endpoint must update this file
  in the same change.
- Authorization expectations must stay synchronized with
  `tests/test_api_authorization_regression.py`.
- Do not document secrets, bearer tokens, cookies, raw SQL, raw operational
  payloads, or private filesystem paths.

## Water-meter reference (activated 2026-10-12)

With the separately authorized activation of VODOMERY_REFERENCE_ENABLED,
PUT /api/v1/vodomery/expected-zero and POST/PATCH /api/v1/vodomery/alert-rules
validate exact identifiers against the local reference. Unknown identifiers,
invalid surrounding whitespace or rejected source synchronization return
HTTP 400 with a bounded error code before the consumer write. Historical
reference keys remain usable; NULL global alert rules remain allowed.
Admin authorization and response shapes are unchanged. The source default is
disabled, but the production flag was enabled on 2026-10-12 after all five FKs
were migrated and validated. The first scheduled reference-aware import passed.

## Public Shape

Production clients use `https://monitoring.armexholding.cz` through Caddy.
FastAPI is mounted behind the same origin for `/api/*`; health endpoints live
under `/health/*`.

Caddy intentionally blocks public `/docs`, `/redoc`, and `/openapi.json`.
This Markdown file is the maintained operator/frontend inventory.

## Authentication

Most endpoints use an API bearer token in the `Authorization: Bearer <token>`
header. Login returns the token. Streamlit can persist the same token into
HttpOnly cookies through `/api/v1/auth/browser-session`.

Auth classes used below:

- `Public`: no bearer token required.
- `Bearer`: any active dashboard user.
- `Admin`: active dashboard user with `is_admin=true`.
- `Section:<name>`: bearer token plus matching dashboard section permission.
- `Page:web_search_monitor`: bearer token plus matching dashboard page
  permission.
- `MonitoringAgent`: separate monitoring-agent credential accepted by
  `require_monitoring_agent`.
- `DashboardCookie`: HttpOnly dashboard session cookie, including the
  map-image scoped cookie for iframe image/document loading.

Expected failures:

- Missing or invalid auth: `401`.
- Valid auth without permission: `403`.
- Invalid request shape, filters, or operation-specific validation: usually
  `400` or `422`.

## Health

| Method | Path | Auth | Parameters | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/health/live` | Public | None | `{status}` | Basic process liveness. Returns `ok` when FastAPI is running. |
| GET | `/health/ready` | Public | None | `{status}` | Readiness flag for accepting traffic. Returns `ready` or `503` with `unavailable`. |
| GET | `/health/scheduler` | Admin | None | `SchedulerHealthResponse` | Admin scheduler overview: running state, job/internal-step metrics, next scheduled runs. Each job includes `is_current` from the current scheduler registry; historical metrics remain available, but overall status aggregates only current metrics. |
| GET | `/health/scheduler/log` | Admin | Query: `lines` 1-2000, optional `since` datetime | `SchedulerLogResponse` | Tail or timestamp-bounded scheduler log excerpt for admin diagnostics. |
| POST | `/health/scheduler/jobs/{job_id}/run` | Admin | Path: `job_id` | `SchedulerJobRunResponse` | Triggers an approved scheduler job or internal step once in the background. |
| GET | `/health/system/runtime` | Admin | None | `SystemRuntimeHealthResponse` | Safe post-restart runtime summary: boot time, startup task, listeners, temporary ports. |
| GET | `/health/system/proxy` | Admin | None | `SystemProxyHealthResponse` | Safe Caddy/proxy routing and selected security-header status. |
| GET | `/health/system/scheduler` | Admin | None | `SystemSchedulerHealthResponse` | Safe scheduler heartbeat/job aggregate without raw logs or process command lines. Success/failure totals include current scheduler metric IDs only; unfinished-run and repeated-skip checks remain enforced for scheduled jobs. |
| GET | `/health/system/database` | Admin | None | `SystemDatabaseHealthResponse` | Safe PostgreSQL availability/read-only/schema summary without DSNs or raw data. |
| GET | `/health/system/smartfuelpass` | Admin | None | `SystemSmartFuelPassHealthResponse` | Safe SmartFuelPass sync/report-period aggregate without raw portal data or tokens. |

## Auth And Session

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/auth/users-exist` | Public | None | `UsersExistResponse` | Tells the frontend whether at least one dashboard user exists. |
| POST | `/api/v1/auth/login` | Public | Body: `LoginRequest` | `TokenResponse` | Authenticates username/password, applies throttling, returns bearer token and user profile. |
| GET | `/api/v1/auth/me` | Bearer | None | `UserProfileResponse` | Returns current user profile and permission projection. |
| POST | `/api/v1/auth/session/refresh` | Bearer | None | `TokenResponse` | Renews the active token within inactivity and absolute-session limits. |
| POST | `/api/v1/auth/browser-session` | Bearer | None | `204` | Stores bearer token in secure HttpOnly dashboard cookies for Streamlit reload and map iframe media access. |
| DELETE | `/api/v1/auth/browser-session` | Public | None | `204` | Clears dashboard session cookies and sends `Clear-Site-Data`. |
| PATCH | `/api/v1/auth/me/email` | Bearer | Body: `EmailUpdateRequest` | `UserProfileResponse` | Updates the current user's email address. |
| POST | `/api/v1/auth/me/password` | Bearer | Body: `PasswordChangeRequest` | `204` | Changes current user's password after checking the existing password and password policy. |
| POST | `/api/v1/auth/logout` | Bearer | None | `204` | Revokes the current user's token version for logout. |

## Admin

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/admin/device-options` | Admin | None | `AdminDeviceOptionsResponse` | Lists all device options used when configuring dashboard user access. |
| GET | `/api/v1/admin/users` | Admin | None | `AdminUsersResponse` | Lists dashboard users and their permission settings. |
| POST | `/api/v1/admin/users` | Admin | Body: `AdminUserCreateRequest` | `AdminUserRecord` | Creates a dashboard user and writes security audit events. |
| PATCH | `/api/v1/admin/users/{username}` | Admin | Path: `username`; body: `AdminUserUpdateRequest` | `AdminUserRecord` | Updates user profile, permissions, role, activation, and optional password; revokes sessions when needed. |
| DELETE | `/api/v1/admin/users/{username}` | Admin | Path: `username` | `204` | Deletes a dashboard user and revokes active sessions. |
| GET | `/api/v1/admin/map-layers` | Admin | None | `AdminMapLayersResponse` | Lists configurable map-layer metadata for administration. |
| POST | `/api/v1/admin/map-layers` | Admin | Body: `AdminMapLayerCreateRequest` | `AdminMapLayerRecord` | Creates a configurable map layer. |
| PATCH | `/api/v1/admin/map-layers/{layer_id}` | Admin | Path: `layer_id`; body: `AdminMapLayerUpdateRequest` | `AdminMapLayerRecord` | Updates map-layer metadata, filters, styling, labels, documents, and visibility flags. |
| DELETE | `/api/v1/admin/map-layers/{layer_id}` | Admin | Path: `layer_id` | `204` | Deletes only map-layer configuration; source data remains unchanged. |
| GET | `/api/v1/admin/monitoring-agents` | Admin | None | `AdminMonitoringAgentsResponse` | Shows safe status/evidence overview for remote and local monitoring agents, including the read-only water-consumption supervisor. Its `summary` reports active-model-only anomaly-alert checks, daily water-limit counts, reason-code counts, and recent transitions without meter readings, recipient addresses, or email bodies. Explanations describe recorded conditions and subsequent successful runs; existing `summary.recommended_action` contains reporting context, without repair or delivery instructions. Local scheduler-agent state and remote audit capture freshness use 20 minutes for the 15-minute schedule, separately from the scheduler's 300-second heartbeat limit. Remote summary includes `poll_align_quarter_hour` when supplied by audit configuration. |
| POST | `/api/v1/admin/monitoring-agents/remote-audit` | Admin | Body: `AdminMonitoringAgentAuditUpdateRequest` | `AdminMonitoringAgentAuditUpdateResponse` | Stores a sanitized remote audit-v8 object for dashboard display. Does not control the remote agent. |
| POST | `/api/v1/admin/revize` | Admin | Body: `AdminRevizeMutationRequest` | `AdminRevizeMutationResponse` | Creates a revision record and device links. |
| PATCH | `/api/v1/admin/revize/{revize_id}` | Admin | Path: `revize_id`; body: `AdminRevizeMutationRequest` | `AdminRevizeMutationResponse` | Updates a revision record and its device links. |
| POST | `/api/v1/admin/revize/{revize_id}/renew` | Admin | Path: `revize_id`; body: `AdminRevizeMutationRequest` | `AdminRevizeMutationResponse` | Creates a renewed revision and marks the source revision as replaced. |
| POST | `/api/v1/admin/devices/{meter_key}` | Admin | Path: `meter_key`; body: `AdminDeviceMutationRequest` | `204` | Creates a device record in the domain operational database selected by `meter_key`. |
| PATCH | `/api/v1/admin/devices/{meter_key}` | Admin | Path: `meter_key`; body: `AdminDeviceUpdateRequest` | `204` | Updates a device record selected by `meter_key` and primary-key value. |

## SmartFuelPass Admin Imports

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| POST | `/api/v1/admin/smartfuelpass/excel-import/preview` | Admin | Raw `.xlsx` body up to 10 MiB; optional `X-Filename` header | `SmartFuelPassExcelImportPreviewResponse` | Validates and previews administrator-supplied charging-session Excel data without applying it. |
| POST | `/api/v1/admin/smartfuelpass/excel-import/import` | Admin | Raw `.xlsx` body up to 10 MiB; optional `X-Filename` header | `SmartFuelPassExcelImportApplyResponse` | Imports validated SmartFuelPass charging-session records. |
| GET | `/api/v1/admin/smartfuelpass/interactive-import/status` | Admin | None | `SmartFuelPassInteractiveImportStatusResponse` | Returns status of the local interactive SmartFuelPass import helper. |
| POST | `/api/v1/admin/smartfuelpass/interactive-import/start` | Admin | None | `SmartFuelPassInteractiveImportStartResponse` | Starts the local interactive SmartFuelPass import helper when available and not already running. |

## Map

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/map/layers/catalog` | Bearer | Query: `map_context` = `evidence`, `revize`, `pronajem`, or `shared` | `MapLayerCatalogResponse` | Lists map layers visible to the current user in the requested context. |
| POST | `/api/v1/map/features` | Bearer | Query: `map_context`; body: `MapFeaturesRequest` | `MapLayersResponse` | Loads selected GeoJSON map layers with per-layer filters. Room features use the current `mistnost_id`, e.g. `S1_1.01`. Multiple values use `IN` and multiple filters use `AND`. |
| POST | `/api/v1/map/filter-options` | Bearer | Query: `map_context`; body: `MapFilterOptionsRequest` | `MapFilterOptionsResponse` | Returns faceted distinct values for configured filters. Layers offering `mistnost_id` use the same room codes as map features. |
| GET | `/api/v1/map/images` | DashboardCookie | Query: `layer_id`, `identifier` | `FileResponse` image | Returns a permitted device image. The server resolves the file path from trusted layer/device metadata. |
| GET | `/api/v1/map/documents` | DashboardCookie | Query: `layer_id`, `identifier`, `document_key` | `FileResponse` PDF | Returns a permitted map feature PDF. The server resolves the path from trusted layer configuration. |

## Monitoring Facade

All endpoints in this section require `MonitoringAgent` auth. They return safe
projections for the separate observer and must not expose raw secrets, process
command lines, or mutable control actions.

| Method | Path | Auth | Parameters | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/monitoring/health/live` | MonitoringAgent | None | `{status}` | Liveness for the monitoring facade. |
| GET | `/api/v1/monitoring/health/ready` | MonitoringAgent | None | `{status}` | Readiness projection for the monitoring facade. |
| GET | `/api/v1/monitoring/health/system/scheduler` | MonitoringAgent | None | `MonitoringSystemSchedulerHealthResponse` | Safe scheduler health projection. |
| GET | `/api/v1/monitoring/health/scheduler` | MonitoringAgent | None | `MonitoringSchedulerHealthResponse` | Detailed safe scheduler projection for the remote observer. The projected overall status uses current scheduler metrics; the safe projection fields are unchanged. |
| GET | `/api/v1/monitoring/health/system/runtime` | MonitoringAgent | None | `MonitoringSystemRuntimeHealthResponse` | Safe runtime projection. |
| GET | `/api/v1/monitoring/health/system/database` | MonitoringAgent | None | `MonitoringSystemDatabaseHealthResponse` | Safe database projection. |
| GET | `/api/v1/monitoring/health/system/proxy` | MonitoringAgent | None | `MonitoringSystemProxyHealthResponse` | Safe proxy projection. |
| GET | `/api/v1/monitoring/health/system/smartfuelpass` | MonitoringAgent | None | `MonitoringSystemSmartFuelPassHealthResponse` | Safe SmartFuelPass projection. |
| GET | `/api/v1/monitoring/health/local-agents/database-availability` | MonitoringAgent | None | `MonitoringDatabaseAvailabilityLocalAgentResponse` | Safe aggregate from the local database-availability agent. |
| GET | `/api/v1/monitoring/health/local-agents/scheduler-metrics` | MonitoringAgent | None | `MonitoringSchedulerMetricsLocalAgentResponse` | Safe aggregate from the local scheduler-metrics agent. Timestamp inputs use the shared Prague/UTC, heartbeat, unfinished-run and rolling 24-hour semantics. Counts are recomputed from event timestamps; count-only legacy input remains supported with an evidence gap. Agent rule thresholds and all-job scope remain independent. |

## Vodomery

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/vodomery/devices` | Section:vodomery | Query: `source` default `VSE`, `limit` 1-5000 | `VodomeryDeviceListResponse` | Lists water meters visible to the current user, optionally filtered by source (`VSE`, `SCVK`, `AREAL`). |
| GET | `/api/v1/vodomery/billing-options` | Admin | None | `VodomeryBillingOptionsResponse` | Lists billing water meters and branch options available for allocation. |
| GET | `/api/v1/vodomery/overview-metrics` | Section:vodomery | Query: `start_date`, `end_date`, `source` | `VodomeryOverviewMetricsResponse` | Water consumption overview metrics for a date range. |
| GET | `/api/v1/vodomery/measurement-series` | Section:vodomery | Query: `identifikace`, `start_date`, `end_date`, `source` | `VodomeryMeasurementSeriesResponse` | Time series for one permitted water meter, including actuals, predictions, and anomaly data. |
| GET | `/api/v1/vodomery/prediction-profiles` | Section:vodomery | Query: `identifikace`, optional `start_date`, `end_date` | `VodomeryPredictionProfilesResponse` | Prediction profile availability and profile rows for a permitted water meter. |
| GET | `/api/v1/vodomery/recent-anomalies` | Section:vodomery | Query: `start_date`, `end_date`, optional `identifikace`, `source`, `limit` | `VodomeryRecentAnomaliesResponse` | Recent water-meter anomalies/outliers in a selected period. |
| GET | `/api/v1/vodomery/open-events` | Section:vodomery | Query: `limit` | `VodomeryOpenEventsResponse` | Active water-meter events visible to the current user. |
| GET | `/api/v1/vodomery/resolved-events` | Section:vodomery | Query: `days`, `limit` | `VodomeryResolvedEventsResponse` | Recently resolved water-meter events. |
| GET | `/api/v1/vodomery/event-history` | Section:vodomery | Query: `identifikace`, `limit` | `VodomeryEventHistoryResponse` | Event history for one permitted water meter. |
| GET | `/api/v1/vodomery/device-detail` | Section:vodomery | Query: `identifikace` | `VodomeryDeviceDetailResponse` | Metadata, last measurement, and active-alarm summary for one permitted water meter. |
| GET | `/api/v1/vodomery/branch-day-overview` | Section:vodomery | Query: `target_date` | `VodomeryBranchOverviewResponse` | Daily water consumption overview by branch. Branch membership comes from `monitoring.historie_vetvi_scvk`; actual, billing, comparison, and prediction values are internally split across a 5-minute grid plus exact branch-history boundaries and returned in 15-minute chart rows under the existing `hourly_rows` / `device_hourly_rows` fields. Includes latest actual, billing, and comparison timestamps for chart alignment; incomplete SČVK billing intervals are hidden from graph fields; billing and comparison row values may be `null` when no source interval overlaps the 15-minute bucket; `SCVK_HE` also includes the safe comparison-meter fields for `L_V1`. |
| GET | `/api/v1/vodomery/billing-period` | Admin | Query: `billing_ident`, `start_date`, `end_date` | `VodomeryBillingPeriodResponse` | Allocates billing-meter consumption to subordinate meters for a period using branch history. |
| GET | `/api/v1/vodomery/outlier-reviews` | Admin | Query: `review_status`, `identifikace`, `source`, `limit` | `VodomeryOutlierReviewListResponse` | Lists water outliers waiting for or matching manual review status; rows include previous and next baseline value/date when available. |
| PATCH | `/api/v1/vodomery/outlier-reviews/{review_id}` | Admin | Path: `review_id`; body: `VodomeryOutlierReviewUpdateRequest` | `VodomeryOutlierReviewRow` | Updates water outlier review status and note. |
| GET | `/api/v1/vodomery/expected-zero` | Admin | None | `VodomeryExpectedZeroListResponse` | Lists water meters expected to have zero consumption and excluded from anomaly logic. |
| PUT | `/api/v1/vodomery/expected-zero` | Admin | Body: `VodomeryExpectedZeroUpdateRequest` | `VodomeryExpectedZeroListResponse` | Replaces the water expected-zero device list. |
| GET | `/api/v1/vodomery/alert-rules` | Admin | None | `VodomeryAlertRulesResponse` | Lists water alert rules. |
| POST | `/api/v1/vodomery/alert-rules` | Admin | Body: `VodomeryAlertRuleUpsertRequest` | `VodomeryAlertRuleRow` | Creates a water alert rule with filters, event type, severity, duration, recipient, and send action. |
| PATCH | `/api/v1/vodomery/alert-rules/{rule_id}` | Admin | Path: `rule_id`; body: `VodomeryAlertRuleUpsertRequest` | `VodomeryAlertRuleRow` | Updates a water alert rule. |
| DELETE | `/api/v1/vodomery/alert-rules/{rule_id}` | Admin | Path: `rule_id` | `204` | Deletes a water alert rule. |

## Plynomery

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/plynomery/devices` | Section:plynomery | Query: `limit` | `PlynomeryDeviceListResponse` | Lists gas meters visible to the current user. |
| GET | `/api/v1/plynomery/measurement-series` | Section:plynomery | Query: `identifikace`, `start_date`, `end_date` | `PlynomeryMeasurementSeriesResponse` | Gas-meter measurement time series for one permitted device. |
| GET | `/api/v1/plynomery/prediction-profiles` | Section:plynomery | Query: `identifikace`, optional `start_date`, `end_date` | `PlynomeryPredictionProfilesResponse` | Current active gas prediction profile or explicit unavailable state. |
| GET | `/api/v1/plynomery/prediction-series` | Section:plynomery | Query: `identifikace`, `start_date`, `end_date`, `granularity` = `hourly`, `daily`, or `monthly` | `PlynomeryPredictionSeriesResponse` | Period-valid gas prediction series from active snapshots and weather data. |
| GET | `/api/v1/plynomery/recent-anomalies` | Section:plynomery | Query: `start_date`, `end_date`, optional `identifikace`, `limit` | `PlynomeryRecentAnomaliesResponse` | Recent gas-meter anomalies for the selected period. |
| GET | `/api/v1/plynomery/open-events` | Section:plynomery | Query: `limit` | `PlynomeryOpenEventsResponse` | Active gas-meter events visible to the current user. |
| GET | `/api/v1/plynomery/resolved-events` | Section:plynomery | Query: `days`, `limit` | `PlynomeryResolvedEventsResponse` | Recently resolved gas-meter events. |
| GET | `/api/v1/plynomery/outlier-reviews` | Admin | Query: `review_status`, `identifikace`, `source`, `limit` | `PlynomeryOutlierReviewListResponse` | Lists gas outliers for manual review; rows include previous and next baseline value/date when available. |
| PATCH | `/api/v1/plynomery/outlier-reviews/{review_id}` | Admin | Path: `review_id`; body: `PlynomeryOutlierReviewUpdateRequest` | `PlynomeryOutlierReviewRow` | Updates gas outlier review status and note. |
| GET | `/api/v1/plynomery/expected-zero` | Admin | None | `PlynomeryExpectedZeroListResponse` | Lists gas meters expected to have zero consumption. |
| PUT | `/api/v1/plynomery/expected-zero` | Admin | Body: `PlynomeryExpectedZeroUpdateRequest` | `PlynomeryExpectedZeroListResponse` | Replaces the gas expected-zero list. |
| GET | `/api/v1/plynomery/alert-rules` | Admin | None | `PlynomeryAlertRulesResponse` | Lists gas alert rules. |
| POST | `/api/v1/plynomery/alert-rules` | Admin | Body: `PlynomeryAlertRuleUpsertRequest` | `PlynomeryAlertRuleRow` | Creates a gas alert rule. |
| PATCH | `/api/v1/plynomery/alert-rules/{rule_id}` | Admin | Path: `rule_id`; body: `PlynomeryAlertRuleUpsertRequest` | `PlynomeryAlertRuleRow` | Updates a gas alert rule. |
| DELETE | `/api/v1/plynomery/alert-rules/{rule_id}` | Admin | Path: `rule_id` | `204` | Deletes a gas alert rule. |

## Kalorimetry

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/kalorimetry/measurement-series` | Section:kalorimetry | Query: `identifikace`, `start_date`, `end_date` | `KalorimetryMeasurementSeriesResponse` | Heat-meter measurement time series for one permitted device. |
| GET | `/api/v1/kalorimetry/prediction-profiles` | Section:kalorimetry | Query: `identifikace`, optional `start_date`, `end_date` | `KalorimetryPredictionProfilesResponse` | Period-valid heat prediction profile availability and profile rows. |
| GET | `/api/v1/kalorimetry/prediction-series` | Section:kalorimetry | Query: `identifikace`, `start_date`, `end_date`, `granularity` = `hourly`, `daily`, or `monthly` | `KalorimetryPredictionSeriesResponse` | Period-valid heat prediction series. |
| GET | `/api/v1/kalorimetry/devices` | Admin | Query: `limit` | `KalorimetryDeviceListResponse` | Lists heat meters for admin outlier-review workflows. |
| GET | `/api/v1/kalorimetry/outlier-reviews` | Admin | Query: `review_status`, `identifikace`, `source`, `limit` | `KalorimetryOutlierReviewListResponse` | Lists heat-meter outliers for manual review; rows include previous and next baseline value/date when available. |
| PATCH | `/api/v1/kalorimetry/outlier-reviews/{review_id}` | Admin | Path: `review_id`; body: `KalorimetryOutlierReviewUpdateRequest` | `KalorimetryOutlierReviewRow` | Updates heat-meter outlier review status and note. |

## Manometry

| Method | Path | Auth | Parameters | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/manometry/devices` | Section:manometry | Query: `limit` | `ManometryDeviceListResponse` | Lists pressure sensors visible to the current user. |
| GET | `/api/v1/manometry/measurement-series` | Section:manometry | Query: `identifikace`, `start_date`, `end_date` | `ManometryMeasurementSeriesResponse` | Pressure measurement time series for one permitted sensor. |
| GET | `/api/v1/manometry/device-detail` | Section:manometry | Query: `identifikace` | `ManometryDeviceDetailResponse` | Metadata and aggregate statistics for one permitted pressure sensor. |

## Prediction

| Method | Path | Auth | Parameters | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/prediction/performance` | Admin | None | `PredictionPerformanceResponse` | Admin-only summary of candidate models and selected models across supported media. |

## Web Search

| Method | Path | Auth | Parameters / Body | Response | Description |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/web-search/monitors` | Page:web_search_monitor | None | `WebSearchMonitorsResponse` | Lists configured web-search monitors. |
| POST | `/api/v1/web-search/preview` | Page:web_search_monitor | Body: `WebSearchPreviewRequest` | `WebSearchPreviewResponse` | Runs a preview search for expressions on a URL without creating a monitor. |
| GET | `/api/v1/web-search/results` | Page:web_search_monitor | Query: `limit` | `WebSearchResultsResponse` | Lists stored web-search result history. |
| POST | `/api/v1/web-search/monitors` | Page:web_search_monitor | Body: `WebSearchMonitorUpsertRequest` | `WebSearchMonitorUpsertResponse` | Creates or upserts a web-search monitor with URL, email, and expressions. |
| PATCH | `/api/v1/web-search/monitors/{monitor_id}` | Page:web_search_monitor | Path: `monitor_id`; body: `WebSearchMonitorUpsertRequest` | `WebSearchMonitorRecord` | Updates an existing web-search monitor. |
| DELETE | `/api/v1/web-search/monitors/{monitor_id}` | Page:web_search_monitor | Path: `monitor_id` | `204` | Deletes a web-search monitor and its result history. |

## Frontend Integration Notes

- Prefer bearer-token API calls from trusted application code. Browser-only
  frontend code should not receive map media cookies directly; `/api/v1/map`
  image and document endpoints are already designed for HttpOnly cookies.
- Device-scoped measurement/detail routes still perform per-device checks in
  the service layer before database access.
- Admin mutation routes write audit events where security-sensitive user
  actions are involved.
- SmartFuelPass Excel import uses raw request body upload rather than
  multipart form data.
- Endpoint response shapes are Pydantic models in `services/api/schemas/`.
