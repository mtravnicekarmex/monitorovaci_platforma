# PGDATABASE: first-stage logical backup

Date: 2026-10-14. Decision: DEC-182. Activation status: weekly SYSTEM task
active; first dual-copy task run verified on 2026-10-14.

## Scope and recovery contract

Back up the entire database named by the root `.env` `PGDATABASE` key with
`pg_dump --format=custom --compress=zstd:3`. Do not use `--data-only`: the
archive needs schema definitions, table data, sequence state, constraints,
indexes, functions, views, ownership and ACL information for selective restore.
This is one PostgreSQL database, not a cluster backup. Global roles,
tablespaces and server files are outside scope. Foreign-table definitions are
included, but the external MSSQL rows are not copied by this default dump.

`pg_restore --list` supplies the archive TOC. `pg_restore --schema`, `--table`,
or an edited `--use-list` can select items; a selected table may need dependent
types, sequences, constraints, extensions or roles on the target. The safe
recovery path is an isolated staging database, verification there, and a
controlled transfer of only required data/objects into production. Never run
`pg_restore --clean` against production as an exploratory action. On
2026-10-14 a prior custom archive's TOC was read without restoring: it had
1,207 items, 144 `TABLE DATA` items, and both the table definition and table
data entry for `qgis."PRONÁJEM"`.

## Weekly and pre-removal operations

`scripts/database/backup_pgdatabase.py` defaults to read-only `preflight`.
It reads `DBBACKUP1` and `DBBACKUP2` from `.env`, and uses a private
`pgdatabase` child in each. Its `run` action requires
`--confirm RUN_PGDATABASE_BACKUP` and the reviewed PostgreSQL 18.2 client
directory. It creates a custom archive with a unique name in `DBBACKUP1`,
verifies the TOC, decodes all archive entries without executing a restore,
records a SHA-256/size manifest, copies the archive to `DBBACKUP2` and verifies
its hash/TOC. A process lock prevents overlap. If the secondary volume is
unavailable, the verified primary copy remains but the run fails visibly;
it is not reported as a successful dual-copy backup. No copy is rotated.
Errors suppress database/client details from output.

The separate `scripts/database/install_pgdatabase_weekly_backup.ps1` has a
read-only dry run, a `-Prepare` mode for private child-directory setup,
and an elevated, explicitly confirmed `-Apply` mode for a weekly Sunday
03:30 Europe/Prague Windows Scheduled Task under SYSTEM. The task starts late
if the workstation missed the normal time, skips overlapping instances, and
has a two-hour limit. `-Apply` starts the registered task once immediately
and requires its first run to exit successfully before reporting verification.
It uses the project `.env` only at runtime and puts no password in the task
action. A distinct `before_qgis` archive is required
immediately before any schema removal. The existing GIS backup script remains
unchanged and continues to require scheduler-stop evidence for its own use.

On 2026-10-14, `DBBACKUP1` existed and its root had inherited, broader ACLs.
A protected `pgdatabase` child was created without modifying the root.
Initially `DBBACKUP2` was unavailable; after the user corrected its `.env`
path, a sanitized probe found an available, distinct UNC destination. Its
root contents and ACLs were left untouched, and a protected `pgdatabase`
child was prepared there. `-Prepare` returned both targets ready and source
preflight passed. The first manual `weekly` run produced a 346,132,559-byte
custom archive with `status=dual_verified` and `copies_verified=2`. Separate
read-only verification found identical manifests and confirmed each archive's
size and SHA-256 against its manifest. Full decode and TOC checks passed as
part of the run. Three focused tests passed for primary preservation,
successful two-copy verification and rejection of a corrupted secondary copy.
The task was registered by an elevated operator later on 2026-10-14, but its
first SYSTEM run exited with code 1. Task Scheduler events show it started
and ran for about 36 seconds. A second 346,165,341-byte archive and manifest
were verified in `DBBACKUP1` with `status=primary_verified`; no matching
second copy or manifest appeared in `DBBACKUP2`. The earlier dual-verified
pair still matches both manifests and SHA-256 values. This places the failure
after the primary archive was completed, in the secondary-copy stage; the
precise access/IO code was not captured by the original unattended task.
`DBBACKUP2` is a UNC location, so current-user access does not prove SYSTEM
access. The backup script now checks second-target visibility, protected ACL,
and a tiny write/read/delete probe before dumping, and writes a sanitized
per-run status code into the protected primary child. Five focused tests pass.
The elevated diagnostic retry at 09:03 local time exited 1 in about one
second, before any new archive. The sanitized run record reports
`secondary_unavailable`; the SYSTEM account could not see the protected UNC
child. Read-only ACL inspection showed that the child excluded the domain
computer account used by this workstation for network access. The backup
preparation script was changed to add that account with Modify permission
only on its protected UNC `pgdatabase` child, retaining the owner, SYSTEM and
Administrators rules and leaving the parent unchanged. `-Prepare` and a
separate ACL probe now show the machine account allowed; five focused tests
pass. The current agent token is not elevated and cannot start the registered
task, so a further elevated retry is still needed to prove actual access
through the share and a successful dual-copy SYSTEM run. Weekly protection
was not yet verified at that checkpoint.

At 09:18 local time on 2026-10-14, the elevated operator started the same
registered task again. Task Scheduler recorded action completion at 09:19:10
with result code 0. The sanitized run record reports `dual_verified` / `ok`.
The new 346,196,964-byte archive has matching manifests in both locations;
an independent read-only pass verified each copy's size and SHA-256 against
the manifest. No partial file remains. The scheduled SYSTEM backup is now
active and its first successful dual-copy run is proven. A distinct fresh
`before_qgis` backup is still required just before any qgis schema removal,
and an isolated test restore remained outstanding at that checkpoint.

Later on 2026-10-14, a selective restore test used the latest dual-verified
weekly archive. Two TOC entries, the definition and data of
`evidence.vodomery_identifikace`, were restored transactionally into a new
isolated database with PUBLIC access revoked. The table structure and all 64
identifications matched the live source. The complete row digest differed
because the live source's `last_seen_at` had advanced for all 64 keys after
the archive snapshot; the other columns matched. The test database was
dropped after verifying its exact identity and contents, and a read-only
follow-up confirmed it absent. This proves selective extraction and restore
of this table; it is not a full-database restore rehearsal.

A separate `before_qgis` run then produced a 346,228,329-byte archive in both
destinations with `status=dual_verified`. Independent verification found
matching manifests, sizes and SHA-256 for both copies, with no partial file.
If schema removal takes place in a later maintenance window, take another
fresh `before_qgis` archive immediately before that DDL.

Later on 2026-10-14, a further `before_qgis` run completed after the
search_path change and final dependency audit. It produced a 346,347,138-byte
custom archive with `status=dual_verified` and `copies_verified=2`.
Independent verification matched both manifests, sizes and SHA-256, with no
partial files. The current archive TOC contains 32 qgis TABLE definitions
and 32 qgis TABLE DATA entries. No qgis schema DDL had been executed at that
point. Repeat the backup if actual removal is delayed to a later window.

Immediately before the explicitly approved qgis schema removal on
2026-10-14, another `before_qgis` run produced a 346,551,852-byte archive.
Both copies passed independent manifest, size and SHA-256 verification;
the archive TOC contained all 32 qgis table definitions and their 32 data
entries. The guarded qgis transaction completed afterwards. Retain this
archive as the pre-removal recovery point; the weekly task remains active.

A local copy alone does not cover loss of the machine. Retention limits and a
cluster/PITR backup are follow-up decisions.
