# MSSQL device PK migration to fid

Date: 2026-10-20. Status: all four production PKs switched to fid and verified; restore rehearsal remains deferred.

## Scope and verified state

The four remaining MSSQL device tables are `dbo.Zarizeni_kalorimetry`,
`dbo.Zarizeni_plynomery`, `dbo.Zarizeni_vodomery`, and
`dbo.Zarizeni_elektromery`. Before migration, each had a clustered PK on
`identifikace`, a separate UNIQUE constraint on `identifikace`, and a
`BIGINT NOT NULL IDENTITY(1,1)` `fid` with an unfiltered unique index.
The live 2026-10-20 scan found 14, 30, 64, and 110 rows respectively;
all `fid` values were non-null and distinct. No schema-bound dependent was
found. The electricity measurement FK references the separate UNIQUE index
on `identifikace`, not the PK index. `dbo.Zarizeni_manometry` already has
its physical PK on `fid` and is outside this change.
The source database has one data file and one log file; the instance reports
both default restore paths needed by the isolated rehearsal script.

The reusable read-only catalog/data check is
`scripts/database/check_mssql_device_pk_preflight.py`. The guarded SQL is
`scripts/database/migrate_mssql_device_pk_to_fid.sql`; its default branch
is read-only and passed against all four live tables. It applies one table
per invocation, inside a transaction, with an exact confirmation, an explicit
operator-approved restore-proof deferral, and live rechecks of PK, UNIQUE,
`fid`, FK and schema-bound dependencies. It preserves the separate
`identifikace` UNIQUE constraint and existing `fid` indexes. A clustered
`fid` PK rebuilds the table/index layout.

## Backup protection and execution order

Backup set 22645 was created by the registered SYSTEM task and has two
independently verified copies, checksums, matching manifests and `msdb`
metadata. This does not prove restore. On 2026-10-20 the operator explicitly
approved proceeding without `RESTORE VERIFYONLY` or an isolated restore
because neither SQL Server station nor administrator account is available.
DEC-226 supersedes the restore-proof gate in DEC-224/225 for these four PK
changes only. The later restore rehearsal remains prepared as
`artifacts/mereni/restore_rehearsal_mssql_22645.sql` for the pre-migration
backup and `artifacts/mereni/restore_rehearsal_mssql_22646.sql` for the
post-migration backup.

Process one table at a time: kalorimetry, plynomery,
vodomery, then elektromery. For each: rerun the read-only preflight, run
the guarded SQL for only that table, verify the physical PK and preserved
`identifikace` UNIQUE/FK, align its SQLAlchemy 2.0 source model, run the
relevant regression checks, and refresh the MSSQL section of
`agents/inventories/database.md`. Stop on the first failed check. The
measurement-table `recid` exceptions in DEC-220 are separate and remain
unchanged.

## Completed migration and validation

On 2026-10-20 the guarded script changed the clustered primary key from
`identifikace` to `fid`, in the stated order, one transaction per table.
The resulting constraints are `PK_Zarizeni_kalorimetry_fid`,
`PK_Zarizeni_plynomery_fid`, `PK_Zarizeni_vodomery_fid`, and
`PK_Zarizeni_elektromery_fid`. An independent live catalog/ORM check found
all four physical and model PKs on `fid`, one preserved `identifikace`
UNIQUE constraint per table, unchanged row counts (14, 30, 64, 110), and
the electricity measurement FK still enabled/trusted on `identifikace`.
The PostgreSQL foreign-table models were not changed.
All four source ORM models also completed a live read-only sample query.

Focused regression tests passed: 14 kalorimetry, 10 plynomery, 35 vodomery,
and 14 elektromery. The MSSQL section of `agents/inventories/database.md`
was refreshed from the live catalog. A new native post-migration backup set
22646 was created and independently verified in both destinations with
matching hashes/manifests and SQL backup checksum. Neither backup set has
been restore-tested; this remains visible later work.
The running API `/health/live` and `/health/ready` endpoints and Streamlit
`/_stcore/health` each returned HTTP 200 after the migration.
