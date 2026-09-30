# Elektromery VT/NT enriched pipeline plan

Date: 2026-09-30

Status: Core enriched SOFTLINK pipeline implemented and backfilled on
2026-09-30. Dashboard detail and report total fallback were added in the
follow-up step. TS report migration, explicit VT/NT report sections, and VT/NT
prediction remain intentional follow-up decisions.

## Goal

Change the electricity measurement pipeline so
`monitoring."Mereni_elektromery_vse"` preserves the tariff structure available
in MSSQL `dbo.Mereni_elektromery`: VT, NT, and TOTAL cumulative readings plus
their derived consumption deltas.

The first implementation phase must keep existing consumers working by
preserving the current compatibility columns:

- `objem` remains the total cumulative reading alias.
- `delta` remains the total consumption alias.

The enriched target columns are:

- `vt`
- `nt`
- `total`
- `delta_vt`
- `delta_nt`
- `delta_total`

## Current State

The scheduler function `SOFTLINK_save_to_database_all()` runs inside
`daily_job` after `meteo_sync`. It fetches SOFTLINK measurements, stores them
into MSSQL `dbo.Mereni_elektromery`, and then imports new MSSQL rows into
PostgreSQL `monitoring."Mereni_elektromery_vse"`.

The MSSQL source table contains tariff-aware readings:

- `vt`
- `nt`
- `total`

The PostgreSQL monitoring table currently stores only:

- `objem`, currently populated from `total`
- `delta`, currently derived from total-state differences

Some dashboard/report code already expects tariff concepts such as
`spotreba_vt` and `spotreba_nt`, but the unified PostgreSQL table does not
currently provide the tariff readings needed to calculate them from SOFTLINK
data.

Binary `.ts` imports are different: they are delta-only sources and do not
provide a VT/NT split.

## Implementation Status as of 2026-09-30

Completed:

- Read-only production inventory.
- Nullable PostgreSQL enriched columns and SQLAlchemy model fields.
- SOFTLINK import from MSSQL with `vt`, `nt`, `total`, `delta_vt`,
  `delta_nt`, and `delta_total`.
- Reset and gap handling that keeps unsafe tariff deltas `NULL`.
- Binary import compatibility with delta-only rows.
- Controlled historical SOFTLINK backfill by `source_recid`; 32,479 rows were
  updated, with no missing MSSQL source rows and no missing MSSQL totals.
- Scheduler/manual-run support for full SOFTLINK import, PostgreSQL-only
  SOFTLINK import, and dry-run VT/NT backfill inspection.
- Dashboard detail reads enriched PostgreSQL tariff columns.
- Electromery report SQL prefers `delta_total` and falls back to `delta`.

Intentionally unchanged for this phase:

- TS1/TS2/TS3 branch reports still read MSSQL.
- OTE/PDF reports still summarize total consumption and do not add dedicated
  VT/NT sections.
- Prediction continues to consume total consumption only.

## Implementation Steps

### 1. Read-only production inventory

Confirm the real PostgreSQL state before any migration:

- table columns and types for `monitoring."Mereni_elektromery_vse"`
- indexes and unique constraints
- source distribution by `zdroj`
- row counts for `SOFTLINK` and `BINARY_%`
- whether `objem` for `SOFTLINK` matches MSSQL `total`
- whether `delta` for `SOFTLINK` matches differences in `total`
- whether binary sources are only delta sources without tariff data

Expected result: a concrete migration/backfill scope with no writes performed.

### 2. Add nullable enriched columns

Prepare a PostgreSQL migration script under `scripts/` that adds, idempotently:

- `vt DOUBLE PRECISION`
- `nt DOUBLE PRECISION`
- `total DOUBLE PRECISION`
- `delta_vt DOUBLE PRECISION`
- `delta_nt DOUBLE PRECISION`
- `delta_total DOUBLE PRECISION`

The migration should also backfill compatibility values:

- `total = objem` where `total IS NULL`
- `delta_total = delta` where `delta_total IS NULL`

The migration must not remove or rename `objem` or `delta`.

### 3. Update the SQLAlchemy model

Extend `moduly/mereni/elektromery/database/models.py` model
`Mereni_elektromery` with the six enriched nullable columns.

Keep existing identity constraints unchanged in the first phase:

- `identifikace`, `date`, `zdroj`
- `source_recid`, `zdroj`

### 4. Update SOFTLINK import from MSSQL

Update `moduly/mereni/elektromery/database/elektromery_db_vse.py` so
`fetch_from_ms_softlink()` reads:

- `vt`
- `nt`
- `total`

The import should write:

- `vt`, `nt`, `total`
- `delta_vt`, `delta_nt`, `delta_total`
- `objem = total`
- `delta = delta_total`

