# Backlog

Purpose: future work that is known and intentionally deferred until there is
time, explicit approval, or a concrete operational reason to pick it up.

This file is a single operator-facing index. Detailed designs and durable
decisions remain in the linked plans, decisions, security checklist, and
session notes.

## Kontrola formulářů v desktopovém projektu QGIS

- 2026-11-27. Po [nasazení kódů místností](../plans/database/MISTNOST_ID_PREZNACENI_2026-11-27.md)
  zbývá ověřit lokální výrazy a filtry v používaném souboru projektu QGIS.

## EVIDENCE-TYPES-20261020 - Review repeated column names and types

- Status: manufacturing serials in rapid doors, sectional gates, VZT and
  lifts changed to `varchar`; none remains numeric in ordinary evidence tables.
- Source: `../plans/database/EVIDENCE_COLUMN_TYPE_HARMONIZATION_2026-10-20.md`.
- Next step: decide whether to unify the remaining `varchar` length limits
  for `výrobní_číslo`, with a separate dependency and data review for each
  affected table. Review the other 17 repeated names by meaning; their
  catalog differences are not all proven defects.

## DB-INTEGRITY-AGENT - Monitor catalog drift against the database inventory

- Status: future design; no agent is implemented or running. See DEC-227.
- Baseline: `../inventories/database.md`, a dated map of PostgreSQL and MSSQL
  objects. Compare it with fresh read-only catalog observations after defining
  approved changes and accepted exceptions explicitly.
- Next step: specify which structural and data-integrity checks to run, how to
  version/approve baseline updates, and how to report drift without changing
  either database. Include the known MSSQL key exceptions and restore-proof
  gap in the design.

## MSSQL-RECID-KEY-20261020 - Consider physical keys for measurement identities

- Status: accepted source-integrity exceptions in DEC-220; no live MSSQL
  change is approved or scheduled.
- `dbo.Mereni_vodomery.recid` and `dbo.Mereni_Kalorimetr.recid` are ORM mapper
  identities and currently distinct, but MSSQL does not enforce PK/UNIQUE.
- Next step: review source ownership, backup and rollback, writer behavior,
  index build cost and maintenance window before proposing physical keys.
  Re-run `../../scripts/database/check_mssql_measurement_identity.py` first.

## QGIS-WEB-CREDENTIALS-20261014 - Remove embedded PHP DB credentials

- Status: identified during qgis schema retirement; separate reviewed work.
- Historical `moduly/apps/qgis_web` contains DB credentials in tracked PHP
  and JSON configuration. The local Caddy route does not serve this PHP app,
  but a deployment elsewhere has not been established or excluded.
- Next safe step: establish whether the PHP app and its DB account are used,
  then rotate the credential and remove secrets from tracked files without
  breaking any live deployment. Do not print the current values.

## VOD-BRANCH-DB-001 - Move SCVK branch history from Python to PostgreSQL

- 2026-12-29: [Two history layers](../plans/vodomery/VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md).
  Retain every valve intervention for diagnostics. Derive billing intervals
  only for confirmed meter assignment changes after each completed operation.

- 2026-12-28: [Revised GIS and meter role plan](../plans/vodomery/VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md).
  History capture remains deferred. Verify the B fire and service connections
  and replay the December valve changes before enabling automatic history.
  Separate meter role from parent and inclusion in totals.

- 2026-11-13: Defer the broader topology and aggregation redesign. Extend the
  existing branch-history work to distinguish time-valid branch membership,
  upstream/downstream meter relationships and inclusion in branch totals.
  See `../plans/vodomery/VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md`.
  A_V1 is currently counted for building A; A_V2/A_V3 are downstream and
  are excluded from the current total. Review all readers and the history
  backfill before changing schema or adding such rows. B1_V1 has no branch;
  SCVK_S1 is a separate supply. Historical effective dates remain unconfirmed.
  The water alert agent continues with existing membership and explicitly
  reports unmapped meters until this separate work is undertaken.
- Source plan:
  `../plans/vodomery/VODOMERY_BRANCH_HISTORY_DB_PLAN.md`
- Related code:
  `../../moduly/mereni/vodomery/SCVK/historie_vetve.py`
- Status: future planned work.
- Intent: replace the hand-maintained Python interval lists in
  `historie_vetve.py` with an auditable PostgreSQL source of truth in
  `monitoring`.
- Expected shape: link derived intervals to valve operations. Record physical
  and database insertion times separately. Keep only the current GIS network.
  Preserve existing `monitoring.historie_vetvi_scvk` totals and
  historical boundaries through a shared lookup service.
