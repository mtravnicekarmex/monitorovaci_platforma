# PGREPAIRDB retirement

Date: 2026-10-14. The user confirmed that `PGREPAIRDB` names a temporary
**database**, not a schema, and explicitly approved removing that database
after the GIS recovery. It is distinct from `PGDATABASE` and contained 167
ordinary table-data entries at the final preflight. The application login
could read every local table, but is neither the database owner, a member of
the owner role, nor a superuser. Two target-database client sessions were idle
at preflight. There were no prepared transactions or replication slots for
the target.

Before removal, a separate `pg_dump` custom/zstd archive was created for
`PGREPAIRDB` in protected `pgrepairdb` children under both configured backup
destinations. Archive:
`before_pgrepairdb_drop_20261014_121022_861130.dump` (325,515,104 bytes).
Both copies have manifests with status `dual_verified`, and an independent
pass matched each copy's size, SHA-256 and `pg_restore --list` output. The
archive was fully decoded without restore during creation. This backup is
distinct from the weekly `PGDATABASE` backup; it does not include PostgreSQL
cluster globals or external MSSQL foreign-table rows. A full restore test was
not performed.

The prepared one-time
`artifacts/mereni/drop_pgrepairdb_20261014_guarded.psql` must run through
`psql -X -v ON_ERROR_STOP=1 -f ...`, connected to `PGDATABASE` as a PostgreSQL
superuser. It checks exact database identities, template status, superuser,
prepared transactions, replication slots, subscriptions, and at most two
idle target sessions before issuing `DROP DATABASE ... WITH (FORCE)`. It then
checks target absence. It must not run with `--single-transaction`. A
read-only test under the available application role failed closed at the
preflight guard without dropping anything. No superuser credential is stored
in the current `.env`; the owner also could not authenticate without an
explicit password. At that preparation checkpoint, the database had not yet
been dropped.

The user then restored superuser credentials to the ignored local `.env`.
Immediately before execution, both archive copies passed independent
size/SHA-256 checks again. A read-only superuser preflight confirmed one
non-template target, two idle and zero non-idle target sessions, zero prepared
transactions, zero replication slots and zero subscriptions; the guarded
script still matched the current database identities. The script ran through
`psql` as superuser with `ON_ERROR_STOP=1` and completed with exit code zero,
including its drop command. A separate fresh catalog check under both the
superuser and application account confirmed the target database absent and
the production database present. The application account still read 64 water
reference rows, and `qgis` remained absent in production. API live/ready and
dashboard returned HTTP 200. No `.env` values were printed or changed by the
removal. Retain both retirement backup copies for recovery. Historical
scripts referring to `PGREPAIRDB` now point to a retired target.
