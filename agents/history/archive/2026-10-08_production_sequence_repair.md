# 2026-10-08 - Production sequence repair

- User prioritized restoring production imports before continuing GIS recovery.
- `quarter_hour_job` failed with `UniqueViolation` on
  `monitoring.Mereni_vodomery_vse` primary key. Read-only proof found sequence
  last value 2584086 while the table maximum ID was 2612161.
- The water-meter sequence was advanced under a table writer lock to 2612161;
  the next value was verified as 2612162. Existing measurement rows were not
  modified. The already-started 15:01 job completed with an error before repair.
- Audit of 45 monitoring `id` sequences found 33 more behind existing data.
  Forward-only repairs completed under individual SHARE ROW EXCLUSIVE table
  locks, with finite lock/statement timeouts and owned-sequence validation.
- Expanded audit included all sequence-backed columns in `monitoring`, `dbo`,
  and `web_search`: 57 sequences total. Six further repairs covered SCVK
  source `recid`, web-search results, and four scoring/event `model_version`
  sequences. All 57 then passed with zero sequences behind existing data.
- Total repaired sequences: 40. No application rows, credentials, GIS objects,
  scheduler schedules, or process configuration were changed.
- Reusable operator helper: `scripts/database/repair_monitoring_sequences.py`.
  Default invocation audits only; `--apply` explicitly enables forward-only
  sequence repair. PostgreSQL sequence changes are not transactionally rolled
  back, so partial failures require a new audit before retrying.
- Sanitized evidence:
  `artifacts/scheduler/monitoring_sequence_20261008T130311223854Z.json` and
  `artifacts/scheduler/monitoring_sequence_20261008T130424354930Z.json`.
- SELECT-only audit of sequence-backed columns in the other application
  schemas found no additional sequence drift. Restoration is a possible
  explanation, not an established cause of the sequence discrepancy.
- Scheduler remained running after repair. The regular `quarter_hour_job`
  started at 2026-10-08 15:16:00.525703 Europe/Prague and completed with
  `success` at 15:16:32.014390; next run is 15:31. This proves the regular
  production cycle passed after the sequence repair, without a restart or
  an extra manual job execution. Subsequent read-only audit of all 57
  sequences passed again with zero discrepancies.
- Production verification is complete. GIS recovery may resume as a separate
  task; preserve current production sequence state during any later restore.
