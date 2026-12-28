# Water-meter reference rollout on 2026-10-12

This record preserves the sequence of rehearsals, approvals, and production
verification. Current identity rules are in the
[measurement reference](../../architecture/MEASUREMENTS.md#water-meter-references-and-future-replacement-identity).
Paths below are relative to the repository root.

- On 2026-10-12 the user selected a local PostgreSQL reference table supplied
  from mssql.Zarizeni_vodomery to replace five legacy qgis water-meter FKs.
  See DEC-179 and agents/plans/database/VODOMERY_LOCAL_REFERENCE_PLAN.md.
  The proposed table is evidence.vodomery_identifikace; step 1 read-only
  baseline and step 2 design contract are complete. On 2026-10-12 the user
  explicitly approved all-five ON DELETE/UPDATE RESTRICT actions and controlled
  renaming (DEC-180). Contract:
  agents/plans/database/VODOMERY_LOCAL_REFERENCE_CONTRACT.md. Step 3 local
  preparation and isolated proof are complete (41 unit tests, 21 rollback-only
  DB checks). Actual two-client proof in gis_rehearsal_20261008 passed on
  2026-10-12 after approval of separate synthetic test cleanup; stale writer
  rejected, winner verified and test schema/tables removed. Step 4 source
  integration candidate verified on 2026-10-12 (446 tests, 64-key direct/foreign
  source equality). See agents/plans/database/VODOMERY_LOCAL_REFERENCE_INTEGRATION.md.
  VODOMERY_REFERENCE_ENABLED defaults false in source; production activation
  was completed on 2026-10-12 after all five FKs were migrated and validated.
  Updated ORM targets and guarded writer paths were deployed in step 5. New-target ownership/ACL,
  production fill/FKs, activation and process actions require explicit gates.
  Step 5 runbook/helper are prepared at
  agents/plans/database/VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md;
  fresh 2026-10-12 preflight and isolated forward/return rehearsal passed,
  followed by user-approved stop/backup scope. On 2026-10-12 14:37:54 the
  scheduler was proven already absent (no kill, prior exit cause unknown),
  API/dashboard/Caddy retained. Full fresh backup verified at 14:40:09 and
  after-backup preflight ready. After approved create-fill and confirmed OS UAC,
  two production tables/64 keys/one sync row/revision 1 created at 15:04:03;
  independent readonly postflight passed at 15:04:19. Original five FKs and
  consumer counts unchanged. First approved new FK on Mereni_vodomery_vse
  committed at 15:08:37 and readonly verified at 15:12:23 Europe/Prague:
  RESTRICT/RESTRICT, NOT DEFERRABLE, NOT VALID; new FKs 1/5, valid 0/5,
  old FKs 5/5. Second approved FK on vodomery_anomaly_profiles committed
  at 15:18:51 and readonly verified at 15:19:19: same actions/NOT VALID;
  new FKs now 2/5, validated 0/5, old FKs 5/5, consumer counts unchanged.
  Third approved FK on vodomery_anomaly_events committed at 15:22:50 and
  readonly verified at 15:23:05: same actions/NOT VALID; new FKs now 3/5,
  validated 0/5, old FKs 5/5, all consumer counts unchanged.
  No activation/restart yet.
  Use fresh already-absent evidence and new private backup; old GIS stop proof
  is invalid. Fourth approved FK on vodomery_expected_zero committed at
  15:25:05 and readonly verified at 15:25:16: same actions/NOT VALID;
  new FKs now 4/5, validated 0/5, old FKs 5/5, all counts unchanged.
  Fifth approved FK on vodomery_alert_rules committed at 15:27:11 and
  readonly verified at 15:27:24: ADD phase complete, new FKs 5/5,
  validated 0/5, old FKs 5/5, all consumer counts unchanged; activation false.
  First approved validation on Mereni_vodomery_vse committed 15:29:12 and
  readonly verified 15:29:37: validated new FKs 1/5, old FKs 5/5,
  all consumer counts unchanged; activation false, no restart.
  Second approved validation on vodomery_anomaly_profiles committed 15:32:22
  and readonly verified 15:32:34: validated new FKs 2/5, old FKs 5/5,
  all counts unchanged; activation false, no restart.
  Third approved validation on vodomery_anomaly_events committed 15:34:18
  and readonly verified 15:34:30: validated new FKs 3/5, old FKs 5/5,
  all counts unchanged; activation false, no restart.
  Fourth approved validation on vodomery_expected_zero committed 15:38:18
  and readonly verified 15:38:31: validated new FKs 4/5, old FKs 5/5,
  all counts unchanged; activation false, no restart.
  Fifth approved validation on vodomery_alert_rules committed 15:42:42
  and readonly verified 15:42:58: validated new FKs 5/5, old FKs 5/5,
  all counts unchanged; activation false, no restart. Next separate approval
  was drop-old-fk on monitoring.Mereni_vodomery_vse: approved removal committed
  15:44:57 and readonly verified 15:45:49; five new FKs valid, four old FKs
  remain, all consumer counts unchanged, qgis water registry retains 59 rows.
  Activation false, no restart. Next separate approval is drop-old-fk on
  monitoring.vodomery_anomaly_profiles: approved removal committed 16:34:11
  and readonly verified 16:35:02 after OS UAC confirmation. All five new FKs
  valid, three old FKs remain, counts unchanged, qgis registry 59 rows retained.
  Activation false, no restart. Next separate approval is drop-old-fk on
  monitoring.vodomery_anomaly_events: approved removal committed 16:37:17
  and readonly verified 16:37:26. All five new FKs valid, two old FKs remain,
  counts unchanged, qgis registry 59 rows retained; activation false, no restart.
  Fourth approved removal on vodomery_expected_zero committed 16:39:37 and
  readonly verified 16:39:47: five new FKs valid, one old FK remains,
  counts unchanged, qgis registry 59 rows retained; activation false, no restart.
  Fifth removal on vodomery_alert_rules committed 16:41:21; final readonly
  postflight 16:43:53 passed: all five new FKs valid, old 0/5, zero orphans,
  counts/types/nullability/collation unchanged; reference/owner/grants verified,
  evidence views/29 map sources readable, qgis registry 59 rows retained.
    Reference flag switched true at 19:03:13 Prague after accepted 64-key
    preflight and protected external .env backup. API restored healthy on PID
    13792 in persistent exec session 57787 after Ctrl+C on a waiting parent
    shell ended a first restarted API; do not close that session. Scheduler-only
    start verified 19:11:22 Prague with PID 19308/fresh heartbeat; old stop
    evidence invalid. First scheduled water import succeeded 19:16:24 Prague,
    full quarter-hour job succeeded 19:16:38. Read-only proof in
    artifacts/mereni/vodomery_reference_first_live_cycle_verified_20261012.json
    passed: sync revision 2/64 accepted keys, live FK contract, and no lower
    measurement count. API live=ok and all three listeners retained. qgis
    schema retirement remains separate; API longevity after the exec session
    ends still needs checking.
  Owner matches runtime,
  so GRANT columns do not
  remove implicit owner rights; include this policy in create-fill review.
  See agents/plans/database/VODOMERY_LOCAL_REFERENCE_REHEARSAL.md. Isolated
  target approval covers the described rehearsal, not production writes.
  Design approval does not authorize production
  DDL/DML, deployment or qgis removal.