- Initial consumers to review: `Přehled větve`, daily/weekly/monthly branch
  reports, scheduler prediction-limit alerts, and any branch allocation or
  billing summary code.
- Safety notes: preserve interval boundaries exactly, build parity checks
  against `ziskej_vetev_*`, and do not switch billing calculations until a
  separate before/after comparison and billing redesign are reviewed.
- Next safe step: define initial valve positions and QGIS event entry,
  then replay the 2026-12-29 interventions at 11:30 and 11:40 separately.

## METER-REPLACEMENT-001 - Authoritative meter replacement table

- Source plan: `../plans/mereni/METER_IDENTITY_AND_REPLACEMENT_PLAN.md`.
- Source note: `../history/SESSION_NOTES.md`, entry from 2026-09-22.
- Status: design/dependency audit started on 2026-10-06; see `ACTIVE.md`.
  The `node_id` fields/forms exist, but audit found incomplete place data.
  User confirmed this incompleteness is an intentional transitional state.
- Audit: `../plans/mereni/METER_IDENTITY_AUDIT_2026-10-06.md`.
- Intent: introduce `monitoring.vymeny_meridel` as the authoritative
  confirmation source for real meter replacements.
- Expected behavior: a zero or negative cumulative reading must not by itself
  be treated as a reset unless backed by a replacement record.
- Recorded replacement workflow: the replaced meter gets `node_id=NULL`, note
  `platnost do dd.mm.yyyy`, and identifikace suffix ` - do dd.mm.yyyy`; the
  new meter receives the replaced meter's `node_id` and note
  `výměna dd.mm.yyyy`.
- Safety notes: existing `expected_zero` tables remain expected-zero lists,
  not replacement audit evidence.
- Design direction agreed on 2026-10-06: one shared replacement table for
  water, gas, electricity, and heat meters, with gradual migration from
  mutable `identifikace` PKs to stable `meridlo_id` identities.
- Next safe step: resolve audited registry/schema differences, historical
  serial identity and place mappings; evaluate existing unique MSSQL `fid`
  before finalizing the stable identity/schema design.

## DB-RETENTION-001 - Measurement database maintenance and long-term retention

- Source note: operator request from 2026-09-24.
- Status: future planned work; retention policy not yet specified completely.
- Intent: reduce long-term database growth from 15-minute measurements stored
  for every metering point.
- Problem: detailed 15-minute data are operationally useful only for a limited
  time. Without retention, PostgreSQL and MSSQL measurement tables will keep
  accumulating high-volume history that is no longer needed at full
  resolution.
- Initial policy direction: after two years, keep only midnight readings for
  old measurement history so daily consumption remains reconstructable, while
  full 15-minute detail is no longer retained.
- Calendar-year maintenance rule: run maintenance at the beginning of each
  calendar year. Example: in January 2027, clean data for calendar year 2024;
  years 2025 and 2026 stay in full detail.
- Open design question: decide how to identify and preserve the correct
  midnight reading for each source and metering point, including timezone,
  missing-midnight, duplicate, reset/replacement, and source-cadence cases.
- Scope to inventory: vodomery, plynomery, elektromery, kalorimetry,
  manometry, SmartFuelPass, prediction snapshots, anomaly scores, event
  states, outlier-review evidence, scheduler metrics, and any reports that
  require historical detail.
- Safety notes: do not delete or downsample historical data until every
  dashboard, report, billing, anomaly, prediction-backfill, audit, and legal
  retention dependency is inventoried. Retention should be dry-run first,
  aggregate-only, reversible where practical, and backed by exact before/after
  counts.
- Table-by-table decision rule: when implementation starts, review each DB
  table individually and decide explicitly whether maintenance applies to it
  or whether it must be retained unchanged.
- Next safe step: create a retention inventory listing each large measurement
  table, current row counts/date ranges, consumers, minimum required
  granularity by age, and proposed archive/downsample/delete action.

## PRED-PIPE-001 - Continue shared prediction architecture where useful

- Source plan: `../plans/prediction/PREDICTION_PIPELINE_PLAN.md`
- Status: long-term architecture direction.
- Intent: keep the shared prediction core usable across water, gas, heat, and
  electricity, including candidate model plugins, period-valid selected-model
  snapshots, and media-specific adapters.
- Current note: vodomery, plynomery, and kalorimetry have major implemented
  pieces; elektromery remain the notable future medium with monthly
  next-month forecast periods and tariff/calendar semantics.
- Safety notes: preserve medium-specific import, time, expected-zero,
  outlier, reset, and reporting behavior. Do not infer production behavior
  from another medium without a reviewed adapter contract.
