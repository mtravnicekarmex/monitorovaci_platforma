# Quarter-hour scheduler timing

Date: 2026-10-08

- User requested `quarter_hour_job` at hh:01, hh:16, hh:31, hh:46.
- Central `core/scheduler/job_schedule.py` now uses minute `1,16,31,46`
  and second `0`, in the existing Europe/Prague timezone. This supersedes
  the prior `5,16,35,47` / second `5` schedule prospectively.
- Dashboard refresh helpers already derive their timing from this central
  spec: their one-minute buffer now gives minutes `2,17,32,47` after reload.
- Updated schedule and dashboard-refresh regression expectations. Verification
  passed 79 scheduler/metrics/refresh tests with isolated scheduler metrics;
  the schedule test checks 96 runs per day, exact seconds, and 15-minute gaps.
- Restarted only the main scheduler through its established production batch
  entry point after confirming no unmatched job start. Elevated helper returned
  `status=restarted`, `fresh_heartbeat=true`; heartbeat recorded at
  2026-10-08T10:18:24.484188 and next quarter-hour run at
  2026-10-08T10:31:00+02:00.
- API/dashboard processes were not restarted. Their imported schedule/refresh
  constants need reload to reflect this source update in displayed forecasts
  and page timers. Existing runtime `next_run` metrics reflect the new schedule.
- Reusable `scripts/restart_main_scheduler.ps1` provides a default dry-run,
  checks process visibility and idle-job evidence, restarts only the project
  scheduler process tree, and records a sanitized heartbeat result.
- Proposed durable decision/handoff: quarter-hour starts are at minutes
  01/16/31/46, second zero; keep dashboard timing derived from the central spec.
