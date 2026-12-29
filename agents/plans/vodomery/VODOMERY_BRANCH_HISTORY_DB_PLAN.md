# Vodomery branch history DB plan

Date: 2026-09-17

Purpose: future plan for replacing the hand-maintained water branch membership
history in `moduly/mereni/vodomery/SCVK/historie_vetve.py` with an auditable
PostgreSQL source of truth in schema `monitoring`.

## Two history layers — 2026-12-29

The [revised design and regression cases](VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md)
supersede the original row-trigger proposal and its acceptance criteria.
Keep an independent valve event log for leak and reading investigations,
including physical interventions without a GIS flag change. Derive billing
membership intervals only from confirmed changes after a complete operation.
Test both a zero-change event (97) and a grouped transfer (390 and 63).
The [SQLAlchemy proposal](VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md#návrh-sqlalchemy-20-pro-budoucí-implementaci-2026-12-29)
separates physical event time, effective time and database insertion time.
Network topology history is out of scope. Automatic writes and billing
cutover remain deferred.

## Deferred topology and aggregation work — 2026-11-13

The user deferred the broader change to a dedicated future effort. Its scope
includes time-valid upstream/downstream meter relationships, branch membership,
and an independent inclusion-in-total rule. The present report already avoids
double counting A_V1 and its downstream meters by including only A_V1. Preserve
that behavior. Review the present database-backed consumers and refresh process
before selecting a schema or changing data. Detailed context and open questions:
`VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md`. The water alert agent continues
with current branch history and reports unresolved membership explicitly.

## Implementation state on 2026-09-30

The first database foundation now exists, but production consumers still read
`historie_vetve.py`.

Current operating mode:

- `historie_vetve.py` remains the manually maintained source of truth for now.
- After each reviewed change in `historie_vetve.py`, refresh
  `monitoring.historie_vetvi_scvk` from that file with
  `scripts/backfill_historie_vetvi_scvk.py`.
- Do not activate trigger-based writes from `evidence.vodovodni_uzly` until
  the open mapping/data-readiness items below are resolved and reviewed.
- In this interim mode, the database table is an auditable projection of the
  Python history, not yet the primary authoring surface.

Created PostgreSQL table:

- `monitoring.historie_vetvi_scvk`

Created repeatable repository scripts:

- `scripts/postgres_historie_vetvi_scvk.sql`
- `scripts/backfill_historie_vetvi_scvk.py`

The table was backfilled from the current local `historie_vetve.py`, including
the 2026-09-30 HECHT and DOKTOR pozarni voda changes that split the latest
open intervals at `2026-09-30 07:40:00`.

Backfill result:

- total rows: `462`
- branch counts:
  - `SCVK_HE`: `159`
  - `SCVK_DV`: `13`
  - `SCVK_DP`: `253`
  - `SCVK_GR`: `37`
- open/current rows represented by `valid_to_exclusive IS NULL`: `39`
- earliest `valid_from`: `2025-04-01 00:00:00`
- original Python sentinel retained in `source_valid_to_inclusive`:
  `2099-12-31 23:59:59`

Validation on 2026-09-30:

- DB lookup was compared with the existing `ziskej_vetev_*` resolvers at
  interval starts, inclusive ends, exclusive successor seconds, and midpoints.
- Historical parity through the Python sentinel boundary checked `99` probe
  times with `0` mismatches.
- The only intentional semantic difference is after
  `2099-12-31 23:59:59`: the database treats current rows as open
  (`valid_to_exclusive IS NULL`) so future trigger-maintained records can keep
  the same representation.

Current `evidence.vodovodni_uzly` inspection on 2026-09-30:

- table rows: `306`
- type counts:
  - `soupe`: `147`
  - `spoj`: `87`
  - `vodomer`: `64`
  - `zdroj`: `6`
  - `redukcni ventil`: `2`
- `typ='vodomer'` branch counts:
  - `SCVK_B1`: `1`
  - `SCVK_DP`: `3`
  - `SCVK_DV`: `5`
  - `SCVK_GR`: `2`
  - `SCVK_HE`: `5`
  - `NULL`: `48`

Important current limitation:

- `evidence.vodovodni_uzly` does not expose an explicit `identifikace` column.
  The stable row keys are `fid` and `node_id`; the meter identifier currently
  appears only as text in `popis` for many rows. Do not implement the trigger
  until the mapping from a `vodovodni_uzly` row to measurement
  `identifikace` is made deterministic, preferably by adding or otherwise
  guaranteeing an explicit meter identifier field.
- Most `typ='vodomer'` rows still have `vÄ›tev IS NULL`, so trigger activation
  also depends on a reviewed data-cleanup or operator workflow that fills
  branch values intentionally.

Future trigger note:

- The future trigger must maintain `monitoring.historie_vetvi_scvk` from
  `evidence.vodovodni_uzly.vÄ›tev` changes.
- The same trigger workflow must also synchronize the immediate current branch
  value into the MSSQL-backed `dbo.Zarizeni_vodomery.vetev` column so the
  operational device list has current branch data as well as historical
  PostgreSQL evidence.
- PostgreSQL cannot write through the application's SQLAlchemy/pyodbc session
  from a plain database trigger. Before implementing this part, confirm the
  actual database-side mechanism, such as a reviewed PostgreSQL foreign table
  over ODBC/FDW that maps to MSSQL `dbo.Zarizeni_vodomery`, or move the MSSQL
  synchronization into an application/operator workflow that uses the existing
  ODBC connection explicitly.
- The MSSQL synchronization is current-state only. Historical intervals remain
  authoritative in `monitoring.historie_vetvi_scvk`.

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

Create a new PostgreSQL table in schema `monitoring`.

Implemented table name:

- `monitoring.historie_vetvi_scvk`

Candidate columns:

- `id` primary key
- `branch_key`, such as `SCVK_HE`, `SCVK_DV`, `SCVK_DP`, `SCVK_GR`
- `branch_title`, stable display title for the branch
- `identifikace`, the water meter identifier
- `valid_from`, timestamp without time zone in Europe/Prague operational time
- `valid_to_exclusive`, nullable timestamp without time zone; null means
  currently open
- `source_valid_to_inclusive`, the original inclusive Python end timestamp
  retained for migration audit
- `position`, preserving the order from the Python membership list
- `source`, for example `historie_vetve_migration`, `vodovodni_uzly_trigger`,
  `operator_correction`
- `source_table`
- `source_row_id` or `source_node_id`, stable identifiers from
  `vodovodni_uzly`, if available
- `source_interval_index`
- `source_fingerprint`, deterministic idempotency key
- `created_at`
- `created_by`
- optional `note`

Important constraints and indexes:

- Before trigger activation, decide whether to add a stronger database-level
  exclusion constraint to prevent overlapping intervals for the same
  `(branch_key, identifikace)`. The current created table has deterministic
  source fingerprints, validity checks, and lookup indexes, but no GiST
  exclusion constraint yet.
- Make current lookups fast by indexing `branch_key`, `identifikace`,
  `valid_from`, and `valid_to_exclusive`.
- Consider whether one vodomer may belong to multiple branch groups at the same
  timestamp. If not, enforce no overlapping intervals by `identifikace` across
  all branches. If yes, enforce overlap only inside the same branch.
- Add a check that
  `valid_to_exclusive IS NULL OR valid_to_exclusive > valid_from`.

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

**2026-12-28 revision.** The original row-level proposal below is historical.
Use the [revised topology plan](VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md)
for valve operations, meter roles and the December regression cases.
Compare final assignments after the existing network recomputation completes.
Its intermediate resets must never create membership intervals.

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
- Valve interventions remain traceable even when membership is unchanged.
- Only confirmed assignment changes create intervals linked to the operation.
  Ambiguous results are flagged for review without overwriting history.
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
