# Agent reporting and shared scheduler input semantics

Date: 2026-10-08

- User confirmed that Sprava agentu remains a reporting page, with no repair
  controls. The local scheduler agent retains independent rules and checks
  all stored job IDs; its scope is not restricted to the Health registry.
- Replaced repair, process-start and outbox-delivery instructions with factual
  reporting context for all three agent summaries. The page labels this
  information `Kontext zaznamu`. Existing API key `recommended_action` remains
  for compatibility and is documented as reporting context.
- Successful later runs are distinguished from retained failures in the
  rolling 24-hour summary; a recovered database check is described as a
  recorded failure with a successful latest check.
- `core/scheduler/metric_semantics.py` defines shared timestamp interpretation:
  naive legacy values are Prague local time, explicit offsets are respected,
  comparisons use UTC, the 24-hour window includes both boundaries and
  excludes future timestamps, heartbeat uses the same bounded window, and
  run completion is compared by absolute time.
- Metrics store, system scheduler health and local scheduler agent use these
  semantics. The agent recomputes counters from timestamp arrays instead of
  taking persisted counters as authoritative. Legacy count-only sources retain
  compatibility and report `source_event_timestamps_missing`.
- New metrics timestamps explicitly use Prague local time even if the host
  timezone differs; the legacy on-disk field format remains unchanged.
- Legacy naive timestamps cannot reconstruct a missing DST fold indicator;
  their existing fold-zero interpretation is retained. Explicit offsets and
  supplied datetime fold values preserve the second occurrence correctly.
- No incident rule, recipient, delivery gate, process-control capability,
  agent-state schema, or historical observation data was changed.
- Proposed durable decision/handoff: share input semantics between Health and
  the local scheduler agent, while retaining independent evaluation rules and
  keeping agent management report-only.
- Verification: 367 focused scheduler/agent/system-health/facade/authorization
  tests passed; syntax verified for all six changed source files without
  bytecode writes. An initial compileall attempt could not replace the elevated
  dashboard's existing bytecode cache; in-memory compilation then passed.
  Read-only checks over live metrics showed matching store/agent success and
  failure counts and the expected recovered database-check report text.
- No production service restart was performed during this change. API and
  dashboard reload are needed for presentation/backend changes; the recurring
  local-agent runner loads its source at its next scheduled invocation. Main
  scheduler reload is needed for the producer's explicit Prague-time handling.
