# Completed work

This is a concise index, not a duplicate session log. Detailed evidence remains
in the relevant plan, decision record, inventory, or session history.

## 2026-11-27 – Přeznačení místností podle pasportu

Nasazena databázová migrace pro všech 29 tabulek s `mistnost_id`. Porovnání
původní příslušnosti místností, mapových služeb a 15 pohledů je v
[záznamu nasazení](../plans/database/MISTNOST_ID_PREZNACENI_2026-11-27.md).

## 2026-11-24 – Project instruction reorganization

Codex loads the complete root instructions under its default 32 KiB budget.
The [documentation index](../README.md) links the component and domain references.

## REVIZE-MAP-NEW-LAYERS-20261021 - HROMOSVODY and fire doors

- Status: done 2026-10-21. Added both evidence views to the shared revision
  map assembly; each contributes one mapped row with its current revision.
- Verification: rollback rehearsal, committed `CREATE OR REPLACE VIEW`,
  preserved 239 existing rows/column contract/view OID, and independent
  read-only checks of new rows and dependencies.

## HROMOSVODY-VIEW-20261021 - Evidence view with current revision

- Status: done 2026-10-21. Created `evidence."v_HROMOSVODY"` with `fid`,
  `geometry AS geom`, `budova`, and the standard fields from
  `revize.v_aktualni_revize` for type `HROMOSVODY`.
- Verification: rollback rehearsal, committed create, and independent
  read-only catalog/data checks passed. See
  `../plans/database/HROMOSVODY_FID_SEQUENCE_2026-10-21.md`.

## HROMOSVODY-FID-20261021 - Výchozí sekvence pro fid

- Stav: hotovo 2026-10-21.
- Výsledek: `evidence."HROMOSVODY".fid` má default přes novou sekvenci od 2;
  původní řádek i fyzický PK zůstaly. `budova` byla porovnána s dalšími
  evidenčními tabulkami, bez změny typu nebo vazeb.
- Ověření: rollback rehearsal, čerstvá dvoukopiová záloha, apply a nezávislá
  katalogová i datová kontrola. Viz
  `../plans/database/HROMOSVODY_FID_SEQUENCE_2026-10-21.md`.

## MSSQL-DEVICE-PK-20261020 - Four device primary keys moved to fid

- Status: done. Completed: 2026-10-20.
- Result: changed clustered PKs on four source MSSQL device tables to `fid`
  one at a time; preserved separate `identifikace` UNIQUE keys and the
  electricity measurement FK. Aligned four ORM models and the database map.
- Verification: live catalog/ORM/FK check passed, 73 focused tests passed,
  and post-migration backup set 22646 was independently verified in two
  destinations. Restore rehearsal remains deferred under DEC-226. See
  `../plans/database/MSSQL_DEVICE_PK_MIGRATION_2026-10-20.md`.

## ORM-TABLE-COVERAGE-20261020 - Map all remaining application tables

- Status: done. Completed: 2026-10-20.
- Result: added SQLAlchemy 2.0 models for 54 PostgreSQL and 6 MSSQL tables;
  `postgis.spatial_ref_sys` is intentionally excluded.
- Verification: live read-only catalog comparison of 60 tables/718 columns
  found no differences; coverage found no other unmapped table. See DEC-222.

## GIS-TEMP-DB-RETIREMENT-20261014 - Remove final candidate and rehearsal

- Status: done. Completed: 2026-10-14.
- Result: separate dual-verified archives retained for both temporary GIS
  databases, then guarded superuser drops completed one target at a time.
- Verification: independent admin/app catalog checks found both targets
  absent and production available; water references and API/dashboard health
  passed. Evidence: `../plans/database/GIS_TEMP_DATABASE_RETIREMENT_2026-10-14.md`.

## PGREPAIRDB-RETIREMENT-20261014 - Remove temporary repair database

- Status: done. Completed: 2026-10-14.
- Result: a separate dual-verified custom archive was retained in both backup
  destinations, then the exact temporary database was removed through a
  guarded superuser `psql` command. The production database and `.env` were
  not changed by the removal.
- Verification: independent admin/app catalog checks found the target absent;
  water reference rows and API/dashboard health passed. Evidence:
  `../plans/database/PGREPAIRDB_RETIREMENT_2026-10-14.md`.

## QGIS-RETIREMENT-20261014 - Remove retired qgis schema

- Status: done. Completed: 2026-10-14.
- Result: qgis removed from PGDATABASE after the search_path change,
  dual-verified pre-removal backup and fresh dependency audit. The transaction
  explicitly dropped 32 tables and the schema with RESTRICT, without CASCADE.
- Verification: fresh connection and post-drop audit found no qgis schema or
  dependencies; water-meter view, five replacement FKs, rooms read,
  API/dashboard health and other-database search paths passed. Evidence:
  `../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md`.

## SECURITY-TOOLCHAIN-20261013 - Python environment audit closure

