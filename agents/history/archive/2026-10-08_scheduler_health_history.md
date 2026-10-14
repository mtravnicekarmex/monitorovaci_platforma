# Scheduler Health: current and historical metrics

Date: 2026-10-08

- User approved separating historical metrics from current scheduler health
  without hiding errors based on age.
- `get_current_scheduler_metric_ids()` combines current scheduled/manual
  definitions with the automatic-only branch-limit prediction alert step.
  A regression test checks coverage of automatic `safe_call` steps.
- `/health/scheduler` includes `is_current` for each row and retains all
  historical metrics. Its overall status counts current metrics only;
  the monitoring facade inherits this status without new projection fields.
- The dashboard shows historical rows in a separate expandable table.
  Warning, skipped-job notice, and current counters use current rows only.
  Scheduled rows are classified by schedule membership, not `next_run`.
- The retained `elektromery_db_import` error from 2026-05-20 is historical;
  the current wrapper `SOFTLINK_save_to_database_all` and `daily_job` have
  successful metrics on 2026-10-08. Operational metrics were not changed.
- Verification: 324 tests passed across scheduler, scheduler metrics,
  dashboard health helper, API authorization, and monitoring facade tests.
  `git diff --check` passed. No production service restart or authenticated
  browser check was performed. API reload/restart and page refresh remain
  the deployment follow-up.
- Proposed handoff update for `SESSION_NOTES.md`: link this entry under
  2026-10-08. Existing uncommitted documentation/planning work was preserved.

## Follow-up: system scheduler health

- User confirmed the detailed Scheduler Health page reports OK, while the
  system page reports error. Four real scheduled report jobs have unmatched
  starts at 09:13 on 2026-10-08: monthly, daily water branch, weekly, and
  SmartFuelPass weekly. Existing scheduler tests invoked decorated wrappers
  with fake job bodies but without isolating metrics, writing these starts
  during the previous test run. The earlier no-operational-write claim above
  was incorrect for that test run.
- Added an autouse temporary metrics store for scheduler tests. Follow-up
  verification passed 347 tests and confirmed those four production start
  fields did not change during verification.
- System scheduler success/failure totals now use the same current metric
  registry. Unfinished-job and repeated-skip checks remain unchanged.
- Prepared `scripts/repair_scheduler_test_starts_2026_10_08.ps1`: default
  dry-run; apply requires no detected scheduler process, validates four exact
  starts and successful prior completions, clears only those starts, rejects
  changed source hashes, and preserves the original JSON in a local backup.
  Runtime repair and scheduler stop/restart have not been performed.

## Approved runtime repair completed

- User explicitly authorized temporarily stopping the scheduler for the
  cleanup. An elevated helper identified the project scheduler process tree,
  confirmed no non-test job had an unmatched start, stopped only that tree,
  applied the four exact start-field removals, and restarted the scheduler
  through the existing `start_api_dashboard.bat scheduler` entry point.
- Fresh heartbeat verified at 2026-10-08T10:11:51 local time. All four test
  starts are absent, while original job outcomes and completion timestamps
  match the pre-repair backup. Backup is kept in ignored component-owned
  `core/scheduler/logs/repairs/`; sanitized helper result is under
  `artifacts/scheduler/repairs/`.
- Read-only service verification: scheduler running, no non-OK scheduled
  jobs, detailed scheduler status OK, zero current error rows. System health
  is now degraded rather than error because one database-availability failure
  remains in the 24-hour window at 2026-10-08T07:16:47. Subsequent database
  checks succeeded; this failure timestamp was preserved, not attributed to
  the four test starts or removed. API/dashboard services were not restarted.
