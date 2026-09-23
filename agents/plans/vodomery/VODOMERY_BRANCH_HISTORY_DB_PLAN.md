# Vodomery branch history DB plan

Date: 2026-09-17

Purpose: future plan for replacing the hand-maintained water branch membership
history in `moduly/mereni/vodomery/SCVK/historie_vetve.py` with an auditable
PostgreSQL source of truth in schema `monitoring`.

## Current state

- Water branch membership is currently stored in Python lists and interval
  tuples in `historie_vetve.py`.
- Dashboard branch overview, reports, scheduler prediction alerts, and billing
  logic consume those resolver functions indirectly through service/report
  code.
- The future operational source for automatic changes is PostgreSQL table
  `vodovodni_uzly`, where rows with `typ = 'vodoměr'` must have a non-null
  source branch in column `větev`.

## Target state

- PostgreSQL stores branch membership history in schema `monitoring`.
- Historical intervals migrated from `historie_vetve.py` are preserved exactly.
- Changes to `vodovodni_uzly.větev` for rows with `typ = 'vodoměr'` append a
  new branch-history interval automatically.
- Application consumers read branch membership from the database through one
  shared service layer.
- `historie_vetve.py` is retired or kept only as historical migration evidence
  after all consumers are switched.

## Proposed implementation phases

### Phase 1 - Create the monitoring table

Create a new PostgreSQL table in schema `monitoring`, for example
`monitoring.vodomery_branch_membership_history`.

Candidate columns:

- `id` primary key
- `branch_key` or `billing_ident`, such as `SCVK_HE`, `SCVK_DV`, `SCVK_DP`,
  `SCVK_GR`
- `identifikace`, the water meter identifier
- `valid_from`, timestamp without time zone in Europe/Prague operational time
- `valid_to`, nullable timestamp without time zone; null means currently open
- `source`, for example `historie_vetve_migration`, `vodovodni_uzly_trigger`,
  `operator_correction`
- `source_table`
- `source_row_id` or another stable identifier from `vodovodni_uzly`, if
  available
- `created_at`
- `created_by`
- optional `note`

Important constraints and indexes:

- Prevent overlapping intervals for the same `(branch_key, identifikace)`.
- Make current lookups fast by indexing `branch_key`, `identifikace`,
  `valid_from`, and `valid_to`.
- Consider whether one vodomer may belong to multiple branch groups at the same
  timestamp. If not, enforce no overlapping intervals by `identifikace` across
  all branches. If yes, enforce overlap only inside the same branch.
- Add a check that `valid_to IS NULL OR valid_to > valid_from`.

Deliverables:

- SQL migration script under `scripts/`.
- DB init integration if this table should be maintained by application
  startup checks.
- Tests for DDL expectations where practical.

### Phase 2 - One-time migration from `historie_vetve.py`

Build a one-time migration script that imports the existing interval lists from
`historie_vetve.py` and writes them into the new PostgreSQL table.

Rules:

- Preserve interval boundaries exactly.
- Preserve branch identity exactly:
  - HECHT / `SCVK_HE` from `INTERVALY_vetev_L`
  - DOKTOR voda / `SCVK_DV` from `INTERVALY_vetev_dok_voda`
  - DOKTOR požární voda / `SCVK_DP` from `INTERVALY_vetev_dok_poz_voda`
  - GROBÁR / `SCVK_GR` from `INTERVALY_vetev_grobar`
- Use deterministic idempotency so the migration can be safely dry-run and
  re-run in a reviewed environment.
- Produce an operator summary comparing row counts, interval counts, earliest
  and latest validity, and distinct water-meter identifiers per branch.

Validation:

- For selected timestamps, DB lookup must return the same membership as
  `ziskej_vetev_*`.
- Full parity test should compare every historical interval boundary plus
  representative midpoint timestamps.
- No production consumer should switch to DB reads until this parity check
  passes.

### Phase 3 - Trigger-driven change capture from `vodovodni_uzly`

Add PostgreSQL trigger logic on `vodovodni_uzly` for rows where
`typ = 'vodoměr'`.

Rules:

- For `typ = 'vodoměr'`, `větev` must not be null.
- On insert of a vodomer node, create an open membership interval if no current
  interval already matches.
- On update where `větev` changes:
  - close the previous current interval at the effective timestamp
  - insert a new open interval for the new branch
- If `typ` changes from non-vodomer to `vodoměr`, require non-null `větev` and
  open membership.
- If `typ` changes from `vodoměr` to another type, decide before
  implementation whether to close membership automatically or reject the change.

Open design questions before implementation:

- What is the exact primary/stable key in `vodovodni_uzly` that maps to
  `identifikace` in water-meter measurement tables?
- Is column `větev` already using the same branch identifiers as
  `SCVK_HE`, `SCVK_DV`, `SCVK_DP`, `SCVK_GR`, or does it need a mapping table?
- Should the effective time be `now()` at DB update time, an operator-supplied
  timestamp, or another domain timestamp?
- Can a water meter ever be intentionally assigned to more than one branch at
  the same time?
- Should automatic trigger writes be final immediately, or should they first
  create pending change events for review?

Preferred safety pattern:

- Use a simple DB trigger for validation and append-only history maintenance.
- Keep complicated correction/backfill logic in explicit operator scripts.
- Do not generate or edit Python source files from the trigger.

### Phase 4 - Switch application consumers to DB-backed branch history

Create one shared Python service for branch-history lookup. It should expose the
same behavior that consumers currently get from `ziskej_vetev_*`, but backed by
PostgreSQL.

Initial consumers to migrate:

- Dashboard page `Přehled Větve`
- Daily/weekly/monthly branch reports
- Scheduler prediction limit alert
- Any branch allocation or billing summary code that reads the same historical
  membership

Billing/fakturace note:

- Billing should be treated as a separate detailed subproject after the branch
  history source is stable.
- The billing page is expected to need a broader redesign, so do not fold that
  redesign into the first DB-history switch.
- Before switching billing calculations, produce exact before/after comparison
  reports for historical billing periods.

Compatibility strategy:

- Keep `historie_vetve.py` available during migration as a fallback and parity
  oracle.
- Add a feature flag or narrowly scoped runtime option only if needed for a
  controlled cutover.
- Remove fallback only after dashboard, reports, scheduler, and billing
  comparisons are reviewed.

## Suggested acceptance checklist

- New monitoring table exists and passes constraints.
- Migrated DB history matches `historie_vetve.py` for all current branch
  intervals.
- Trigger rejects `typ = 'vodoměr'` rows with null branch.
- Trigger creates and closes membership intervals correctly on branch changes.
- Dashboard branch overview matches previous output for reviewed historical
  dates.
- Daily/weekly/monthly branch reports match previous output for reviewed
  periods.
- Scheduler prediction-limit alert uses the DB-backed branch lookup and keeps
  its one-alert-per-branch-per-day suppression behavior.
- Billing behavior is not switched until separate comparison and redesign work
  is approved.

## Risks

- Bad mapping between `vodovodni_uzly` and measurement `identifikace` could
  silently change branch totals.
- Interval boundary semantics must remain exact; off-by-one-second changes can
  affect historical totals.
- Trigger automation can make unintended operator edits immediately effective,
  so audit and rollback paths must be designed before activation.
- Existing reports may rely on Python resolver behavior in subtle ways. Parity
  tests should be built before consumer cutover.