Rows with missing tariff values must still be accepted when a safe total value
exists. Missing VT/NT should produce `NULL` tariff deltas rather than invented
values.

### 5. Update reset and gap handling

For SOFTLINK state rows:

- total reset detection remains based on total/`objem`
- tariff deltas are calculated only when current and previous tariff readings
  are present and non-decreasing
- if a tariff value is missing or decreases unexpectedly, keep that tariff
  delta `NULL`

For synthetic gap rows:

- keep total interpolation behavior
- interpolate VT and NT only when both endpoints for the tariff are present and
  non-decreasing
- keep `delta = delta_total` for compatibility

### 6. Preserve binary import behavior

`moduly/mereni/elektromery/database/binary_ts_import.py` remains a delta-only
source.

Binary monitoring rows should write:

- `delta_total = delta`
- `delta = delta_total`
- `vt`, `nt`, `total`, `delta_vt`, and `delta_nt` as `NULL`

This avoids pretending a tariff split exists for sources that do not provide
one.

### 7. Update dashboard detail reads

Update `moduly/apps/dashboard/elektromery_shared.py` so
`load_measurement_series()` reads the enriched PostgreSQL columns instead of
returning `vt=None` and `nt=None`.

The detail page already has downstream display/export concepts for:

- VT state
- NT state
- TOTAL
- `spotreba_vt`
- `spotreba_nt`

After the import change, those fields should be populated for SOFTLINK rows and
remain empty for delta-only binary rows.

### 8. Keep TS reports stable at first

The TS1/TS2/TS3 branch overview currently reads MSSQL `dbo.Mereni_elektromery`
through `services/api/services/elektromery.py`.

Do not switch TS reports to PostgreSQL in the first implementation step. First
prove that the enriched PostgreSQL table is populated correctly. A later step
can move TS reports to the unified enriched table if desired.

### 9. Keep OTE/report totals stable

Dashboard report code should keep using total consumption in the first phase:

- prefer `delta_total` when available
- preserve compatibility with existing `delta`

Tariff-specific report sections may be added later, after the enriched import
is proven.

### 10. Keep prediction behavior stable

`moduly/mereni/elektromery/prediction_adapter.py` should continue to consume
total consumption only in the first phase.

VT/NT prediction is a separate product and modeling task, not part of the
initial schema correction.

### 11. Backfill historical SOFTLINK rows

After the migration and code changes are reviewed, prepare a controlled
backfill that repopulates enriched columns for historical `SOFTLINK` rows by
joining or matching PostgreSQL monitoring rows to MSSQL source rows by
`source_recid`.

The backfill should verify:

- affected row count
- rows still missing `total`
- rows with `objem != total`
- rows with `delta != delta_total`
- tariff delta counts and null counts

### 12. Verification

Targeted tests should cover:

- SOFTLINK import writes `vt`, `nt`, `total`, `delta_vt`, `delta_nt`,
  `delta_total`
- `objem` and `delta` remain total aliases
- reset handling does not create bogus tariff deltas
- gap handling interpolates tariff values only when safe
- binary import remains delta-only and does not invent VT/NT data
- dashboard detail reads real tariff columns
- main report totals remain unchanged
- scheduler orchestration still runs `SOFTLINK_save_to_database_all()` from
  `daily_job`

Likely test files:

- `tests/test_elektromery_db_vse.py`
- `tests/test_elektromery_binary_ts_import.py`
- `tests/test_elektromery_dashboard_shared.py`
- `tests/test_elektromery_reports.py`
- `tests/test_scheduler.py`

### 13. Deployment order

Use this order to minimize runtime risk:

1. Read-only production inventory.
2. Add nullable PostgreSQL columns.
3. Deploy model/import code that writes enriched values.
4. Run targeted tests.
5. Run a controlled one-time historical backfill.
6. Verify scheduler daily import after the next run or a controlled manual
   internal step.
7. Verify dashboard detail and reports.
8. Consider moving TS reports from MSSQL to PostgreSQL only after the enriched
   table is proven.

## Boundaries

This plan does not authorize:

- dropping or renaming existing production columns
- deleting historical measurement rows
- changing scheduler timing
- changing SOFTLINK credentials or raw payload logging
- printing credentials, tokens, or raw operational payloads
- switching TS reports to PostgreSQL in the first implementation phase
- changing prediction behavior beyond preserving current total-consumption
  semantics

## Open Follow-up Decisions

- Whether TS1/TS2/TS3 branch reports should later read from
  `monitoring."Mereni_elektromery_vse"` instead of MSSQL.
- Whether OTE/PDF reports should gain explicit VT/NT sections after enriched
  data is proven.
- Whether monthly prediction should later model total only or separate VT/NT
  consumption.