- Next safe step: when a concrete medium or model is requested, open a scoped
  implementation item tied to the shared contracts and existing tests.

## KAL-WEATHER-001 - Weather forecast horizon and retention contract

- Source plan:
  `../plans/kalorimetry/KALORIMETRY_PREDICTION_PIPELINE_PLAN.md`
- Status: required follow-up before weather-aware kalorimetry activation can
  be broadened.
- Intent: ensure weather synchronization downloads and retains a forecast long
  enough to cover every timestamp required by weather-dependent prediction
  models.
- Safety notes: partial forecast coverage must keep affected predictions
  explicitly unavailable. Do not fill missing future weather with zero,
  training means, stale forecasts, or another implicit fallback.
- Next safe step: review provider horizon, scheduler timing, timezone
  conversion, delayed sync behavior, and retention before changing model
  availability.

## PLY-REPORT-PRED-001 - Future prediction-bearing gas reports

- Source plan:
  `../plans/plynomery/PLYNOMERY_PREDICTION_PIPELINE_PLAN.md`
- Status: future conditional work.
- Intent: if a future plynomery report should include predictions, first add
  an intentional consumer inventory and contract update.
- Current boundary: the `Fakturacni odecty` billing PDF is manual,
  actual/billing-only, and does not require prediction conversion.
- Safety notes: do not add report recipients, scheduled delivery, or
  prediction-bearing output without explicit review.
- Next safe step: inventory the proposed report path and decide whether it is
  prediction-bearing, actual-only, anomaly/event, model-rebuild, or device
  inventory output.

## MON-OPEN-GATES-001 - Monitoring agent promotion gates

- Source index: `ACTIVE.md`, `OPS-002 - Independent scheduler monitoring
  agent`
- Status: open gates; not authorized by existing test-mode work.
- Deferred gates: credential rotation, independent observation of the
  supervision center, reporting review UI, real interpretation-provider
  execution, production delivery channels, and any legacy-alert replacement.
- Current boundary: controlled test-recipient delivery exists; production
  delivery, remediation, provider execution, process control, alert
  suppression, and legacy-alert replacement remain unauthorized.
- Next safe step: pick one gate, define the exact evidence, rollback boundary,
  recipient/credential boundary where relevant, and approval criteria before
  implementing.

## SEC-INTEGRITY-001 - Production code-integrity baseline and scheduled scan

- Source checklist: `../security/DASHBOARD_SECURITY_CHECKLIST.md`
- Status: future hardening item.
- Intent: create the approved production code-integrity baseline after the
  current code state is reviewed and committed or explicitly approved, then
  register and run the scheduled scan.
- Safety notes: do not baseline a dirty or unreviewed state silently. Reports
  must stay redacted and must not print secrets or raw scanner matches.
- Next safe step: review/approve the exact tracked code state, create the
  baseline, then activate the scheduled scan.

## SEC-DEPS-001 - Hash-pinned dependency files

- Source checklist: `../security/DASHBOARD_SECURITY_CHECKLIST.md`
- Status: optional later hardening.
- Intent: consider hash-pinned dependency files for stronger supply-chain
  reproducibility.
- Safety notes: preserve the production exact-lock invariant and keep security
  tooling outside `.venv-production`.
- Next safe step: decide whether the operational value justifies the migration
  cost, then design it separately from normal feature work.

## SFP-ACCESS-001 - Supported SmartFuelPass portal access path

- Source plan:
  `../plans/smartfuelpass/SMARTFUELPASS_INTERACTIVE_LOGIN_PLAN.md`
- Status: paused; superseded operationally by manual `.xlsx` import.
- Intent: if portal integration is ever reopened, use a supported access path
  such as official API, supported export, or explicit allowlisting.
- Current boundary: do not retry, bypass Cloudflare, use a different network
  identity to evade restrictions, or persist a portal session.
- Next safe step: confirm supported options with the SmartFuelPass portal
  operator and prepare a new controlled verification plan only if an approved
  path exists.

## DASH-FRONTEND-001 - `frontend_next` migration/prototype area

- Source decision: `../decisions/DECISIONS.md`, DEC-003.
- Status: experimental future area, not active production.
- Intent: `frontend_next/` may be developed further in the future, but the
  active dashboard remains Streamlit.
- Safety notes: do not infer current production dashboard behavior from
  `frontend_next/`, and do not spend verification effort there unless a task
  explicitly touches it.
- Next safe step: if this area is revived, document the migration decision,
  target parity with Streamlit, and rollout/verification plan.
