# Local monitoring agent timing

Date: 2026-10-08

- User requested 15-minute agent polling before quarter_hour_job instead of
  five-minute polling. Based on the preceding local-agent discussion, the
  implemented scope is the two local agents. Remote observer/export scope
  was asked separately; no remote change was made without clarification.
- Both local agents share the MonitoringLocalAgents task, now registered
  at minutes 00/15/30/45, second zero, one minute before the main scheduler's
  01/16/31/46 slots. Task boundary is 2026-10-08T11:15:00+02:00, repetition
  PT15M, next run verified at 11:15. Action, interpreter, account and
  protected single-instance behavior remain the established local contract.
- Registration derives timing from the central quarter_hour_job minute field
  through the runner's read-only --print-schedule option. It rejects a
  conflicting interval and searches absolute-time slots across DST rather
  than anchoring repetitions to registration time.
- Agent state freshness is separate from scheduler heartbeat: scheduler-agent
  reports tolerate 20 minutes (15-minute cadence plus five-minute grace);
  the actual scheduler heartbeat limit stays 300 seconds. Persisted local
  agent state contract remains version 1.
- A read-only DST probe exposed a pre-existing non-terminating path in
  build_schedule_runs across the autumn clock change. The probe process was
  terminated; this session avoids that generator for task timing. The
  existing general timetable generator still needs a separate DST review.
- API reload helper is prepared to load the reporting text and updated
  freshness policy without restarting the main scheduler or dashboard.
- Runtime API reload did not occur: Windows elevation returned user-canceled
  UAC. No retry or alternate elevation was attempted. Until API reload, the
  running API retains its prior scheduler-agent state-freshness policy and
  reporting text; the registered 15-minute task timing is already active.
- Verification passed 280 focused runner/agent/management/facade/authorization/
  input-semantics tests and git diff --check. Remote observer/export remain
  unchanged pending clarification of scope.
