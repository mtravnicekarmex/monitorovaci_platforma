# Retired GIS candidate and rehearsal databases

Date: 2026-10-14. The user explicitly approved removing
`gis_recovery_final_20261009` and `gis_rehearsal_20261008` after completion of
the GIS recovery. Both were distinct from `PGDATABASE` and the already
retired `PGREPAIRDB`. A read-only superuser inventory found one non-template
database for each name, zero prepared transactions, replication slots and
subscriptions. The final candidate had no client sessions and contained only
one PostGIS local table; the rehearsal database had one idle session and 144
local tables, 29 views and 5 foreign-table definitions.

Before removal, separate PostgreSQL custom/zstd archives were written into
protected `gis_temp_retirement` children of both configured backup locations:

- `before_drop_gis_recovery_final_20261009_20261014_122213_101980.dump`:
  3,679 bytes, one `TABLE DATA` entry.
- `before_drop_gis_rehearsal_20261008_20261014_122213_624794.dump`:
  336,244,755 bytes, 144 `TABLE DATA` entries.

Each archive passed `pg_restore --list`, full decode without restore, and
SHA-256 verification during creation. An independent second pass matched
the size, SHA-256 and TOC of both copies for each archive. The backups cover
one PostgreSQL database each; they do not contain cluster globals or external
MSSQL rows behind foreign tables. A full restore was not tested.

Separate guarded `psql` scripts under `artifacts/mereni/` checked the exact
database names and catalog OIDs, production connection, superuser, session
limits, prepared transactions, replication slots and subscriptions before
using `DROP DATABASE ... WITH (FORCE)`. First the final candidate was removed;
fresh admin/app catalog checks confirmed it absent while rehearsal and
production remained. API live/ready and dashboard returned HTTP 200. Then
the rehearsal database was removed; fresh admin/app checks found both
temporary databases and `PGREPAIRDB` absent, while `PGDATABASE` remained
available. The application still read 64 water reference rows, the retired
`qgis` schema remained absent in production, and API live/ready/dashboard
again returned HTTP 200. No production database or `.env` value was changed.

Historical GIS rehearsal and final-candidate scripts/docs still mention
these names; they are retained as historical procedures and must not be
reused against production. No active `core/`, `moduly/`, `services/`, `main.py`
or `Caddyfile` source reference to either name was found. Keep both pairs of
retirement archives for recovery.