- Status: done. Completed: 2026-10-13.
- Production and security lockfiles and the production, security, and PyCharm
  installed environments have zero known findings in final audits. Security
  toolchain msgpack/urllib3 were patched; the PyCharm venv's mixed Pandas
  installation was repaired with originals retained, and seven vulnerable
  packages were aligned with production versions.
- Verification: pip checks passed in all three environments; 249 focused
  tests passed. Evidence: `../plans/security/SECURITY_AUDIT_CLOSURE_20261013.md`.

## OPS-001 - Agent workspace organization

- Status: done
- Completed: 2026-07-30
- Result: project Markdown documentation moved from the repository root to
  stable thematic paths under `agents/`; `AGENTS.md` remains discoverable in
  the root.
- Verification: documentation references checked, targeted tests passed
  (`9 passed`), full regression suite passed (`1239 passed`), and
  `git diff --check` passed.

## DOC-002 - Split session history into bounded archives

- Status: done
- Completed: 2026-07-30
- Result: replaced the monolithic session journal with a short current
  baseline, two immutable monthly archives, a preserved legacy preamble, and
  separate session/restart templates.
- Preservation: 271 dated entry blocks retained exactly once by SHA-256
  fingerprint: 98 entries for 2026-06 and 173 entries for 2026-07.
- Verification: archival dry-run and post-write counts passed, focused tests
  passed (`10 passed`), full regression passed (`1240 passed`), and
  `git diff --check` passed.

## KAL-025 - Kalorimetry scheduler integration and activation rollout

- Status: done
- Completed: 2026-08-04
- Result: current-week active snapshots, latest-only anomaly scoring, the two
  approved event types, quarter-hour processing, and forecast-gated weekly
  rebuild are active without kalorimetry alert or report delivery.
- Verification: the final whole-stack restart loaded the distinct scheduler
  metric identities; runtime, authorization, snapshots, exact profile groups,
  score links, checkpoints, event state, and read-only historical
  reconciliation passed with zero production mismatches or 24-hour failures.
- Evidence: exact regression counts and production aggregates remain in
  `../plans/kalorimetry/KALORIMETRY_PREDICTION_PIPELINE_PLAN.md` and
  `../history/SESSION_NOTES.md`.

## PLY-001 - Plynomery fakturacni odecty

- Status: done
- Completed: 2026-08-10
- Result: admin-only manual Streamlit workflow for append-only monthly gas
  billing readings and manual PDF creation/download. The user accepted the
  final PDF result.
- Operating boundary: the PDF remains manual, actual/billing-only, and outside
  scheduler automation, scheduler manual runs, automatic email delivery, and
  report recipient configuration. On 2026-08-10 it was extended with actual
  kalorimetry-based allocation detail for selected gas meters without changing
  that boundary.
- Verification: post-restart stack checks passed; July 2026 read-only billing
  validation returned seven current readings, seven previous readings, seven
  branches, and zero input issues; in-memory HTML/PDF rendering passed;
  focused billing regression passed with `13 passed`; user acceptance closed
  the remaining page/PDF verification gap. The kalorimetry allocation extension
  later passed focused billing regression with `16 passed` and a read-only July
  2026 smoke check found three configured allocation groups and no missing
  configured kalorimeters.

## SFP-001 - SmartFuelPass Excel import

- Status: done
- Completed: 2026-08-10
- Result: `Nabijecky / Import` accepts `ChargingSessions` `.xlsx`, previews all
  parsed rows against `monitoring.smartfuelpass_relace`, marks existing rows
  without changing them, and inserts only new completed sessions through
  authenticated admin FastAPI.
- Operating boundary: the Cloudflare/browser portal workflow remains retired
  as the active data path; the weekly SmartFuelPass report remains
  database-backed and scheduled, while the Excel import itself is manual and
  outside scheduler automation.
- Verification: focused SmartFuelPass Excel/parser/API-client/navigation/API
  authorization tests passed with `263 passed`; read-only preview of the
  supplied sample returned 16 rows, 4 completed, 2 new importable, 2 already in
  the database, and 12 ignored rows; `git diff --check` passed with only
  existing line-ending normalization warnings; user confirmed on 2026-08-10
  that the live Import page works as intended.

## VOD-001 - Vodomery sustained high usage alert event

- Status: done
- Completed: 2026-08-11
- Result: `SUSTAINED_HIGH_USAGE` is implemented, loaded by the production
  runtime after the whole-workstation restart, visible in the dashboard
  alerting selector, and configured by the operator as a production rule.
- Operating boundary: the source change added no historical backfill, no
  historical alert delivery, no recipient change, and no unrelated production
  mutation. Future rule-scope or recipient changes remain operator actions.
- Verification: post-restart runtime checks passed for boot/task, listeners,
  API live/ready, Streamlit, Caddy, auth 401, scheduler heartbeat, and the
  first post-boot vodomery quarter-hour cycle. Production imports confirmed
  `SUSTAINED_HIGH_USAGE` in event config, alert-rule options, dashboard config,
  and PostgreSQL check constraints. The user confirmed the dashboard selector
  exposed the new type and a rule was configured.
