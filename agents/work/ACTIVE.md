# Active work

## WATER-CONSUMPTION-AGENT-20261111 - Runtime verified; late-data policy pending

- 2026-11-18. The water email pilot is active. Outlook accepted the synthetic
  review sample and the first daily digest from actual water alerts. Follow up
  on inbox review and the first 08:00 trigger on 2026-11-19.
  [Pilot record](../plans/monitoring/WATER_CONSUMPTION_SUPERVISION_AGENT_DESIGN_2026-11-11.md)

- 2026-11-18. The empty-environment trial excluded the synthetic workspace
  instruction from the first request. The smallest tested catalog still had
  15 declarations. Execution isolation is open. A real synthetic draft with
  two situations awaits human review, including its cut-off event summary.
  [Review record](../plans/monitoring/WATER_AI_INTERPRETATION_REVIEW_CASES_2026-11-13.md)
- 2026-11-18. Four local request captures verified that switching off the
  image tool removes its model-facing declaration. With the tool enabled,
  file-level `read` and `deny` yielded the same catalog. The synthetic
  adapter configuration still advertised 19 declarations in the loopback
  fixture. Effective access through the remaining tools is open before
  live evidence integration.
- 2026-11-18 follow-up. Synthetic image positive controls passed inside and
  outside the workspace after correcting instruction loading at thread startup.
  Deny cases returned `ACCESS_DENIED` with no completed image calls. Direct
  evidence of enforcement by the image tool is still open for live integration.
  The water agent design records all six outcomes.
- 2026-11-18: Codex 0.169.0 Windows MXC synthetic command probe read an
  allowed file and denied two explicitly restricted files, inside and outside
  the workspace. Initial SDK `view_image` positive and denied cases both
  returned `InternalRpcError`. The same-day follow-up above resolved startup.
- 2026-11-13: Synthetic Codex isolation follow-up found `view_image` could
  read an image outside the temporary workspace. Disabling it prevented that
  synthetic image test, though built-in MCP listing tools remain. Adapter now
  checks same-thread MCP inventory before prompt submission and refuses any
  server, pagination, error or SDK version other than 0.169.0. Real inventory
  had zero servers; a configured unreachable test server was listed. Real
  synthetic draft passed validation; 45 focused tests passed. These checks do
  not prove all possible reads are disabled; live input remains disconnected.
- 2026-11-13: Added fixed-synthetic-only Codex adapter with bounded JSON,
  ephemeral read-only thread and output validation. Real SDK produced a valid
  draft for one synthetic case; 43 focused tests passed. An adversarial
  harmless file probe did not return its canary, but invoked built-in MCP
  resource-list tools despite shell/apps/plugins being disabled. Output
  rejection occurs after calls, so this is not proof of pre-execution isolation;
  live evidence integration remains pending until access is enforced and tested.
- 2026-11-13: User selected Codex, not the reference repository's current
  Claude profiles, for this station. Codex CLI and isolated Python SDK
  0.169.0 found a signed-in account; an ephemeral read-only synthetic probe
  returned OK. SDK is installed only under `artifacts/runtime/` for testing.
  Actual water-data isolation, production dependency, chosen model, timeout,
  adapter, shadow case review and scheduler integration remain pending.
- 2026-11-13: User selected Tr5-base `agents/` as the AI integration pattern;
  inspected commit `5bfcc2500140c195891665b525933ac29c6531ee`. Its current
  profiles use Claude Agent SDK and account login; the abstraction also
  supports Codex. Claude CLI reports logged in here, but neither referenced SDK
  is installed in the project interpreter. Water-agent adaptation, model choice,
  dependency verification and real shadow inference remain to be completed.
- 2026-11-13: Prepared provider-neutral synthetic review cases and a human
  evaluation rubric in
  `../plans/monitoring/WATER_AI_INTERPRETATION_REVIEW_CASES_2026-11-13.md`.
  AI provider and operation choice remain open; no actual inference has run.
- 2026-11-13: User accepted the 90-day historical baseline window and asked
  to continue towards actual AI interpretation and review.
- 2026-11-13: Evidence v7 includes a 90-day pre-event historical baseline
  aggregated by local weekday and day/night from stored active-output-model
  scores, with counts, rejected samples, duration-weighted rates and explicitly
  unverified coverage. Up to 20 distinct cases; ambiguous event starts fail
  visibly. Read-only full-package sample: ten active cases available in 2.5 s;
  focused tests: 40 passed. No real AI inference or delivery was run.
- 2026-11-13: Initial read-only exploration of complete meter score history
  sampled three meters: 6,228–20,473 active-output-version scores, versus
  647 scores per meter in seven days. Full-history count/range queries took
  292–3,227 ms; seven-day count queries took 13–26 ms. Query shapes and cache
  differed; row loading, concurrent load and AI cost were not measured. See
  the water-agent design before deciding how to extend the current bound.
- 2026-11-13: User selected the recommended event-duration comparison as
  first task. Evidence v6 summarizes active-model scores across up to seven
  days per event, retaining completeness and truncation explicitly. Focused
  tests passed (35); live read-only proof: 13 complete, one partial, none
  truncated among 14 events. No AI provider was invoked. Longer event history
  remains outside the bounded seven-day window.
- 2026-11-13: User requested tracking the five remaining AI-agent tasks:
  provider integration, real-case shadow review, model context across event
  duration, scheduler/dashboard integration, and two agent-email forms. The
  ordered working list and present status are in the water agent design:
  `../plans/monitoring/WATER_CONSUMPTION_SUPERVISION_AGENT_DESIGN_2026-11-11.md`.
  Suggested next step is event-duration model context, followed by first real
  interpretation and review. Branch topology remains separately deferred.
- 2026-11-13: Evidence contract 5 associates each event with its exact last
  scored interval from the active alert model, including observed value,
  expected mean and p10/p90, comparison, age and data-quality status. The
  interpretation prompt uses this context. A read-only live snapshot found
  matching context for 14 of 14 events; this covers each event's last interval,
  not its full duration. Provider execution remains absent.
- 2026-11-13: `local_monitoring_agents/water_interpretation.py` adds an offline
  bounded Czech prompt and structured draft validator over water evidence v4.
  Tests cover source references, important-evidence coverage, hypotheses,
  uncertainty, size limits and missing evidence; 28 focused tests passed.
  A live read-only snapshot built a prompt for 13 event and four daily records.
  No actual AI inference was run; validation cannot establish factual truth.
- 2026-11-13: Water evidence contract 4 enumerates expected report branches,
  explicitly marks missing daily results and labels the current-configuration
  basis. Read-only check for 2026-11-12 found four results within limit.
  Rule edits overwrite current rows, with no user trigger on the rule table;
  historical rule state remains explicitly unverified. Focused tests: 24 passed.
- 2026-11-13: Water evidence contract 3 adds exact-coverage per-meter rolling
  24-hour consumption and seven preceding windows, with anchor age and
  explicit incomplete data. Live read-only proof: 13 event projections had
  complete eight-window evidence; no branch aggregation is inferred. AI
  execution and delivery remain unimplemented.
- 2026-11-13: User deferred the branch-history topology and aggregation
  redesign to backlog item VOD-BRANCH-DB-001. Continue the water alert agent
  using existing membership; unmapped meters remain explicitly unresolved.
- 2026-11-13: User clarified that A_V1 is the building A main meter and
  A_V2/A_V3 are downstream; existing totals avoid double counting by listing
  A_V1 only. A_V1 has current branch SCVK_DP. B1_V1 is outside branches;
  SCVK_S1 is a new standalone supply. A topology and aggregation proposal is
  in `../plans/vodomery/VODOMERY_BRANCH_METER_TOPOLOGY_2026-11-13.md`.
  Effective dates and full downstream inventory are not yet known; no schema
  or source data change has been made.
- 2026-11-13: Water evidence now resolves event membership using the daily
  report's time-aware branch history. Live read-only check mapped 11 of 16
  events; five remain unresolved. Focused tests: 17 passed. Mapping reflects
  the event's last score time, not its entire duration.
- 2026-11-13: `local_monitoring_agents/water_evidence.py` adds a bounded,
  read-only evidence projection for review, with package-local aliases and
  explicit missing trend, branch mapping, expected-branch and historical-rule
  evidence. Focused tests passed (15); a live read-only smoke returned 26
  events and four daily rows. It is not connected to an AI provider or email.
- 2026-11-13: The approved first AI interpretation scope is severity,
  relationships between water alerts, and basic cause hypotheses. Two later
  email forms are retained: material-change notice and daily summary.
  DEC-244 and the water-agent design define bounded evidence, explicit
  uncertainty, and shadow review. AI provider execution and agent email
  delivery remain unimplemented; next work is the read-only evidence package
  and reviewed cases.
- 2026-11-12: After restart, the scheduler metrics report the next daily
  water report for 2026-11-13 at 07:30:05 Prague time. Scheduler heartbeat
  was current, today's old-time run succeeded, and API/dashboard health were
  200. First scheduled run at the new time still needs observation.
- 2026-11-12: Corrected the unactivated 10:20 daily-report proposal to the
  user's specified 07:30:05 Prague time. The 07:16 import precedes it;
  the observed late interval arrived at 06:46. Focused tests: 70 passed.
  Runtime reload and first scheduled proof remain pending.
- 2026-11-12: As the first mitigation for late SČVK intervals, the central
  daily water report cron moved from 06:00:05 to 10:20:05 Prague time in
  source. The new time follows the 10:16 import and the latest ordinary
  next-day arrival seen in the 14-day sample (09:49). 70 focused schedule and
  scheduler tests passed. Runtime reload and first scheduled proof remain.
  Multi-day late data still needs a separate re-evaluation decision.
  This unactivated proposal was superseded by 07:30; see the entry above.
- 2026-11-12: Third restart and first following quarter-hour cycle verified
  the active-model-only source in the running scheduler: model 2, 14 inspected
  events, zero missing deliveries, eight informational no-rule findings, zero
  current-day prediction alerts, and one retained daily finding. API/dashboard
  health stayed 200. The false delivery candidates are closed; only late-data
  re-evaluation policy remains open for this work item.
- 2026-11-12: The eight delivery candidates were all from non-alerting
  candidate model versions. Active-model-only read-only recomputation found
  zero missing deliveries; the source filter and Prague wall-time handling
  were corrected, with 321 focused tests passing. Running services need to
  load this latest correction. The one daily `unevaluable` result came from a
  single SČVK interval created after the daily evaluation; read-only replay
  changes the result to `within_limit` when that interval is included.
  Stored daily results and emails were not changed. Decide separately whether
  and when late data should trigger a controlled daily re-evaluation.
- 2026-11-12: The second workstation restart loaded the corrected source.
  API/dashboard health stayed 200; a fresh quarter-hour job wrote zero active
  prediction alerts for the current target day. A read-only daily source
  check followed by an agent-owned recheck restored the one daily finding
  that the prior version had evicted. Both check kinds now appear in state.
  Eight older candidate delivery gaps remain for separate rule/history review.
- 2026-11-12: After workstation restart, API live/ready and dashboard health
  returned 200, the local-agent task returned 0, and the water agent recorded
  both quarter-hour and daily checks. Its admin projection loaded with four
  agents and the unauthenticated route returned 401. The first review found
  eight candidate missing-delivery records plus many informational unmatched
  events; these are not proof of undelivered email. It also exposed a summary
  bug: the prediction count included historical keys and bounded quarter-hour
  findings could displace the daily finding. Source and regression tests were
  corrected; 319 focused tests pass. Running API/scheduler processes still
  need to load the correction and produce a fresh post-fix cycle.
- 2026-11-11: The first water-consumption supervision source evaluates
  quarter-hour anomaly-alert evidence and stored daily limit results, writes
  bounded agent-owned state, and appears in the admin agent overview. It
  sends no email and does not change legacy alerts. Focused tests passed
  (318 at the initial integration checkpoint; later focused verification is
  recorded in the design). A read-only production-source preflight passed
  without printing operational data. Scheduler/API restart and post-run
  dashboard proof are still pending. See
  `../plans/monitoring/WATER_CONSUMPTION_SUPERVISION_AGENT_DESIGN_2026-11-11.md`.

## MSSQL-BACKUP-20261020 - Weekly SYSTEM task verified; restore proof pending

- 2026-10-20: Native full `COPY_ONLY`/`CHECKSUM` backup of the MSSQL database
  (current application objects all in `dbo`) produced backup set 22643.
  Independent copy, SHA-256, manifest and `msdb` checks passed at both
  `DBBACKUP1` and `DBBACKUP2`. The operator registered the Sunday 04:30
  companion SYSTEM task, but its initial process exited 1 after SQL Server
  completed backup set 22644. The server archive was reconciled into the
  local target; independent two-copy and catalog verification passed for
  set 22644. The operator retried the registered task at 09:47:53 on
  2026-10-20; Task Scheduler returned result 0, and independent verification
  passed for new set 22645 with two matching copies, backup checksum and
  catalog record. Post-migration manual set 22646 also passed independent
  two-copy/catalog verification. The script records a sanitized failure phase.
  Privileged `RESTORE VERIFYONLY` and an isolated restore test remain. See
  `../plans/database/MSSQLDATABASE_BACKUP_PLAN_2026-10-20.md`.

## QGIS-RETIREMENT-20261014 - Completed; historical preflight and handoff

- 2026-10-14 preflight: current database all-role search_path included qgis;
  two other databases have the same value. Read-only isolated simulation
  yielded zero unqualified qgis table resolutions. Guarded apply/rollback
  SQL was prepared under `artifacts/mereni/`. The app role lacks database-owner
  privileges; no persistent search_path or qgis schema change was made in
  this preflight. See
  `../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md`.
- 2026-10-14: operator applied the guarded SQL as PostgreSQL superuser and
  reported `expected_catalog_setting_present=true`. Independent fresh
  application-role connection confirms the default and effective path omit
  qgis, with zero unqualified qgis table resolutions; both other database
  settings retain qgis. API live/ready and dashboard health return HTTP 200.
  Existing pooled sessions may retain their old path until reconnect. Next:
  review runtime and final backup/audit before any separate qgis schema DDL.
- 2026-10-14 final gate: refreshed audit shows 32 qgis tables, zero FK/view/
  trigger/map dependencies or relation locks, and no current qgis-role
  connection. A new `before_qgis` archive is dual-verified, including all 32
  table definitions/data entries. Candidate explicit `RESTRICT` drop SQL is
  prepared under `artifacts/mereni/` but not executed. External QGIS clients
  cannot be ruled out locally; the legacy PHP map source has a separate DB
  connection and embedded credentials. Confirm external retirement and
  explicit destructive approval before any DDL; repeat backup if delayed.
- 2026-10-14 completed: user approved; fresh dual-verified backup and final
  audit passed. Explicit 32-table RESTRICT transaction removed qgis from
  PGDATABASE without CASCADE. New connection, post-drop audit, five water
  reference FKs, water/room reads, and API/dashboard health passed. Separate
  follow-up: embedded DB credentials in the historical PHP map source.

## SECURITY-DEPS-20261013 - One-package dependency remediation

- 2026-10-13: audit closed across the production and security lockfiles and
  all three local Python environments. Security-toolchain msgpack/urllib3
  and seven outdated PyCharm-venv packages were updated one at a time;
  broken Pandas metadata/code in the PyCharm venv was repaired with full
  original-directory retention. All five final audits report zero known
  findings; 249 focused tests pass. See
  `../plans/security/SECURITY_AUDIT_CLOSURE_20261013.md`.

- 2026-10-13: pip 26.2.1 deployed in production, security, and PyCharm venvs.
  Production installer verifier/bootstrap and security tooling lock/bootstrap
  pins updated. Full production lock and installed-environment audits now both
  report zero known vulnerabilities. Production services remained healthy
  without restart. PyCharm venv retains a pre-existing pandas/Streamlit
  dependency error; see `../plans/security/PIP_UPDATE_20261013.md`.

- 2026-10-13: Soup Sieve 2.9.1 production rollout verified after user-run
  elevated helper. Lock, installed environment, `pip check`, Beautiful Soup
  smoke, API/dashboard health, live audit, and first post-restart quarter-hour
  job pass. Production lock audit now has zero known findings. The separate
  installed-environment pip 26.1.2 finding remains (two records, one ID); see
  `../plans/security/SOUPSIEVE_UPDATE_20261013.md`.

- 2026-10-13: Soup Sieve 2.9.1 isolated candidate and rollback prepared.
  Candidate lock audit has zero known findings; Beautiful Soup smoke and 69
  web-search/SmartFuelPass tests pass. Production remains 2.8.4. Elevated
  dry-run returned `ready` and independent post-checks passed; apply is
  pending. The separate installed-environment pip finding remains. See
  `../plans/security/SOUPSIEVE_UPDATE_20261013.md`.

- 2026-10-13: AnyIO 4.14.2 production rollout verified after user-run
  elevated helper. Lock, installed environment, `pip check`, FastAPI smoke,
  API/dashboard health, and live audit pass for AnyIO. First scheduled
  post-deployment quarter-hour job succeeded at 13:46:22 Europe/Prague. Two
  lock findings remain in soupsieve; see
  `../plans/security/ANYIO_UPDATE_20261013.md`.

- 2026-10-13: AnyIO 4.14.2 isolated candidate and rollback prepared. Candidate
  lock audit clears both AnyIO findings; async/sync FastAPI smoke and 259
  focused tests pass. Production remains 4.13.0. Elevated dry-run returned
  `ready` and independent post-checks passed; apply is pending. See
  `../plans/security/ANYIO_UPDATE_20261013.md`.

- 2026-10-13: urllib3 2.8.0 production rollout verified after the user ran
  the elevated helper. Lock, installed environment, `pip check`, HTTP smoke,
  API/dashboard health, and live audit pass for urllib3. The first scheduled
  post-deployment quarter-hour job succeeded at 13:31:24 Europe/Prague. Four
  lock findings remain in anyio/soupsieve; see
  `../plans/security/URLLIB3_UPDATE_20261013.md`.

- 2026-10-13: urllib3 2.8.0 isolated candidate and rollback prepared. Loopback
  HTTP smoke and 21 focused tests pass; candidate lock audit clears all three
  urllib3 findings. First elevated dry run failed on a corrected PowerShell
  quoting issue; second and third dry runs exposed an overly strict Windows
  venv process-tree check. All stopped before any change; the guard now checks
  launcher/interpreter pairs and protected Caddy wrappers. Production remains
  2.7.0; the fourth elevated dry run returned `ready`, and three-service
  maintenance is pending. See
  `../plans/security/URLLIB3_UPDATE_20261013.md`.

- 2026-10-13: GitPython 3.1.62 production rollout verified after user-run
  elevated helper and brief dashboard restart. Production lock, `pip check`,
  Streamlit integration, API/dashboard health, and live audit pass for this
  package; the first post-deployment quarter-hour scheduler job succeeded.
  Seven findings remain in three other locked packages; see
  `../plans/security/GITPYTHON_UPDATE_20261013.md`.

- 2026-10-13: GitPython 3.1.62 isolated candidate ready; Streamlit integration
  smoke and candidate lock audit pass for this package. Exact rollback and
  offline dashboard-only deployment helper prepared. Production remains
  3.1.50; see `../plans/security/GITPYTHON_UPDATE_20261013.md`.

- 2026-10-13: Pillow 12.3.0 production rollout verified after user-run elevated
  helper and brief dashboard restart. Production lock, image/PDF integration,
  API/dashboard health and live audit pass for Pillow. Continue with the next
  dependency as a separate item; see
  `../plans/security/PILLOW_UPDATE_20261013.md`.

- 2026-10-13: Pillow 12.3.0 isolated candidate and rollback prepared; targeted
  image/PDF/dashboard smoke and elevated dry-run passed. Apply UAC was canceled
  before any production change. Resume this single-package rollout when the
  Windows elevation prompt can be accepted; see
  `../plans/security/PILLOW_UPDATE_20261013.md`.

- 2026-10-13: pypdf 6.19.0 deployed and verified after a brief dashboard
  restart. Production lock, pip check, and synthetic invoice PDF pass; the
  live audit has zero pypdf findings. Continue with the next package as a
  separate controlled change; see `../plans/security/PYPDF_UPDATE_20261013.md`.

## SCHEMA-CONSISTENCY-001 - Application schemas and qgis retirement

- CURRENT 2026-10-14: weekly PGDATABASE custom-format backup is active under
  SYSTEM, and a separate `before_qgis` archive is verified in both configured
  locations. A selective restore of 64 `evidence.vodomery_identifikace`
  rows into an isolated database passed; the test database was removed.
  Fresh read-only qgis audit found zero external catalog/FK/view/trigger/map
  dependencies, while the current database still includes qgis in its
  `search_path`. Remove that configuration, verify new runtime connections,
  and refresh the backup immediately before any later schema-removal DDL.
  See `../plans/database/PGDATABASE_BACKUP_PLAN_2026-10-14.md` and
  `../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md`.

- CURRENT 2026-10-12 19:16 Prague: reference flag true after accepted 64-key
  preflight and external .env backup. First scheduled water import and complete
  quarter-hour job succeeded. Read-only live-cycle proof passed all seven
  checks: sync revision 2, 64 accepted keys, five validated live FK contracts,
  measurement rows not lower than baseline. Scheduler running PID 19308;
  API healthy PID 13792 (persistent exec session 57787; no Ctrl+C), dashboard
  and Caddy retained. qgis schema retirement remains separate.

- CURRENT 2026-10-12: scheduler-only start explicitly authorized; Windows UAC
  cancelled before helper execution. No new start evidence/heartbeat, no process
  action. Authorization persists, OS visibility clarification pending. Reference
  activation still false; no approved env change. Resume controlled start with
  fresh one-tree/heartbeat/listener checks; do not reuse old stop proof afterward.

- CURRENT 2026-10-12 16:43 Europe/Prague: approved FK migration completed.
  Five new FKs valid, all old removed, zero orphans, counts/column contracts
  unchanged; reference/owner/grants verified, qgis registry 59 rows retained.
  Evidence views/29 map sources readable. Activation false, no process restart.
  Next prepare activation and separate restart/start approvals; actual import
  and checkpoint proof still pending. Final evidence in production runbook.

- CURRENT 2026-10-12 16:39 Europe/Prague: fourth approved old FK removal on
  vodomery_expected_zero committed and independently verified. All five new
  FKs valid, one old FK remains; all counts unchanged, qgis registry 59 rows
  retained. Reference 64 keys/revision 1, activation false, no restart.
  Next separate approval: DROP original alert-rules FK, then readonly postflight.

- CURRENT 2026-10-12 16:37 Europe/Prague: third approved old FK removal on
  vodomery_anomaly_events committed and independently verified. All five new
  FKs valid, two old FKs remain; all counts unchanged, qgis registry 59 rows
  retained. Reference 64 keys/revision 1, activation false, no restart.
  Next separate approval: DROP original expected-zero FK.

- CURRENT 2026-10-12 16:35 Europe/Prague: second approved old FK removal on
  vodomery_anomaly_profiles committed and independently verified. All five new
  FKs valid, three old FKs remain; all counts unchanged, qgis registry 59 rows
  retained. Reference 64 keys/revision 1, activation false, no restart.
  Pending UAC invocation completed; next approval: DROP original events FK.

- CURRENT 2026-10-12 15:45 Europe/Prague: first approved old FK removal on
  Mereni_vodomery_vse committed and independently verified. All five new FKs
  valid, four old FKs remain; all counts unchanged, qgis water table 59 rows
  retained. Reference 64 keys/revision 1, activation false, no restart.
  Next separate approval: DROP original FK on vodomery_anomaly_profiles.

- CURRENT 2026-10-12 15:42 Europe/Prague: final approved validation on
  vodomery_alert_rules committed and independently verified. New FKs 5/5,
  validated 5/5, old FKs 5/5; all counts unchanged. Reference 64 keys/revision 1,
  activation false, no restart. Next separate approval: DROP original FK on
  Mereni_vodomery_vse, keeping validated new FK and all data/qgis objects.

- CURRENT 2026-10-12 15:38 Europe/Prague: approved validation on
  vodomery_expected_zero committed and independently verified. New FKs 5/5,
  validated 4/5, old FKs 5/5; all counts unchanged, expected-zero 5.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: VALIDATE on vodomery_alert_rules, retaining old FK.

- CURRENT 2026-10-12 15:34 Europe/Prague: approved validation on
  vodomery_anomaly_events committed and independently verified. New FKs 5/5,
  validated 3/5, old FKs 5/5; all counts unchanged, events 200596.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: VALIDATE on vodomery_expected_zero, retaining old FK.

- CURRENT 2026-10-12 15:32 Europe/Prague: approved validation on
  vodomery_anomaly_profiles committed and independently verified. New FKs 5/5,
  validated 2/5, old FKs 5/5; all counts unchanged, profiles 189000.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: VALIDATE on vodomery_anomaly_events, retaining old FK.

- CURRENT 2026-10-12 15:29 Europe/Prague: approved validation on
  Mereni_vodomery_vse committed and independently verified. New FKs 5/5,
  validated 1/5, old FKs 5/5; all counts unchanged, measurements 2610286.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: VALIDATE on vodomery_anomaly_profiles, retaining old FK.

- CURRENT 2026-10-12 15:27 Europe/Prague: fifth approved reference FK on
  vodomery_alert_rules committed and independently verified. ADD phase complete:
  new FKs 5/5, validated 0/5, old FKs 5/5; all row counts unchanged.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: VALIDATE on Mereni_vodomery_vse, retaining old FK; locks/limits
  and evidence recorded in production runbook.

- CURRENT 2026-10-12 15:25 Europe/Prague: fourth approved reference FK on
  vodomery_expected_zero committed and independently verified. New FKs 4/5,
  validated 0/5, old FKs 5/5; all row counts unchanged, expected-zero 5.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: ADD NOT VALID on vodomery_alert_rules with old FK retained.
  Proofs and lock/timeout limits recorded in production runbook.

- CURRENT 2026-10-12 15:23 Europe/Prague: third approved reference FK on
  vodomery_anomaly_events committed and independently verified. New FKs 3/5,
  validated 0/5, old FKs 5/5; all row counts unchanged, events 200596.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: ADD NOT VALID on vodomery_expected_zero with old FK retained.
  Proofs and lock/timeout limits recorded in production runbook.

- CURRENT 2026-10-12 15:19 Europe/Prague: second approved reference FK on
  vodomery_anomaly_profiles committed and independently verified. New FKs 2/5,
  validated 0/5, old FKs 5/5; all row counts unchanged, profiles 189000.
  Reference 64 keys/revision 1, activation false, no restart. Next separate
  approval: ADD NOT VALID on vodomery_anomaly_events with old FK retained.
  Proofs and lock/timeout limits recorded in production runbook.

- CURRENT 2026-10-12 15:12 Europe/Prague: first approved reference FK added
  to Mereni_vodomery_vse and readonly verified. New FKs 1/5, validated 0/5,
  old FKs 5/5; all consumer counts unchanged, reference 64 keys/revision 1.
  Activation false, no scheduler restart. Next separate approval: ADD NOT VALID
  FK on vodomery_anomaly_profiles, retaining old FK; locks/limits in runbook.

- CURRENT 2026-10-12 15:04 Europe/Prague: approved production create-fill
  committed and independently verified. Two local tables, 64 keys/one state row,
  revision 1; columns/hash/owner/grants/PUBLIC revoke pass. Five consumer row
  counts and original FKs unchanged, new FKs absent. Activation false, scheduler
  remains absent. Next approval: add first NOT VALID reference FK on measurement
  table, with explained automatic locks. Commit/postflight artifacts recorded
  in ../plans/database/VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md.

- CURRENT 2026-10-12: create-fill explicitly approved but not executed. Windows
  UAC cancelled elevated launcher; no migration journal. Normal-session fallback
  refused unreadable process identities before DB writes. Both targets absent
  in readonly check. Await OS elevation visibility clarification; authorization
  persists and live-stop guard must remain intact. FK operations not started.

- CURRENT 2026-10-12 14:40 Europe/Prague: approved stop/backup scope completed.
  Scheduler already absent (fresh elevated double verification, no kill, prior
  exit cause unknown); API/dashboard/Caddy retained. Full fresh backup verified,
  343023403 bytes, full decode/checksum/owners/ACL/sequences retained. After-backup
  preflight ready; no DDL/DML/FK/activation/restart. Next separate approval:
  create-fill two local tables/64 keys/state row with reviewed owner/grants.
  Evidence/runbook: ../plans/database/VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 step 5 prepared/preflight ready,
  production apply not executed. Gated per-operation helper, 68 tests and
  isolated forward/rollback roundtrip passed. 64 source/59 legacy keys covered,
  original five FKs valid; target tables absent. Backup preflight passed, fresh
  backup pending. Scheduler running; next separate approval is scheduler-only
  stop. Ownership equals runtime, so least-grant policy cannot deny owner rights.
  Review: ../plans/database/VODOMERY_LOCAL_REFERENCE_PRODUCTION_RUNBOOK.md.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 step 4 source candidate complete:
  guarded import/manual/derived writers, new ORM targets and disabled opt-in.
  446 regression tests passed, direct MSSQL/foreign source 64-key equality,
  actual existing privileges audited. New target ownership/ACL remain step-5
  gates. 15-file candidate manifest saved; no activation/restart/production
  DDL/DML. Next step 5 concrete controlled migration review and approvals.
  See ../plans/database/VODOMERY_LOCAL_REFERENCE_INTEGRATION.md.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 step 3 complete. Caller-owned
  reference_store adapter verified: 41 unit tests, 21 rollback-only DB checks,
  actual two-client stale-writer rejection and winner verification. Separate
  synthetic concurrency schema/tables removed after user approval; cleanup
  verified. Production unchanged. Next step 4 runtime/ORM/source/privilege
  integration; step 5 production fill/ACL/backup/apply gates remain separate.
  Details: ../plans/database/VODOMERY_LOCAL_REFERENCE_REHEARSAL.md.

- CURRENT 2026-10-12: explicitly approved isolated VODOMERY-REFERENCE-001 FK
  rehearsal completed, 13 checks passed. Test transaction rolled back and test
  schema absence verified. Evidence: artifacts/mereni/vodomery_reference_pg_rehearsal_20261012.json.
  Step 3 FK/retention/backfill/rollback complete; sync-state DB adapter and
  actual two-client concurrency proof remain. No production/runtime change.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 step 3 local helpers/tests and
  synthetic CLI smoke prepared/passed. SQL candidates protected; no deployment
  or DB write. Proposed rollback-only synthetic rehearsal in gis_rehearsal_20261008
  requires explicit target confirmation. Step 3 actual PG/rollback/concurrency
  evidence pending. See ../plans/database/VODOMERY_LOCAL_REFERENCE_REHEARSAL.md.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 design step 2 closed. User explicitly
  approved all-five ON DELETE/UPDATE RESTRICT actions and controlled renaming;
  DEC-180 and ../plans/database/VODOMERY_LOCAL_REFERENCE_CONTRACT.md updated.
  Next: step 3 local helpers/dry-run/tests. No production migration/deployment
  authorized by this contract approval. Earlier pending-action bullets are history.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 step 2 contract v1 prepared at
  ../plans/database/VODOMERY_LOCAL_REFERENCE_CONTRACT.md. Proposed five
  ON DELETE/UPDATE RESTRICT FKs await user decision; step 2 not accepted yet.
  Source review identified unknown-key filtering with MAX(source_recid)
  progress; planned guard rejects import before commit to avoid skipping rows.
  No DB/runtime/code mutation. Next: FK-action decision then step 3 helpers/tests.

- CURRENT 2026-10-12: VODOMERY-REFERENCE-001 local PostgreSQL reference direction
  accepted and documented in ../plans/database/VODOMERY_LOCAL_REFERENCE_PLAN.md
  (DEC-179). Step 1 read-only baseline complete: 64 valid distinct source keys,
  compatible varchar(250) reference columns, proposed table absent. Next: step 2
  table/sync/FK-action contract, followed by complete runtime-writer review.
  identifikace progressively denotes a consumption point; future physical-device
  assignments are temporal and separate. No implementation/migration/drop executed
  or authorized by saving the plan. Scheduler remains running. Evidence:
  artifacts/mereni/vodomery_reference_preflight_20261012.json.

- 2026-10-12 09:44:16: mssql.Zarizeni_vodomery FK candidate assessed.
  All current keys covered, 64 unique identifiers, but object is ogr_fdw
  foreign table and cannot be direct PostgreSQL FK target. Local reference-key
  table/synchronization remains a design option, not approved implementation.
  Evidence: artifacts/mereni/qgis_fk_mssql_candidate_20261012.json.

- 2026-10-12 09:21:24: user-confirmed water-meter read logic through
  evidence."v_VODOMĚRY" verified without qgis dependencies. All 59 qgis keys
  covered by 64 unique view keys; zero missing references in five FK tables.
  Five historical physical qgis FKs remain; decide integrity/retirement policy
  without automatically moving qgis registry or changing the current view.
  Evidence: artifacts/mereni/qgis_vodomery_view_coverage_20261012.json.

- CURRENT 2026-10-12: user confirms restored dashboard maps display correctly.
  qgis retirement read-only audit complete: five monitoring FKs to
  qgis."vodoměry" (2999246 referencing rows), qgis in DB search_path,
  32 tables needing disposition; 15/25 paired nonspatial projections differ,
  seven tables without same-name evidence counterpart. Current map sources
  and reviewed views/functions have no discovered qgis link. No migration/drop.
  Report: ../plans/database/QGIS_RETIREMENT_AUDIT_2026-10-12.md.
  Next: registry/FK preservation decision, runtime FK-drop helper review,
  table dispositions and external-client validation. Scheduler remains running.

- CURRENT 2026-10-12 08:42:44 Europe/Prague: approved scheduler-only start
  verified with fresh heartbeat, one scheduler tree, API/dashboard/Caddy
  retained. Evidence: artifacts/mereni/gis_scheduler_start_20261012_064244_682.json.
  GIS restoration complete: geometry 66/66, indexes 9/9, triggers 4/4, views
  20/20; read-only data/ACL/map-source checks passed. Browser map/filter visual
  validation and separate schema/qgis retirement work remain. Old stop evidence
  is invalid after runtime startup. Earlier stopped-runtime bullets are history.

- CURRENT 2026-10-12 08:41:03 Europe/Prague: production GIS DB restoration
  complete: geometry 66/66 (4620 exact rows), indexes 9/9, triggers 4/4,
  views 20/20. Independent ordinary-account definitions/owner/ACL/nonspatial
  verification passed; all 29 configured map sources produced valid drawable
  GeoJSON (1303 geometries), 20 full view read checks passed. Evidence:
  artifacts/mereni/gis_final_readonly_verified_20261012.json and
  artifacts/mereni/gis_views_maps_readonly_verified_20261012.json.
  Scheduler remains stopped; separate start approval and dashboard browser
  map/filter visual proof pending. qgis retirement remains separate work.
  Earlier incomplete recovery progress below is historical.

- CURRENT 2026-10-12 08:38:25 Europe/Prague: nineteenth view evidence.v_MANOMETRY
  committed and verified including owner/ACL. Geometry 66/66, indexes 9/9,
  triggers 4/4; views 19/20, remaining 1. Evidence:
  artifacts/mereni/gis_apply_view_manometry_20261012_approved.jsonl.
  Last revize.v_mapa_terminy_zarizeni apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:37:32 Europe/Prague: eighteenth view
  monitoring.posledni_mereni_manometry committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 18/20, remaining 2. Evidence:
  artifacts/mereni/gis_apply_view_posledni_mereni_manometry_20261012_approved.jsonl.
  Next evidence.v_MANOMETRY apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:36:32 Europe/Prague: seventeenth view
  evidence."v_ZÁVORY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 17/20, remaining 3. Evidence:
  artifacts/mereni/gis_apply_view_zavory_20261012_approved.jsonl.
  Next monitoring.posledni_mereni_manometry apply unapproved. Scheduler
  stopped; fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:35:43 Europe/Prague: sixteenth view
  evidence."v_ZDVIHACÍ PLOŠINY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 16/20, remaining 4. Evidence:
  artifacts/mereni/gis_apply_view_zdvihaci_plosiny_20261012_approved.jsonl.
  Next evidence."v_ZÁVORY" apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:34:50 Europe/Prague: fifteenth view
  evidence."v_VÝTAHY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 15/20, remaining 5. Evidence:
  artifacts/mereni/gis_apply_view_vytahy_20261012_approved.jsonl.
  Next evidence."v_ZDVIHACÍ PLOŠINY" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:34:00 Europe/Prague: fourteenth view evidence.v_VZT
  committed and verified including owner/ACL. Geometry 66/66, indexes 9/9,
  triggers 4/4; views 14/20, remaining 6. Evidence:
  artifacts/mereni/gis_apply_view_vzt_20261012_approved.jsonl.
  Next evidence."v_VÝTAHY" apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:33:05 Europe/Prague: thirteenth view
  evidence."v_VODOMĚRY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 13/20, remaining 7. Evidence:
  artifacts/mereni/gis_apply_view_vodomery_20261012_approved.jsonl.
  Next evidence.v_VZT apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:32:07 Europe/Prague: twelfth view
  evidence."v_TLAKOVÉ NÁDOBY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 12/20, remaining 8. Evidence:
  artifacts/mereni/gis_apply_view_tlakove_nadoby_20261012_approved.jsonl.
  Next evidence."v_VODOMĚRY" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:31:05 Europe/Prague: eleventh view
  evidence."v_SPALINOVÉ CESTY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 11/20, remaining 9. Evidence:
  artifacts/mereni/gis_apply_view_spalinove_cesty_20261012_approved.jsonl.
  Next evidence."v_TLAKOVÉ NÁDOBY" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:30:04 Europe/Prague: tenth view
  evidence."v_SEKČNÍ VRATA" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 10/20, remaining 10. Evidence:
  artifacts/mereni/gis_apply_view_sekcni_vrata_20261012_approved.jsonl.
  Next evidence."v_SPALINOVÉ CESTY" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:29:06 Europe/Prague: ninth view
  evidence."v_RYCHLOBĚŽNÉ ROLETY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 9/20, remaining 11. Evidence:
  artifacts/mereni/gis_apply_view_rychlobezne_rolety_20261012_approved.jsonl.
  Next evidence."v_SEKČNÍ VRATA" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:28:17 Europe/Prague: eighth view
  evidence."v_PLYNOVÁ ZAŘÍZENÍ" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 8/20, remaining 12. Evidence:
  artifacts/mereni/gis_apply_view_plynova_zarizeni_20261012_approved.jsonl.
  Next evidence."v_RYCHLOBĚŽNÉ ROLETY" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:27:28 Europe/Prague: seventh view
  evidence."v_PLYNOMĚRY" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 7/20, remaining 13. Evidence:
  artifacts/mereni/gis_apply_view_plynomery_20261012_approved.jsonl.
  Next evidence."v_PLYNOVÁ ZAŘÍZENÍ" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:26:38 Europe/Prague: sixth view
  evidence.v_PATRA_GEOMETRY committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 6/20, remaining 14. Evidence:
  artifacts/mereni/gis_apply_view_patra_geometry_20261012_approved.jsonl.
  Next evidence."v_PLYNOMĚRY" apply unapproved. Scheduler stopped; fresh
  backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:25:43 Europe/Prague: fifth view evidence.v_KLIMATIZACE
  committed and verified including owner/ACL. Geometry 66/66, indexes 9/9,
  triggers 4/4; views 5/20, remaining 15. Evidence:
  artifacts/mereni/gis_apply_view_klimatizace_20261012_approved.jsonl.
  Next evidence.v_PATRA_GEOMETRY apply unapproved. Scheduler stopped; fresh
  backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:24:23 Europe/Prague: fourth view evidence.v_KALORIMETRY
  committed and verified including owner/ACL. Geometry 66/66, indexes 9/9,
  triggers 4/4; views 4/20, remaining 16. Evidence:
  artifacts/mereni/gis_apply_view_kalorimetry_20261012_approved.jsonl.
  Next evidence.v_KLIMATIZACE apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:23:32 Europe/Prague: third view evidence.v_HYDRANTY
  committed and verified including owner/ACL. Geometry 66/66, indexes 9/9,
  triggers 4/4; views 3/20, remaining 17. Evidence:
  artifacts/mereni/gis_apply_view_hydranty_20261012_approved.jsonl.
  Next evidence.v_KALORIMETRY apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:22:42 Europe/Prague: second view
  evidence."v_HASÍCÍ PŘÍSTROJE" committed and verified including owner/ACL.
  Geometry 66/66, indexes 9/9, triggers 4/4; views 2/20, remaining 18. Evidence:
  artifacts/mereni/gis_apply_view_hasici_pristroje_20261012_approved.jsonl.
  Next evidence.v_HYDRANTY apply unapproved. Scheduler stopped; fresh backup
  retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:21:38 Europe/Prague: first view evidence."v_DVEŘE"
  committed and verified including owner/ACL. Geometry 66/66, indexes 9/9,
  triggers 4/4; views 1/20, remaining 19. Evidence:
  artifacts/mereni/gis_apply_view_dvere_20261012_approved.jsonl.
  Next evidence."v_HASÍCÍ PŘÍSTROJE" apply unapproved. Scheduler stopped;
  fresh backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:20:33 Europe/Prague: last missing GIS trigger
  trg_recompute_network_potrubi committed and verified. Geometry 66/66,
  indexes 9/9, triggers 4/4; remaining 20 views. Evidence:
  artifacts/mereni/gis_apply_trigger_recompute_network_20261012_approved.jsonl.
  First view evidence."v_DVEŘE" apply unapproved; owner/ACL preservation
  required. Scheduler stopped; fresh backup retained. Earlier progress is history.

- CURRENT 2026-10-12 08:18:37 Europe/Prague: third missing GIS trigger
  trg_recompute_topeni_from_topeni_potrubi committed and verified.
  Geometry 66/66, indexes 9/9; remaining 1 trigger / 20 views. Evidence:
  artifacts/mereni/gis_apply_trigger_recompute_topeni_20261012_approved.jsonl.
  Last trigger trg_recompute_network_potrubi on evidence.vodovodni_potrubi
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier progress below is historical.

- CURRENT 2026-10-12 08:17:33 Europe/Prague: second missing GIS trigger
  trg_fill_topeni_potrubi committed and verified. Geometry 66/66, indexes 9/9;
  remaining 2 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_trigger_fill_topeni_20261012_approved.jsonl.
  Next trg_recompute_topeni_from_topeni_potrubi on evidence.topeni_potrubi
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier progress below is historical.

- CURRENT 2026-10-12 08:16:40 Europe/Prague: first missing GIS trigger
  set_nodes_plynovodni_potrubi_trg committed and verified. Geometry 66/66,
  indexes 9/9; remaining 3 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_trigger_set_nodes_plyn_20261012_approved.jsonl.
  Next trg_fill_topeni_potrubi on evidence.topeni_potrubi apply unapproved.
  Scheduler stopped; fresh backup retained. Earlier progress is historical.

- CURRENT 2026-10-12 08:15:28 Europe/Prague: last dependency index
  qgis."idx_vodoměry_geom" committed and verified. Geometry complete 66/66,
  indexes complete 9/9; remaining 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_qgis_vodomery_20261012_approved.jsonl.
  First trigger set_nodes_plynovodni_potrubi_trg on evidence.plynovodni_potrubi
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier progress below is historical.

- CURRENT 2026-10-12 08:14:34 Europe/Prague: eighth dependency index
  qgis."idx_plynoměry_geom" committed and verified. Geometry complete 66/66;
  remaining 1 index / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_qgis_plynomery_20261012_approved.jsonl.
  Last index qgis."idx_vodoměry_geom" apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:13:45 Europe/Prague: seventh dependency index
  qgis.idx_manometry_geom committed and verified. Geometry complete 66/66;
  remaining 2 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_qgis_manometry_20261012_approved.jsonl.
  Next qgis."idx_plynoměry_geom" apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:12:57 Europe/Prague: sixth dependency index
  qgis.idx_kalorimetry_geom committed and verified. Geometry complete 66/66;
  remaining 3 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_qgis_kalorimetry_20261012_approved.jsonl.
  Next qgis.idx_manometry_geom apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:12:07 Europe/Prague: fifth dependency index
  evidence.vodovodni_uzly_geom_idx committed and verified. Geometry
  complete 66/66; remaining 4 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_vodovodni_uzly_20261012_approved.jsonl.
  Next qgis.idx_kalorimetry_geom apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:11:19 Europe/Prague: fourth dependency index
  evidence.vodovodni_potrubi_geom_idx committed and verified. Geometry
  complete 66/66; remaining 5 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_vodovodni_potrubi_20261012_approved.jsonl.
  Next evidence.vodovodni_uzly_geom_idx apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:09:21 Europe/Prague: third dependency index
  evidence.topeni_potrubi_geom_gix committed and verified. Geometry
  complete 66/66; remaining 6 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_topeni_potrubi_20261012_approved.jsonl.
  Next evidence.vodovodni_potrubi_geom_idx apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:07:25 Europe/Prague: second dependency index
  evidence.plynovodni_potrubi_geom_idx committed and verified. Geometry
  complete 66/66; remaining 7 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_plynovodni_potrubi_20261012_approved.jsonl.
  Next evidence.topeni_potrubi_geom_gix apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:06:29 Europe/Prague: first dependency index
  evidence.radiatory_geom_gix committed and verified. Geometry complete 66/66;
  dependencies remaining 8 indexes / 4 triggers / 20 views. Evidence:
  artifacts/mereni/gis_apply_index_radiatory_20261012_approved.jsonl.
  Next evidence.plynovodni_potrubi_geom_idx apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier progress below is historical.

- CURRENT 2026-10-12 08:05:26 Europe/Prague: geometry phase complete 66/66;
  all 4620 rows independently verified against source, nonspatial checks pass.
  Evidence: artifacts/mereni/gis_all_geometry_verified_20261012.json.
  Last approved evidence.vodovodni_potrubi committed; trg_set_nodes restored.
  Dependency preflight passed: 9 indexes, 4 triggers, 20 views pending.
  First evidence.radiatory_geom_gix object apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier geometry progress is historical.

- CURRENT 2026-10-12 08:03:33 Europe/Prague: approved evidence.plynovodni_uzly
  committed and verified, 73 rows; both approved triggers restored to exact
  prior states before commit. Geometry progress 65/66. Evidence:
  artifacts/mereni/gis_apply_plynovodni_uzly_20261012_approved.jsonl.
  Last evidence.vodovodni_potrubi preflight passed (253 rows), requires
  temporary disable/exact restore of trg_set_nodes. Specific apply unapproved.
  Scheduler stopped; fresh verified backup retained. Earlier progress is history.

- CURRENT 2026-10-12 08:02:39 Europe/Prague: approved evidence.plynovodni_potrubi
  committed and verified, 47 rows; trg_recompute_network_plyn_potrubi restored
  to prior state before commit. Geometry progress 64/66. Evidence:
  artifacts/mereni/gis_apply_plynovodni_potrubi_20261012_approved.jsonl.
  Next evidence.plynovodni_uzly preflight passed (73 rows); temporary disable
  and exact restore required for trg_recompute_network_plyn_uzly and
  trg_recompute_plynova_zarizeni_from_uzly. Specific apply unapproved.
  Scheduler stopped; fresh verified backup retained. Earlier progress is history.

- CURRENT 2026-10-12 08:01:40 Europe/Prague: approved qgis."vodovodní uzávěry"
  committed and verified, 101 rows, no trigger disabled; progress 63/66.
  Evidence: artifacts/mereni/gis_apply_qgis_vodovodni_uzavery_20261012_approved.jsonl.
  Next evidence.plynovodni_potrubi preflight passed (47 rows); requires
  temporary disable/exact restore of trg_recompute_network_plyn_potrubi
  within the transaction. Specific apply unapproved. Scheduler stopped;
  fresh verified backup retained. Earlier geometry progress is historical.

- CURRENT 2026-10-12 08:00:44 Europe/Prague: approved qgis."vodovod SČVK"
  committed and verified, 1052 rows, no trigger disabled; progress 62/66.
  Evidence: artifacts/mereni/gis_apply_qgis_vodovod_scvk_20261012_approved.jsonl.
  Next qgis."vodovodní uzávěry" preflight passed (101 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:59:53 Europe/Prague: approved qgis.vodovod committed
  and verified, 123 rows, no trigger disabled; progress 61/66.
  Evidence: artifacts/mereni/gis_apply_qgis_vodovod_20261012_approved.jsonl.
  Next qgis."vodovod SČVK" preflight passed (1052 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:58:43 Europe/Prague: approved qgis."vodoměry"
  committed and verified, 59 rows, no trigger disabled; progress 60/66.
  Evidence: artifacts/mereni/gis_apply_qgis_vodomery_20261012_approved.jsonl.
  Next qgis.vodovod preflight passed (123 rows, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:57:51 Europe/Prague: approved qgis."plynovod GASNET"
  committed and verified, 79 rows, no trigger disabled; progress 59/66.
  Evidence: artifacts/mereni/gis_apply_qgis_plynovod_gasnet_20261012_approved.jsonl.
  Next qgis."vodoměry" preflight passed (59 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:55:37 Europe/Prague: approved qgis.plynovod committed
  and verified, 12 rows, no trigger disabled; progress 58/66.
  Evidence: artifacts/mereni/gis_apply_qgis_plynovod_20261012_approved.jsonl.
  Next qgis."plynovod GASNET" preflight passed (79 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:55:01 Europe/Prague: approved qgis."plynoměry"
  committed and verified, 28 rows, no trigger disabled; progress 57/66.
  Evidence: artifacts/mereni/gis_apply_qgis_plynomery_20261012_approved.jsonl.
  Next qgis.plynovod preflight passed (12 rows, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:54:10 Europe/Prague: approved qgis.manometry committed
  and verified, three rows, no trigger disabled; progress 56/66.
  Evidence: artifacts/mereni/gis_apply_qgis_manometry_20261012_approved.jsonl.
  Next qgis."plynoměry" preflight passed (28 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:53:34 Europe/Prague: approved qgis.kalorimetry
  committed and verified, 14 rows, no trigger disabled; progress 55/66.
  Evidence: artifacts/mereni/gis_apply_qgis_kalorimetry_20261012_approved.jsonl.
  Next qgis.manometry preflight passed (three rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:52:50 Europe/Prague: approved qgis."ZÁVORY" committed
  and verified, five rows, no trigger disabled; progress 54/66.
  Evidence: artifacts/mereni/gis_apply_qgis_zavory_20261012_approved.jsonl.
  Next qgis.kalorimetry preflight passed (14 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:52:15 Europe/Prague: approved qgis."VÝTAHY" committed
  and verified, two rows, no trigger disabled; progress 53/66.
  Evidence: artifacts/mereni/gis_apply_qgis_vytahy_20261012_approved.jsonl.
  Next qgis."ZÁVORY" preflight passed (five rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:51:39 Europe/Prague: approved qgis.VZT committed
  and verified, one row, no trigger disabled; progress 52/66.
  Evidence: artifacts/mereni/gis_apply_qgis_vzt_20261012_approved.jsonl.
  Next qgis."VÝTAHY" preflight passed (two rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:51:04 Europe/Prague: approved qgis.SWITCHE empty-table
  geometry column committed and verified, no trigger disabled; progress 51/66.
  Evidence: artifacts/mereni/gis_apply_qgis_switche_20261012_approved.jsonl.
  Next qgis.VZT preflight passed (one row, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:48:21 Europe/Prague: approved qgis."SPALINOVÉ CESTY"
  committed and verified, four rows, no trigger disabled; progress 50/66.
  Evidence: artifacts/mereni/gis_apply_qgis_spalinove_cesty_20261012_approved.jsonl.
  Next qgis.SWITCHE preflight passed (empty table, no trigger to disable);
  column-only apply unapproved. Scheduler stopped; fresh backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:47:36 Europe/Prague: approved qgis."SEKČNÍ VRATA"
  committed and verified, two rows, no trigger disabled; progress 49/66.
  Evidence: artifacts/mereni/gis_apply_qgis_sekcni_vrata_20261012_approved.jsonl.
  Next qgis."SPALINOVÉ CESTY" preflight passed (four rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:46:54 Europe/Prague: approved qgis."RYCHLOBĚŽNÉ ROLETY"
  committed and verified, two rows, no trigger disabled; progress 48/66.
  Evidence: artifacts/mereni/gis_apply_qgis_rychlobezne_rolety_20261012_approved.jsonl.
  Next qgis."SEKČNÍ VRATA" preflight passed (two rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:46:18 Europe/Prague: approved qgis."ROZVODOVÉ SKŘÍNĚ"
  committed and verified, four rows, no trigger disabled; progress 47/66.
  Evidence: artifacts/mereni/gis_apply_qgis_rozvodove_skrine_20261012_approved.jsonl.
  Next qgis."RYCHLOBĚŽNÉ ROLETY" preflight passed (two rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:45:33 Europe/Prague: approved qgis."RADIÁTORY"
  committed and verified, 39 rows, no trigger disabled; progress 46/66.
  Evidence: artifacts/mereni/gis_apply_qgis_radiatory_20261012_approved.jsonl.
  Next qgis."ROZVODOVÉ SKŘÍNĚ" preflight passed (four rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:44:52 Europe/Prague: approved qgis.RACKY committed
  and verified, three rows, no trigger disabled; progress 45/66.
  Evidence: artifacts/mereni/gis_apply_qgis_racky_20261012_approved.jsonl.
  Next qgis."RADIÁTORY" preflight passed (39 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:44:15 Europe/Prague: approved qgis."PRONÁJEM"
  committed and verified, 113 rows, no trigger disabled; progress 44/66.
  Evidence: artifacts/mereni/gis_apply_qgis_pronajem_20261012_approved.jsonl.
  Next qgis.RACKY preflight passed (three rows, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:43:22 Europe/Prague: approved qgis."PLYNOVÁ ZAŘÍZENÍ"
  committed and verified, six rows, no trigger disabled; progress 43/66.
  Evidence: artifacts/mereni/gis_apply_qgis_plynova_zarizeni_20261012_approved.jsonl.
  Next qgis."PRONÁJEM" preflight passed (113 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:42:46 Europe/Prague: approved qgis."OPTICKÉ VANY"
  committed and verified, five rows, no trigger disabled; progress 42/66.
  Evidence: artifacts/mereni/gis_apply_qgis_opticke_vany_20261012_approved.jsonl.
  Next qgis."PLYNOVÁ ZAŘÍZENÍ" preflight passed (six rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:41:45 Europe/Prague: approved qgis."MÍSTNOSTI"
  committed and verified, 113 rows, no trigger disabled; progress 41/66.
  Evidence: artifacts/mereni/gis_apply_qgis_mistnosti_20261012_approved.jsonl.
  Next qgis."OPTICKÉ VANY" preflight passed (five rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:40:49 Europe/Prague: approved qgis."MAR SKŘÍNĚ"
  committed and verified, two rows, no trigger disabled; progress 40/66.
  Evidence: artifacts/mereni/gis_apply_qgis_mar_skrine_20261012_approved.jsonl.
  Next qgis."MÍSTNOSTI" preflight passed (113 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:40:05 Europe/Prague: approved qgis."MAR CPU a převodníky"
  empty-table geometry column committed and verified, no trigger disabled;
  progress 39/66. Evidence:
  artifacts/mereni/gis_apply_qgis_mar_cpu_20261012_approved.jsonl.
  Next qgis."MAR SKŘÍNĚ" preflight passed (two rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:39:24 Europe/Prague: approved qgis.KLIMATIZACE
  committed and verified, two rows, no trigger disabled; progress 38/66.
  Evidence: artifacts/mereni/gis_apply_qgis_klimatizace_20261012_approved.jsonl.
  Next qgis."MAR CPU a převodníky" preflight passed (empty table, no trigger
  to disable); column-only apply unapproved. Scheduler stopped; backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:38:50 Europe/Prague: approved qgis.KAMERY committed
  and verified, 45 rows, no trigger disabled; progress 37/66.
  Evidence: artifacts/mereni/gis_apply_qgis_kamery_20261012_approved.jsonl.
  Next qgis.KLIMATIZACE preflight passed (two rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:38:12 Europe/Prague: approved qgis.HYDRANTY committed
  and verified, ten rows, no trigger disabled; progress 36/66.
  Evidence: artifacts/mereni/gis_apply_qgis_hydranty_20261012_approved.jsonl.
  Next qgis.KAMERY preflight passed (45 rows, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:37:30 Europe/Prague: approved qgis."HRANICE PBŘ"
  committed and verified, five rows, no trigger disabled; progress 35/66.
  Evidence: artifacts/mereni/gis_apply_qgis_hranice_pbr_20261012_approved.jsonl.
  Next qgis.HYDRANTY preflight passed (ten rows, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:36:50 Europe/Prague: approved qgis."HASÍCÍ PŘÍSTROJE"
  committed and verified, 52 rows, no trigger disabled; progress 34/66.
  Evidence: artifacts/mereni/gis_apply_qgis_hasici_pristroje_20261012_approved.jsonl.
  Next qgis."HRANICE PBŘ" preflight passed (five rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:34:54 Europe/Prague: approved qgis."DVEŘE" committed
  and verified, one row, no trigger disabled; progress 33/66.
  Evidence: artifacts/mereni/gis_apply_qgis_dvere_20261012_approved.jsonl.
  Next qgis."HASÍCÍ PŘÍSTROJE" preflight passed (52 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:34:05 Europe/Prague: approved qgis.BUDOVY committed
  and verified, 31 rows, no trigger disabled; progress 32/66.
  Evidence: artifacts/mereni/gis_apply_qgis_budovy_20261012_approved.jsonl.
  Next qgis."DVEŘE" preflight passed (one row, no trigger to disable), apply
  unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:33:25 Europe/Prague: approved evidence.vodovodni_uzly
  committed and verified, 307 rows, no trigger disabled; progress 31/66.
  Evidence: artifacts/mereni/gis_apply_vodovodni_uzly_20261012_approved.jsonl.
  Next qgis.BUDOVY preflight passed (31 rows, no trigger to disable), apply
  unapproved. Existing qgis data recovery precedes retirement. Scheduler
  remains stopped; fresh verified backup retained. Earlier progress is history.

- CURRENT 2026-10-12 07:32:41 Europe/Prague: approved evidence."vodovod SČVK"
  committed and verified, 1052 rows, no trigger disabled; progress 30/66.
  Evidence: artifacts/mereni/gis_apply_vodovod_scvk_20261012_approved.jsonl.
  Next evidence.vodovodni_uzly preflight passed (307 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:28:18 Europe/Prague: approved evidence.topeni_uzly
  committed and verified, 232 rows, no trigger disabled; progress 29/66.
  Evidence: artifacts/mereni/gis_apply_topeni_uzly_20261012_approved.jsonl.
  Next evidence."vodovod SČVK" preflight passed (1052 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:27:37 Europe/Prague: approved evidence.topeni_potrubi
  committed and verified, 230 rows, no trigger disabled; progress 28/66.
  Evidence: artifacts/mereni/gis_apply_topeni_potrubi_20261012_approved.jsonl.
  Next evidence.topeni_uzly preflight passed (232 rows, no trigger to disable),
  apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:26:53 Europe/Prague: approved
  evidence."plynovod GASNET" committed and verified, 79 rows, no trigger
  disabled; progress 27/66. Evidence:
  artifacts/mereni/gis_apply_plynovod_gasnet_20261012_approved.jsonl.
  Next evidence.topeni_potrubi preflight passed (230 rows, no trigger to
  disable), apply unapproved. Scheduler stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:26:16 Europe/Prague: approved evidence.plynovod
  committed and verified, seventeen rows, no trigger disabled; progress 26/66.
  Evidence: artifacts/mereni/gis_apply_plynovod_20261012_approved.jsonl.
  Next evidence."plynovod GASNET" preflight passed (seventy-nine rows,
  no trigger to disable), apply unapproved. Scheduler stopped; backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:25:27 Europe/Prague: approved evidence."ZÁVORY"
  committed and verified, five rows, no trigger disabled; progress 25/66.
  Evidence: artifacts/mereni/gis_apply_zavory_20261012_approved.jsonl.
  Next evidence.plynovod preflight passed (seventeen rows, no trigger
  to disable), apply unapproved. Scheduler remains stopped; backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:24:39 Europe/Prague: approved
  evidence."ZDVIHACÍ PLOŠINY" committed and verified, one row, no trigger
  disabled; progress 24/66. Evidence:
  artifacts/mereni/gis_apply_zdvihaci_plosiny_20261012_approved.jsonl.
  Next evidence."ZÁVORY" preflight passed (five rows, no trigger to disable),
  apply unapproved. Scheduler remains stopped; fresh verified backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:23:40 Europe/Prague: approved evidence."VÝTAHY"
  committed and verified, two rows, no trigger disabled; progress 23/66.
  Evidence: artifacts/mereni/gis_apply_vytahy_20261012_approved.jsonl.
  Next evidence."ZDVIHACÍ PLOŠINY" preflight passed (one row, no trigger
  to disable), apply unapproved. Scheduler remains stopped; backup retained.
  Earlier geometry progress below is historical.

- CURRENT 2026-10-12 07:22:23 Europe/Prague: approved evidence.VZT committed
  and verified, one row, no trigger disabled; geometry progress 22/66.
  Evidence: artifacts/mereni/gis_apply_vzt_20261012_approved.jsonl.
  Next evidence."VÝTAHY" preflight passed (two rows, no trigger to disable),
  apply unapproved. Scheduler remains stopped; fresh verified backup retained.
  Earlier 21/66 progress below is historical.

- CURRENT 2026-10-12 07:19:56 Europe/Prague: approved fresh production backup
  verified (342444593 bytes, full decode and independent size/SHA-256 match).
  Result: artifacts/mereni/gis_backup_result_20261012_approved.jsonl.
  Scheduler remains stopped. Repeated evidence.VZT preflight passed: one row,
  no trigger to disable; 21/66 geometry tables restored, VZT apply unapproved.
  Earlier backup-pending and running-scheduler bullets below are historical.

- CURRENT 2026-10-12 07:18:03 Europe/Prague: approved scheduler-only stop
  completed via UAC, stopped=true/restarted=false; API/dashboard/Caddy retained.
  Evidence: artifacts/mereni/gis_scheduler_only_stop_20261012_051803_191.json.
  Geometry progress 21/66; fresh evidence.VZT read-only preflight and backup
  preflight passed. Fresh backup approval and per-table apply approval pending.
  The 2026-10-09 runtime state below is historical.

- CURRENT 2026-10-09 12:57:54 Europe/Prague: user paused production GIS recovery
  after 21/66 verified geometry tables and explicitly requested scheduler start.
  Scheduler-only start verified; API/dashboard/Caddy retained, HOST uninterrupted.
  Next evidence.VZT apply unapproved. New scheduler stop and fresh backup required
  before further one-table batches. Earlier preparation bullets below are history.
  Handoff: ../plans/database/GIS_RECOVERY_HANDOFF_2026-10-09.md.

- 2026-10-09 explicitly approved local preparation completed: full private backup
  helper + one-object GIS dependency helper, 21 gate/order tests, live read-only
  preflights and synthetic rollback-only index/trigger/view/ACL proof passed.
  Evidence: artifacts/mereni/gis_in_place_objects_integration_20261009_095024.json.
  User scheduler-only elevated dry-run passed at 11:22, but OS boot at 11:25
  invalidated process IDs. Repeat dry-run, then separately approve stop/backup/apply.
  Production remains running; no fresh dump or GIS writes executed.

- 2026-10-09 four-trigger disable/restore approved for filling. Geom one-table
  helper prepared; 66 live read-only preflights, 13 gate tests and synthetic
  temp-only rehearsal rollback/failure proof passed. Production remains untouched.
  Scheduler-only stop prepared; elevated dry-run pending. Fresh backup manifest
  and index/new-trigger/view restore batches still needed before downtime.

- 2026-10-09 user restored production MSSQL foreign objects; app-account reads
  and source definitions/ownership verified. Read-only in-place batch planner
  passed 66-table preflight; 63 simple tables and three tables with four
  geometry-update triggers needing review. Planner has no apply/stop capability.
  Evidence: artifacts/mereni/gis_in_place_batches_2026_10_09.json.
  Next preparation: execution helper/integration proof and scheduler-only stop.

- Controlling scope revised and save approved 2026-10-09: in-place restoration
  to PGDATABASE; HOST stays running, no gate/client termination/database swap.
  Scheduler-only stop and each operational intervention require explicit approval.
  Explain automatic DDL/DML locks before approval to migrate. No stop/restore now.
  Plan: ../plans/database/GIS_IN_PLACE_RECOVERY_PLAN_2026-10-09.md.
  Earlier stop/freeze/cutover bullets below are superseded historical preparation.

- 2026-10-09: controlled production recovery authorized; dashboard visual
  validation moved after restoration. Empty gis_recovery_final_20261009
  prepared; admin extension bootstrap pending, production writers untouched.
  Runbook: ../plans/database/GIS_PRODUCTION_RECOVERY_RUNBOOK_2026-10-09.md.
  Windows stop identity requires elevation; app role is not production DB
  owner/superuser. Full owner/ACL preservation and fresh frozen snapshot required.
- User confirmed original PGDATABASE name and Windows-boot startup policy;
  final runtime restart via full station reboot. New .env admin variables
  PGSUPUSER/PGSUPUSERPSW limited to necessary privileged operations. Admin
  login rejected password_authentication_failed (2026-10-09); ordinary
  connection valid. Bootstrap/freeze/cutover pending corrected admin access.
- Corrected admin login and final-candidate extension bootstrap completed
  2026-10-09. Ordinary account permissions verified, app relations still zero.
  Next: stop/freeze, full final dump/restore and cutover helpers; no production
  downtime, data copy, migration or rename has yet been performed.
- Stop preparation completed read-only 2026-10-09. Startup task is Ready with
  BootTrigger, scheduler idle; manual source QGIS/pgAdmin clients still open.
  Plan: ../plans/database/GIS_PRODUCTION_STOP_PLAN_2026-10-09.md; default
  dry-run stop helper requires elevated Windows identity proof, still pending.
  Private source connection-gate/revert SQL prepared, not executed; retain
  Caddy and boot task, resume application via station reboot after recovery.

- Copy preparation, admin PostGIS bootstrap, restore and verification complete;
  `../plans/database/GIS_REHEARSAL_COPY_RUNBOOK_2026-10-08.md`.
  71 evidence/qgis/revize tables match current source; target search_path fixed.
  ogr_fdw/five MSSQL sources and full rehearsal GIS migration now verified.
  Script: scripts/database/gis_rehearsal_ogr_fdw_bootstrap.sql. Production unchanged.
- Complete MSSQL admin restore SQL prepared in protected external recovery
  directory (restore_mssql_foreign_tables.sql), including extension bootstrap,
  original server options and five exact foreign-table definitions. Execution
  completed by user; app-account read proof passed for all five sources on
  2026-10-08. Sources unchanged.
- Rehearsal recovery completed 2026-10-08: 66 columns / 4620 exact EWKB
  values, 9 GiST indexes, 4 triggers, 20 views; full transaction rollback proof
  and independent post-commit verify passed. 29 map sources/GeoJSON passed.
  Result: ../plans/database/GIS_REHEARSAL_RECOVERY_RESULT_2026-10-08.md.
  Next: browser map/filter proof and reviewed fresh-state production cutover
  procedure with production ownership/ACL. Production untouched.
- 2026-10-09: user confirmed correct geometry rendering in QGIS. QGIS visual
  check complete; dashboard map/filter validation remains unconfirmed.
  Final recovery must preserve the separately repaired production sequences
  from 2026-10-08 and all subsequent writes through a fresh production copy.
- 2026-10-08: read-only PGDATABASE/PGREPAIRDB comparison complete; recovery
  proposal: `../plans/database/GIS_RECOVERY_COMPARISON_AND_PLAN_2026-10-08.md`.
  Preserve current data and six newer monitoring columns. Restore geometry,
  indexes/triggers/views and missing ogr_fdw/foreign sources in reviewed phases;
  ogr_fdw requires admin installation. No production migration performed.
- Status: read-only baseline completed 2026-10-07; remediation pending.
- Policy: DEC-177; seven application-data schemas, with PostGIS infrastructure
  treated separately. No new qgis dependencies.
- Audit/checklist: `../plans/database/PROJECT_SCHEMA_AUDIT_2026-10-07.md`.
- Open: five incoming qgis FKs, qgis in search_path, 32 table dispositions,
  dynamic map-source allowlist, missing map/spatial contracts and dashboard
  health inventory missing mssql. Coordinate with METER-REPLACEMENT-001.
- PostGIS 3.6.1 is now installed in postgis; the 2026-10-06 absence finding
  is historical. No source implementation or DB changes in this audit.
- User is restoring GIS data lost after removing public with the original
  PostGIS installation. Verify recovery before schema migration/qgis removal;
  current catalog findings describe the post-loss state.
- Recovery baseline/table inventory completed without errors:
  `../plans/database/GIS_RECOVERY_BASELINE_2026-10-07.md`. Compare backup
  against all schemas; qgis also has dropped-column slots. Geom-only recovery
  remains provisional pending original types/indexes/views/trigger review.

## METER-REPLACEMENT-001 - Stable meter identity and replacement design

- Status: dependency/database audit in progress as of 2026-10-06; no migration.
- Plan: `../plans/mereni/METER_IDENTITY_AND_REPLACEMENT_PLAN.md`.
- Audit: `../plans/mereni/METER_IDENTITY_AUDIT_2026-10-06.md`.
- Source map and read-only catalog/aggregate checks completed for configured
  MSSQL/PostgreSQL connections. Existing MSSQL `fid` is populated/unique in
  all four registries but unmapped by ORM; evaluate it as source identity.
- Open: target schema drift (`qgis` vs. ORM `evidence`), gas registry serial
  differences, historical device identity, SČVK linkage and place mapping.
- User confirmed evaluating/use of `fid`, PG evidence sources under
  `evidence`, case-by-case historical serial review and incomplete `node_id`
  as intentional transition. Schema review:
  `../plans/mereni/METER_EVIDENCE_SCHEMA_REVIEW_2026-10-06.md`.
- Next step: resolve these identity/data questions before final schema and
  backfill design; do not map all historical readings to today's device by label.
- Production DB dependency audit completed against user-designated root
  `.env`; review: `../plans/mereni/POSTGRES_EVIDENCE_DEPENDENCY_AUDIT_2026-10-06.md`.
  Migration prerequisites: resolve missing spatial/view contracts and choose
  FK/helper behavior before moving the original relation into `evidence`.

## DASH-MAP-001 - Dashboard map viewport, controls, and filtering

- Status: source implemented and locally verified; pending post-restart
  browser verification and commit.
- Scope completed on 2026-08-24:
  `Mapove podklady / Mapa` moved base-map, overlay, location, and
  visible-layer filter controls into Leaflet; added `Bez mapy`; groups
  filters per visible layer; lazy-initializes hidden overlays; supports
  compound conditional style rules through `all`/`any`; includes style/filter
  properties in GeoJSON; normalizes Leaflet filter values for boolean/string
  source data; and makes the map fill the browser viewport while preserving
  Streamlit sidebar open/collapse controls above the map.
- Follow-up completed on 2026-08-25:
  layers with configured `Sloupce zobrazene v mape` / `map_label_columns`
  now appear in a separate Leaflet control `Popisky`. The control lists only
  currently visible labeled layers and lets the user hide/show labels per
  layer without hiding the layer geometry, filters, styles, or popups. Labels
  remain visible by default after page load.
- Legend follow-up completed on 2026-08-25:
  conditional-style rules in `Mapove vrstvy` now have optional
  `Název pravidla` stored as rule `name`. `Mapove podklady / Mapa` has a
  separate Leaflet control `Legenda` that lists currently visible
  conditional-style layers, shows rule color swatches, and lets the user hide
  or show legend entries per visible layer without changing map data,
  filters, labels, popups, or layer visibility. Follow-up fixed legend color
  fidelity by rendering line swatches as lines in `style.color` and applying
  opacity only to polygon/point fill, not to the whole swatch. The top-right
  Leaflet control stack is now viewport-bounded and vertically scrollable, so
  lower controls remain reachable when multiple panels are open; the
  scrollable Leaflet corner also enables `pointer-events: auto` so the
  scrollbar is draggable/clickable. Manual map zoom now allows level 24 for
  detailed vector-layer inspection; base tiles can be upscaled to level 24
  while retaining native tile limits 19/20, and automatic `fitBounds` is
  capped at zoom 22. The `poradi` / `draw_order` field now controls stable
  overlay stacking through per-layer Leaflet panes; lower values render below
  higher values even after a layer is toggled off and back on. Map-layer
  aliases and display labels are now separate: `property_aliases` maps source
  columns to technical GeoJSON keys, while `property_labels` maps GeoJSON keys
  to human-facing filter/popup labels and unnamed legend-condition fallback
  labels through the new `Popisky vlastnosti JSON` admin field. The map page
  also explicitly merges `property_labels` from catalog metadata and feature
  payloads when building the Leaflet iframe payload, so configured popup
  labels are not erased by an empty/partial layer payload.
- Revize map follow-up completed on 2026-08-26:
  map-layer configuration now includes `map_context` with supported contexts
  `evidence`, `revize`, and `shared`. The existing evidence map and the new
  `Revize / Mapa` page use the same shared full-viewport Leaflet page shell
  while loading different layer contexts. `Sprava / Mapove vrstvy` exposes the
  context as a `Mapa` selector. The default `revize_terminy_zarizeni` layer is
  sourced from `revize.v_mapa_terminy_zarizeni`, styled by `stav_terminu`,
  and filterable by status, device type, term type, building, floor, and room.
  Map API access is also checked by map context, so direct API calls for
  `revize` layers require access to the `revize` section.
  `scripts/postgres_dashboard_map_contexts.sql` was applied on 2026-08-26.
- Revize map field follow-up completed on 2026-08-26:
  `revize.v_mapa_terminy_zarizeni` now appends `servisni_smlouva` and
  `revize_soubor` to the output. The `revize_terminy_zarizeni` layer metadata
  includes both fields in popup/map properties and labels. The DB update was
  applied through `scripts/postgres_revize_map_terms_view.sql` plus
  `scripts/postgres_revize_map_terms_revision_file_fields.sql`. Runtime
  checks loaded 230 revize-map features and confirmed both keys in the feature
  payload. `revize_soubor` is populated in current source data, while
  `revize_servisni_smlouva` is currently empty in all revision evidence
  source views.
- PDF document-link follow-up completed on 2026-08-27:
  map-layer configuration now includes `document_columns`, a JSON object
  mapping source columns to popup link labels. Configured document source
  values stay server-side; GeoJSON feature payloads expose only sanitized
  `document_links`. The map has a new authorized
  `GET /api/v1/map/documents` endpoint that resolves PDF files by
  `layer_id`, `identifier`, and `document_key` using the same HttpOnly
  session-cookie boundary as map photos. Leaflet popups render these entries
  as links opening a new browser tab. The `revize_terminy_zarizeni` layer
  uses `revize_soubor -> Zobrazit revizi` and
  `servisni_smlouva -> Zobrazit servisni smlouvu`; these columns are no
  longer ordinary popup/property values. DB verification loaded 230 revize
  features, found 91 document-linked features, confirmed zero raw document
  path properties in feature payloads, and resolved all 91 current
  `revize_soubor` values as PDF files. `servisni_smlouva` is still empty in
  current source data.
- Label-default follow-up completed on 2026-08-26:
  map-layer configuration now includes `map_labels_default_visible`, exposed
  in `Sprava / Mapove vrstvy` as `Popisek defaultne`. It controls only the
  initial visibility of configured map labels; the Leaflet `Popisky` control
  remains the runtime per-layer toggle. All checkbox controls in the map-layer
  state row now have help text. `scripts/postgres_map_layer_label_default_visibility.sql`
  was applied on 2026-08-26.
- Revize linked-filter follow-up completed on 2026-08-27:
  the shared Leaflet payload now includes `map_context`, and only in
  `map_context=revize` the `mistnosti` layer copies supported room-context
  filter selections into `revize_terminy_zarizeni`. Current effective linked
  filters are `budova` and `patro`; `mistnost_id` and `mistnost` are prepared
  but apply only if both layers expose those filter keys. The sync is one-way
  from `mistnosti` to revision terms, and it leaves independent term filters
  unchanged. The Leaflet `Filtry` control also preserves the open state of
  each layer section during panel re-rendering, so selecting `Budova` no
  longer closes the `Mistnosti` section before `Patro` can be selected.
- Pronajem map section follow-up completed on 2026-08-27:
  dashboard navigation now includes section `pronajem` / `Pronájem` between
  `Revize` and `Mapove podklady`, with one configurable page
  `pronajem_map` displayed as `Mapa - pronájem`. The page uses the shared
  full-viewport Leaflet renderer with `map_context=pronajem`. Map API,
  admin request validation, backend context validation, and `Sprava / Mapove
  vrstvy` now accept `pronajem`; non-admin access requires section
  permission `pronajem`. No pronajem-specific seed layer or database
  migration was added.
- Opticke vany rack-location follow-up completed on 2026-08-27:
  `scripts/postgres_opticke_vany_rack_location_columns.sql` was added and
  applied. `evidence."OPTICKÉ VANY"` now has `budova`, `patro`, and
  `místnost` cache columns populated from `evidence."RACKY"` through
  `OPTICKÉ VANY"."rack" -> RACKY"."označení"`. A before trigger fills the
  cache when an optical tray is inserted or its rack changes, and an after
  trigger on `RACKY` propagates later rack-location changes. Verification
  found 5 optical-tray rows, 5 matched racks, and 5 rows matching the current
  rack location values. Existing map-layer metadata for `opticke_vany` and
  `racky` already exposes these fields, so no map metadata update was needed.
- Switche rack-location follow-up completed on 2026-08-27:
  `scripts/postgres_switche_rack_location_columns.sql` was added and applied.
  `evidence."SWITCHE"` now has `budova`, `patro`, and `místnost` cache
  columns populated from `evidence."RACKY"` through
  `SWITCHE"."rack" -> RACKY"."označení"`. A before trigger fills the cache
  when a switch is inserted or its rack changes, and an after trigger on
  `RACKY` propagates later rack-location changes. Verification found 0 switch
  rows currently present and proved the insert trigger through a rollback-only
  test against an existing rack. No dashboard map layer for `SWITCHE` exists
  yet, so no map metadata update was needed.
- Evidence linked-filter follow-up completed on 2026-08-27:
  `Mapove podklady / Mapa` now uses `mistnosti` as a linked-filter source for
  all other `layer_kind=device` layers with matching supported filter keys,
  plus explicitly approved infrastructure context layers
  `vodovodni_potrubi`, `vodovodni_uzly`, and `VZT`. Current linked keys are
  `budova`, `patro`, `mistnost_id`, and room-name variants when supported.
  The sync also stores filter state for hidden target layers, so enabling a
  device or approved infrastructure layer later applies the active
  `mistnosti` building/floor/room filter immediately. Generic context layers
  such as `budovy` are not targets.
- Current pause point: the user is restarting the workstation. After restart,
  browser-test the map page with the sidebar expanded and collapsed. The
  latest CSS uses a transparent fixed zero-height Streamlit header and a
  fixed collapsed-sidebar open control. Follow-up after restart found that
  Streamlit 1.57 uses `stExpandSidebarButton` inside `stToolbar` for the
  collapsed-sidebar open arrow; the page must keep `stToolbar` transparent and
  overflow-visible rather than hiding it. The collapsed map layout now keeps
  only a `2.5rem` left gutter for this arrow and otherwise keeps left padding
  at zero. If the arrow still disappears, inspect whether the running frontend
  differs from local Streamlit 1.57 and adjust only that CSS
  selector/positioning. The expanded Leaflet layers panel now keeps its
  natural content width, and `Filtry` measures that panel and applies the
  result through `--map-filter-panel-width`; do not force the main layer panel
  wider to align the two controls.
- Verification before restart:
  `tests/test_dashboard_map_page_layout.py` returned `2 passed`; the focused
  map regression set returned `102 passed`; AST syntax passed; `git diff
  --check` had only LF/CRLF warnings. PyCharm lint reported only existing
  weak/type warnings outside the new CSS behavior. Follow-up label-toggle
  verification on 2026-08-25 returned `21 passed` for
  `tests/test_dashboard_map_shared.py`, `74 passed` for the focused map
  regression subset, `py_compile` passed for `map_shared.py`, and
  `git diff --check` returned only LF/CRLF normalization warnings. Initial
  legend-rule verification on 2026-08-25 returned `24 passed` for
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_layers_admin.py`; after the legend color fix the
  same focused test pair returned `24 passed`. After the control-stack scroll
  and pointer-events fix, `tests/test_dashboard_map_shared.py` returned
  `23 passed`. After the zoom-limit fix,
  `tests/test_dashboard_map_shared.py` returned `24 passed` and the focused
  map regression subset returned `78 passed`. After the draw-order pane fix,
  `tests/test_dashboard_map_shared.py` returned `25 passed` and the focused
  map regression subset returned `79 passed`. After the property-label fix,
  targeted map-layer tests returned `46 passed`, the focused map regression
  subset returned `81 passed`, and `py_compile` passed for the touched
  dashboard/API map modules. After the property-label runtime merge fix,
  targeted map-page/renderer/admin tests returned `32 passed`, the focused
  map regression subset returned `82 passed`, and `py_compile` passed for
  `36_mapove_podklady.py` and `map_shared.py`. After the revize map context
  follow-up on 2026-08-26, targeted map/context/navigation tests returned
  `64 passed`, the focused map regression set returned `110 passed`,
  `py_compile` passed for touched dashboard/API map modules, DB verification
  loaded 230 revize map features and confirmed revize-context API access
  control, and `git diff --check` returned only LF/CRLF normalization
  warnings. After the revize map field follow-up on 2026-08-26, targeted map
  service/routes/shared/admin tests returned `63 passed`, `compileall` passed
  for `services/api/services/map_layers.py` and
  `tests/test_map_layers_service.py`, and DB verification confirmed the new
  appended view columns plus catalog/feature payload metadata. After the
  label-default follow-up on 2026-08-26, targeted map
  label/admin/service tests returned `63 passed`, the focused map regression
  set returned `111 passed`, `py_compile` passed for touched dashboard/API
  map modules, and DB verification confirmed the new column/catalog field.
  After the PDF document-link follow-up on 2026-08-27, targeted map
  service/routes/shared/admin/page tests returned `98 passed`, `compileall`
  passed for touched dashboard/API/test Python files, DB verification
  confirmed sanitized document-link feature payloads and 91 resolvable current
  revision PDFs, and `git diff --check` returned only LF/CRLF normalization
  warnings. After the Revize linked-filter follow-up on 2026-08-27,
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_page_layout.py` returned `31 passed`, and
  `compileall` passed for the touched dashboard/test Python files. After the
  Pronajem map section follow-up on 2026-08-27, targeted
  navigation/map/admin/service/route tests returned `73 passed`, and
  `compileall` passed for touched dashboard/API/test Python files. After the
  Opticke vany rack-location follow-up on 2026-08-27, PostgreSQL metadata
  verification confirmed the new columns, both synchronization triggers, and
  all 5 current rows matching rack location values. After the evidence
  linked-filter follow-up on 2026-08-27,
  `tests/test_dashboard_map_shared.py` and
  `tests/test_dashboard_map_page_layout.py` returned `32 passed`, and
  `compileall` passed for the touched dashboard/test Python files.
- Changed files are listed in the 2026-08-24 10:29 +02:00 pre-restart
  handoff in `../history/SESSION_NOTES.md`.
- Updated: 2026-08-27

## DASH-REVIZE-001 - Dashboard Revize renewal history

- Status: source implemented, locally verified, and PostgreSQL schema applied;
  pending workstation restart and browser/API runtime test.
- Scope completed on 2026-08-24:
  `Prehled / Revize` renewal now uses a dedicated admin API endpoint
  `POST /api/v1/admin/revize/{revize_id}/renew`. The backend creates a new
  revision row, writes linked-device rows for it, and marks the source row as
  replaced through `revize.revize.nahrazena_revizi_id` in one transaction.
  The revision form `Budova` options now load from
  `"evidence"."BUDOVY".budova`; edit/renew forms still append the current
  record value if it is missing from the evidence table.
  The overview defaults to current records only; historical replaced records
  are available through an explicit sidebar record-scope filter and show
  status `Nahrazené`.
- Schema prerequisite:
  `scripts/postgres_revize_replacement_link.sql` was applied on 2026-08-24.
  Follow-up schema verification confirmed
  `revize.revize.nahrazena_revizi_id`, the foreign key, the self-link check,
  and the index exist.
- Verification:
  `tests/test_dashboard_revize_shared.py`,
  `tests/test_dashboard_admin_write_api_client.py`, and
  `tests/test_api_authorization_regression.py` returned `255 passed`;
  after switching `Budova` options to `evidence.BUDOVY`,
  `tests/test_dashboard_revize_shared.py` returned `25 passed`;
  `git diff --check` returned only LF/CRLF normalization warnings.
- Not done: dashboard runtime has not yet been restarted after the schema and
  source change; no production revize row was intentionally changed.
- Updated: 2026-08-24

## OPS-002 - Independent scheduler monitoring agent

- Status: roadmap items 1, 2, 3, 4, 5, and 6 completed on 2026-08-14; item 7
  completed on 2026-08-17 as a healthy no-event reviewed pilot plus
  file-only synthetic comparison mechanics proof. Item 8 completed on
  2026-08-17 with local DB-availability and scheduler-metrics agents running
  through the shared local Scheduled Task `MonitoringLocalAgents`. Item 9
  completed on 2026-08-17 when
  `../plans/monitoring/MONITORING_ORCHESTRATOR_DESIGN.md` was reviewed and
  accepted as the read-only supervision-correlation architecture baseline.
  The approved file-only/shadow-only orchestrator scope now includes
  `monitoring_agent/orchestrator.py`,
  `monitoring_agent/orchestrator_cli.py`, and
  `monitoring_agent/orchestrator_export_cli.py`. The full three-source
  file-only pilot completed on 2026-08-18, including a follow-up rerun where
  the supplied remote audit was wrapped with `captured_at`, removing the
  artificial `source_timestamp_missing` gap. No live polling, orchestrator
  Scheduled Task, remote polling-set change, production delivery,
  remediation, process control, provider execution, or alert replacement is
  approved by item 9. Separate from item 9, a controlled automatic
  test-recipient delivery gate was later approved and activated on 2026-08-21.
  Remote
  `0.8.1-test` uses the intentional clean `monitoring-agent-state-ops002`
  baseline; env-v1 bridge, target scheduler-detail timezone restart, env-v2
  nine-endpoint proof, and continuous `MonitoringAgentTest` Scheduled Task
  restoration all passed. The latest remote-proved item-7 checkout uses
  audit-v8 and is healthy with nine observations, zero latest transport
  failures, `shadow_incidents.present=true`, and no current runtime/delivery
  failure. Local source now contains
  incident-rule version 1, bounded incident/outbox state, observation
  retention, pure report/programming-agent prompt rendering, and a
  disabled-by-default test-only Outlook delivery adapter. One separately
  approved synthetic `send-due` message was sent from the supervision station
  with sanitized success evidence. Local source also contains a pure
  draft-only interpretation contract over confirmed incidents only and a pure
  `shadow_only` comparison contract for supplied sanitized monitoring-agent
  and legacy-alert events. The 2026-08-17 source update wires deterministic
  incident evaluation into the polling loop after each completed cycle,
  persists bounded `incident_state.json`, emits sanitized `shadow_incidents`,
  and advances `--audit-state` to audit contract 8. It adds no `.env` key and
  does not enable automatic delivery, real provider execution, remediation,
  process control, or any legacy-alert replacement. Standalone Git commit
  `207fc1d38d066cdc642dc86bc0cc0b2b6c817cfc` was pulled on the supervision
  station, but remote activation exposed an env-v2
  compatibility bug: `--check-config` passed, while real client startup failed
  because `MONITORING_AGENT_EXTERNAL_WEB_URL` was not loaded for env contract
  2. Fix commit `e23f5f893d76951995a8b6df833e60aadb96a858` was pulled and
  remotely verified: foreground `--once` created `incident_state.json`, and
  the restarted `MonitoringAgentTest` task runs with audit-v8
  `shadow_incidents.present=true`. No `.env` change was required. Follow-up
  commit `3c6502c74d478a7518d3bbc37f7799951bbbaba4` adds the file-based
  shadow-pilot comparison CLI and was pulled/verified on the supervision
  station; audit-v8 stayed healthy with `shadow_incidents.present=true`.
  Standalone commit `f6583d80a77695b3f4a094337251c6835b389b59` was pushed on
  2026-08-21 with item-9 file-only orchestrator/export modules and a 25-file
  Git manifest SHA-256
  `37e2967efa4edbf5cfcfdeaa5a9bb8e073ef417fd2499ed058cf7085a8daf61b`; it was
  pulled and wrapper-verified on the supervision station on 2026-08-21.
- Dashboard overview update on 2026-09-09: `Sprava agentu` is now an
  admin-only Streamlit page backed by
  `/api/v1/admin/monitoring-agents`. It shows `external_health`,
  `database_availability`, and `scheduler_metrics` in one place with
  status, freshness, activity, evidence gaps, capabilities, and safe summary
  fields. The remote observer uses only sanitized audit-v8 file input at
  `data/monitoring_agents/remote-agent-audit.json`; before each overview the
  API automatically imports the newest valid JSON from
  `data/monitoring_agents/incoming/`. Missing canonical and incoming files are
  `unavailable`, invalid files are `error`, and stale files degrade the row.
  Automation clients can update the file through
  `/api/v1/admin/monitoring-agents/remote-audit`;
  `scripts/update_remote_monitoring_agent_audit.ps1` provides a validated
  operator write path; and `scripts/export_remote_monitoring_agent_audit.ps1`
  can be scheduled on the supervision station to run only safe
  `--audit-state` and write to the main workstation import path. The local
  workstation currently had no `data/monitoring_agents/remote-agent-audit.json`,
  so the remote row remains unavailable until a current audit JSON is supplied
  or dropped into the import directory. This adds no live remote polling,
  remote task control, `.env` read, delivery, provider execution, remediation,
  alert suppression, or legacy-alert replacement. Verification returned
  `268 passed` for focused
  agent-management/navigation/API-authorization tests, compileall passed, and
  PowerShell helper parsing passed; the update helper smoke test passed
  against an existing sanitized audit artifact.
- Runtime proof on 2026-09-09: the supervision station registered
  `MonitoringAgentAuditExport`; `Get-ScheduledTaskInfo` reported
  `LastRunTime=09.09.2026 10:59:44`, `LastTaskResult=0`, and
  `NextRunTime=09.09.2026 11:04:44`. The exported audit arrived in the main
  workstation import path with `LastWriteTimeUtc=2026-09-09 08:59:45` and was
  auto-imported to the canonical dashboard file at
  `LastWriteTimeUtc=2026-09-09 09:00:12`. The dashboard projection had
  `state_source_connected=true`, `state_age_seconds=27.036729`,
  `complete_cycle_count=1111`, `active_state_count=0`, and
  `outbox_pending_count=0`. The remote row remained `degraded` because the
  audit itself reported `latest_heartbeat_status="degraded"` and
  `latest_transport_failure_count=1`.
- Test alert email format update on 2026-09-09:
  `monitoring_agent/delivery.py` now uses clear subject labels
  `ALERT OPENED`, `ALERT REOPENED`, and `ALERT RECOVERED`, while preserving a
  readable truncated subject. `monitoring_agent/runtime_delivery.py` now
  renders a structured plain-text operator report with summary, current
  incident facts, outbox counts, and the existing safety boundary. This is a
  presentation-only change to controlled test delivery; no production
  recipients, provider execution, remediation, process control, alert
  suppression, or legacy-alert replacement is added. Verification returned
  `15 passed` for focused delivery/runtime-delivery tests and `131 passed`
  for the broader monitoring-agent delivery/state/incidents/reporting matrix.
  Standalone commit `694e1bc4b636ee6b41d2df0c0fa2c5ecb806324a` was pushed to
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git`; the
  supervision station can pull this commit before restarting/verifying
  `MonitoringAgentTest`.
- Operator clarity update on 2026-09-09: `Sprava agentu` now displays a plain
  status explanation, a recommended operator step, and Czech metric labels with
  short meanings. Runtime test alert emails now include `Co se stalo`,
  `Co je potreba opravit`, and `Proc agent poslal alert`, derived from sanitized
  incident state only. Verification returned `282 passed` for the relevant
  dashboard/API and monitoring-agent matrix. Standalone commit
  `d29a30de9f292140f63c3de8be926fa3f74bee11` was pushed for remote-station
  pull/restart verification.
- Priority: normal
- Plan: `../plans/monitoring/SCHEDULER_MONITORING_AGENT_PLAN.md`
- Runtime design:
  `../plans/monitoring/SCHEDULER_MONITORING_AGENT_REMOTE_RUNTIME_DESIGN.md`
- Reporting handoff:
  `../plans/monitoring/MONITORING_AGENT_REPORTING_LAYER_HANDOFF.md`
- Implementation roadmap/checklist:
  `../plans/monitoring/MONITORING_AGENT_IMPLEMENTATION_ROADMAP.md`
- Orchestrator accepted design:
  `../plans/monitoring/MONITORING_ORCHESTRATOR_DESIGN.md`
- Historical 2026-08-17 handoff for item 7: the then-current remote-proved
  checkout was `3c6502c74d478a7518d3bbc37f7799951bbbaba4`;
  `MonitoringAgentTest` was `Running`, latest audit-v8 heartbeat was
  `healthy`, and `shadow_incidents.present=true` with `mode="shadow_only"` and
  `delivery_enabled=false`. The retained `unclean_restart_count=2`,
  `start_while_prior_run_open_count=2`, `abandoned_unclosed_run_count=1`, and
  `cycle_sequence_valid=false` are planned activation artifacts from stopping
  the old long-running process and using foreground `--once`, not current
  runtime/delivery failures. Item 7 is closed for test-stage shadow
  comparison evidence, but do not enable automatic delivery, production
  recipients, real interpretation provider execution, remediation, process
  control, or legacy-alert replacement without separate approval.
- Earlier 2026-08-21 checkout proof: `f6583d80a77695b3f4a094337251c6835b389b59`
  is pulled and wrapper/config-verified on the supervision station. A
  180-second follow-up runtime sample showed `MonitoringAgentTest`
  `State=Running`, audit-v8 latest heartbeat `healthy`, nine latest
  observations, zero latest transport failures, valid endpoint/retry
  contracts, no in-progress or incomplete observations, and no current
  concurrent-start, run-reentry, overlap, or process-run-transition evidence.
  Retained lifecycle artifacts are now `unclean_restart_count=3`,
  `start_while_prior_run_open_count=3`, and
  `abandoned_unclosed_run_count=2`. Shadow incidents are still
  `mode="shadow_only"` with `delivery_enabled=false`; the sample reported
  `active_state_count=1`, `resolved_state_count=2`, and
  `outbox_pending_count=11`, which are follow-up analysis inputs rather than
  delivery authorization.
- Follow-up 2026-08-21 analysis confirmed the active state is
  `endpoint:system_scheduler`, opened at
  `2026-08-20T00:17:37.512339+02:00`, with
  `last_reason="endpoint_payload_status:degraded"`. The user identified the
  operational source as the last two days' midnight `daily_job` failure in
  `SOFTLINK_save_to_database_all`. The outbox has only one pending `opened`
  item for `endpoint:system_scheduler`; the rest of the 11 pending intents are
  older `system_runtime` and `target_wide_outage` transitions. Commit
  `601a50587c73627835d4860b2212a82a92670f12` was pushed to the standalone
  repository on 2026-08-21 to collapse redundant unchanged `updated`
  transition records, document the steady-state `300/30` poll profile, and
  regenerate the 25-file Git manifest with SHA-256
  `07e08ccd56275a30e0169b863c60aee07241ba2f1c7126fb19989382c2c1a349`.
  The supervision station pulled and verified this commit on 2026-08-21:
  config remained valid with endpoint count 9 / env contract 2 / test mode,
  the restarted runtime reported latest heartbeat `healthy`, zero latest
  transport failures, and a new 310.977-second interval inside the
  332-second configured maximum. The transition-compaction check showed no
  new repeated unchanged `endpoint:system_scheduler` `updated` records after
  the restarted 300-second runtime began.
- 2026-08-21 follow-up on the operational source found the SOFTLINK failure
  in `SOFTLINK_data_z_dotazu.py`: Playwright timed out after 30 seconds
  waiting for visible `text=Odhlásit` after login submission on both
  2026-08-20 and 2026-08-21. The user confirmed changed SOFTLINK credentials.
  Local scheduler source now pauses `SOFTLINK_save_to_database_all` and
  `elektromery_softlink_monitoring_import` from scheduled/manual scheduler
  execution; `daily_job` currently runs only `meteo_sync`. The new
  independent-step runner for `daily_job` continues after a failed independent
  step and raises one aggregate error afterward. Return gate: port
  `SOFTLINK_data_z_dotazu.py` to the saved-session/API-validation pattern in
  `SOFTLINK_data_zarizeni.py`, verify login, then re-add the paused scheduler
  steps. Verification: `tests/test_scheduler.py` returned `58 passed`;
  py_compile passed for touched files; `git diff --check` had only line-ending
  normalization warnings.
- 2026-08-28 follow-up restored the SOFTLINK path. Both
  `SOFTLINK_data_z_dotazu.py` and `SOFTLINK_data_zarizeni.py` now use the
  `cem_lds_auth.access_token` bearer token from Playwright storage state and
  Playwright request context API calls instead of browser `fetch`. Real
  verification returned 213 measurement items, completed
  `SOFTLINK_save_to_database_all()`, returned 96 device items, and reported 0
  new SOFTLINK devices. `daily_job` again includes
  `SOFTLINK_save_to_database_all`; `weekly_job` continues to include
  `send_weekly_new_elektromery_report`. `elektromery_softlink_monitoring_import`
  remains outside the manual registry pending separate review.
- Pre-restart handoff for 2026-08-21 is recorded in
  `../history/SESSION_NOTES.md`. After the local workstation restart,
  the later remote-agent checkpoint supersedes it. Current remote
  supervision-station checkout is
  `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`; verify
  `MonitoringAgentTest` only with safe concurrent commands (`--check-config`,
  `--audit-state`) while it is running. The remote agent remains
  `shadow_only`, but controlled automatic test delivery is enabled through
  `DELIVERY_AUTOMATION_ENABLED=true`. If `endpoint:system_scheduler` remains
  active, first correlate retained scheduler metrics from the old SOFTLINK
  `daily_job` failure before treating it as new remote-agent evidence.
- Current 2026-08-21 automatic test-delivery checkpoint:
  standalone commit `b6f4e047d59d14d0e34ac61c1a4e270b386f6ae9`
  (`Add automatic test delivery gate`) adds
  `monitoring_agent/runtime_delivery.py`, an explicit
  `DELIVERY_AUTOMATION_ENABLED` gate, and runtime wiring after completed
  observation cycles. It sends at most one due pending outbox item per cycle
  to `DELIVERY_TEST_RECIPIENT` only, using existing Outlook test credentials
  and sanitized deterministic report text. Local verification passed with 19
  delivery/shadow tests, 89 main monitoring-agent tests, compileall,
  standalone env-v2 `--check-config`, and fake-transport smoke. The
  supervision station pulled the commit, enabled the local gate, restarted
  `MonitoringAgentTest`, and audit-v8 reported task `Running`, latest
  heartbeat `healthy`, nine latest observations, zero latest transport
  failures, `delivery_enabled=true`, `outbox_pending_count=0`,
  `outbox_sent_count=1`, `outbox_dead_letter_count=14`, one active
  `endpoint:system_scheduler` state, and update time
  `2026-08-21T11:08:28.897356+00:00`. No immediate automatic email is
  expected while pending remains zero; a future recovery of the active
  scheduler incident may automatically send one recovery message to the
  configured test recipient. Production recipients, provider execution,
  remediation, process control, alert suppression, and legacy-alert
  replacement remain unauthorized.
- Item 8 first local-agent proof: `local_monitoring_agents/database_availability.py`
  reads the local scheduler database-availability SQLite store read-only,
  writes bounded sanitized agent-owned state under the ignored
  `.local-monitoring-agent-state/` directory with its own writer lock, and
  exposes only safe aggregates through
  `/api/v1/monitoring/health/local-agents/database-availability`. The
  one-shot runner is `scripts/run_database_availability_local_agent.py`.
  Local proof on 2026-08-17 returned sanitized `status="ok"`,
  `service_count=2`, `pending_event_count=0`,
  `unavailable_service_count=0`, and `stale_service_count=0`. Tests:
  `tests/test_database_availability_local_agent.py` and
  `tests/test_monitoring_facade.py` returned `19 passed`; compileall passed.
  No `.env` key, delivery, provider execution, scheduler/application mutation,
  process control, remediation, raw reason/service-label/path exposure, or
  alert replacement was added.
- Item 8 second local-agent proof:
  `local_monitoring_agents/scheduler_metrics.py` reads local
  `core/scheduler/logs/scheduler_metrics.json` read-only, interprets naive
  scheduler timestamps as Europe/Prague local time, normalizes raw job
  `last_status` values into bounded classes, writes sanitized agent-owned
  state, and exposes only safe aggregates through
  `/api/v1/monitoring/health/local-agents/scheduler-metrics`. The one-shot
  runner is `scripts/run_scheduler_metrics_local_agent.py`. Real local proof
  on 2026-08-17 returned `status="degraded"`, `scheduler_running=true`,
  `job_count=51`, `success_count_24h=2594`, `failure_count_24h=0`,
  `error_job_count=2`, and `degraded_job_count=0`; this is fail-visible
  evidence of historical last-error job states without 24h failures. The
  DB-availability task helper
  `scripts/register_database_availability_local_agent_task.ps1` was added as
  an explicit operator-run registrar only; the helper itself does not start,
  stop, or unregister tasks. Targeted local-agent/facade/shadow tests returned
  `40 passed`; compileall passed. No labels, descriptions, raw skipped
  reasons, logs, paths, `.env`, delivery, provider execution,
  scheduler/application mutation, process control, remediation, or alert
  replacement was added.
- Item 8 first local Scheduled Task proof: on 2026-08-17
  `MonitoringDatabaseAvailabilityLocalAgent` was registered locally with the
  project `.venv` Python, project-root working directory, current-user limited
  principal, `IgnoreNew`, `StartWhenAvailable`, five-minute repetition, and a
  two-minute execution limit. A manual run returned `LastTaskResult=0`; the
  first automatic trigger ran at `2026-08-17 13:23:21 +02:00` with
  `LastTaskResult=0`, `NumberOfMissedRuns=0`, and next run
  `2026-08-17 13:28:21 +02:00`. The facade aggregate after the scheduled run
  remained `status="ok"`, `service_count=2`, `pending_event_count=0`,
  `unavailable_service_count=0`, and `stale_service_count=0`. No remote
  polling set or `.env` change was made.
- Item 8 shared-runner direction: the preferred runtime is now a shared local
  runner, not one Scheduled Task per local agent.
  `scripts/run_local_monitoring_agents.py` runs approved local agents in
  deterministic order while each agent retains its own state and writer lock.
  `scripts/register_local_monitoring_agents_task.ps1` is the preferred
  registrar for that shared runner; it parsed successfully. Manual
  shared-runner proof against real local sources returned overall
  `status="degraded"` with DB availability `status="ok"` and scheduler
  metrics `status="degraded"`, `scheduler_running=true`, `job_count=51`,
  `success_count_24h=2594`, `failure_count_24h=0`, `error_job_count=2`, and
  `degraded_job_count=0`. Verification returned `43 passed`, shared registrar
  parse OK, and compileall passed.
- Item 8 shared Scheduled Task migration completed on 2026-08-17.
  `MonitoringDatabaseAvailabilityLocalAgent` was retired and verified absent.
  `MonitoringLocalAgents` is the active local monitoring task. It uses project
  `.venv` Python, project-root working directory, current-user limited
  principal, `IgnoreNew`, `StartWhenAvailable`, five-minute repetition, and a
  three-minute execution limit. Manual run proof completed at
  `2026-08-17 13:41:50 +02:00` with `LastTaskResult=0`; first automatic
  trigger proof completed at `2026-08-17 13:42:32 +02:00` with
  `LastTaskResult=0`, `NumberOfMissedRuns=0`, and next run
  `2026-08-17 13:47:32 +02:00`. Sanitized facade projections after the
  automatic trigger had no evidence gaps: DB availability `status="ok"`,
  `service_count=2`, `pending_event_count=0`, `unavailable_service_count=0`,
  `stale_service_count=0`; scheduler metrics `status="degraded"`,
  `scheduler_running=true`, `job_count=51`, `success_count_24h=2594`,
  `failure_count_24h=0`, `error_job_count=2`, and `degraded_job_count=0`.
  Roadmap item 8 is complete; the next monitoring roadmap step is item 9,
  orchestrator design from observed shared needs. No remote polling set or
  `.env` change was made.
- Item 9 design was prepared and accepted on 2026-08-17 in
  `../plans/monitoring/MONITORING_ORCHESTRATOR_DESIGN.md`. It uses three
  verified agent surfaces as evidence: remote external monitoring,
  DB-availability local agent, and scheduler-metrics local agent. The draft
  inventories the actually shared needs: stable agent identity, bounded
  status vocabulary, freshness/staleness, evidence gaps, safe aggregate
  projections, single-writer/lifecycle proof, incident/report references, and
  shadow comparison workflow. The proposed orchestrator is located on the
  supervision workstation and v1 is limited to read-only correlation over
  center-owned audit summaries, file-only sanitized snapshots, and later
  separately approved GET-only facade reads. Roadmap item 9 is complete. The
  next approved implementation scope is file-only/shadow-only orchestrator CLI
  over sanitized sample snapshots. No runtime orchestrator, live polling,
  scheduling, remote polling-set change, `.env` change, delivery, provider
  execution, process control, remediation, or alert replacement was added.
- Item 9 file-only CLI source was implemented locally on 2026-08-17.
  `monitoring_agent/orchestrator.py` defines the static registry,
  normalized snapshots, bounded correlation findings, freshness/status
  handling, sanitized payload digesting, duplicate-key fail-closed behavior,
  `.env` source rejection, and v1 correlation rules.
  `monitoring_agent/orchestrator_cli.py` provides
  `python -m monitoring_agent.orchestrator_cli run` over supplied sanitized
  files only. Supported payload kinds are `agent_snapshot_v1`,
  `local_agent_facade_v1`, and `remote_agent_audit_v8`. Source verification
  returned `8 passed` for `tests/test_monitoring_agent_orchestrator.py` and
  `49 passed` for the focused orchestrator/shadow/local-agent/facade set.
  This source was later extended by the 2026-08-18 remote-audit timestamp
  wrapper; no live polling, scheduling, remote `.env` or polling-set change,
  delivery, provider execution, process control, remediation, or alert
  replacement was added.
- Item 9 remote-audit timestamp wrapper was added locally on 2026-08-18.
  `monitoring_agent/orchestrator_export_cli.py` provides
  `python -m monitoring_agent.orchestrator_export_cli wrap-remote-audit` for
  file-only wrapping of supplied sanitized remote `--audit-state` JSON with
  `captured_at`. It accepts file or stdin input, rejects `.env` paths and
  non-`agent_state_audit` payloads, and writes only a copied wrapped JSON
  output. The orchestrator remote-audit parser now uses `captured_at` before
  falling back to `checked_at` or `generated_at`. No live polling, scheduling,
  remote `.env` or polling-set change, delivery, provider execution, process
  control, remediation, or alert replacement was added.
- Item 9 local-only file preflight ran on 2026-08-18. The shared local runner
  refreshed local sanitized state and returned DB availability `status="ok"`
  plus scheduler metrics `status="degraded"`, `failure_count_24h=0`,
  `error_job_count=2`, and `job_count=51`.
  `scripts/export_monitoring_orchestrator_local_inputs.py` exported local
  facade aggregate snapshots to
  `artifacts/monitoring/orchestrator/2026-08-18-file-only-pilot/`, and
  `python -m monitoring_agent.orchestrator_cli run` over the local-only
  registry wrote `orchestrator-local-preflight.json` and
  `orchestrator-local-preflight.md`. The result was `status="degraded"` with
  two fresh sources, no evidence gaps, and correlation
  `scheduler_historical_error_states_no_recent_failures`. This is not the
  full three-surface pilot; the current remote `--audit-state` JSON from the
  supervision station is still required.
- Item 9 full three-surface file-only pilot completed on 2026-08-18 after the
  supervision station supplied a sanitized audit-v8 `--audit-state` JSON. The
  orchestrator full registry consumed `external_health`,
  `database_availability`, and `scheduler_metrics` from files only and wrote
  `artifacts/monitoring/orchestrator/2026-08-18-file-only-pilot/orchestrator-full-pilot.json`
  plus `.md`. Result: three fresh sources, `external_health status="ok"` with
  evidence gaps `heartbeat_transition_history_not_persisted` and
  `source_timestamp_missing`, DB availability `status="ok"` with no evidence
  gaps, scheduler metrics `status="degraded"` with no evidence gaps,
  `failure_count_24h=0`, `error_job_count=2`, and `job_count=51`. Overall
  status was `degraded`; the only correlation was
  `scheduler_historical_error_states_no_recent_failures`. The remote audit
  latest heartbeat was healthy with nine latest observations and zero latest
  transport failures; shadow incidents remained `mode="shadow_only"` and
  `delivery_enabled=false`, with two pending outbox intents. No live polling,
  deployment, scheduling, remote `.env` or polling-set change, delivery,
  provider execution, process control, remediation, or alert replacement was
  added.
- Item 9 captured-audit rerun completed on 2026-08-18. The same supplied
  remote audit was wrapped with `captured_at` and the file-only pilot was
  rerun, writing
  `artifacts/monitoring/orchestrator/2026-08-18-file-only-pilot/orchestrator-full-pilot-captured.json`
  plus `.md`. Result: overall `status="degraded"` remained unchanged,
  `external_health status="ok"` retained only
  `heartbeat_transition_history_not_persisted`,
  `database_availability status="ok"` had no evidence gaps, and
  `scheduler_metrics status="degraded"` had no evidence gaps with correlation
  `scheduler_historical_error_states_no_recent_failures`. Verification
  returned `18 passed` for focused orchestrator/export/helper tests,
  `190 passed` for the broader monitoring-agent/local-agent set, Python
  compileall passed, and `git diff --check` passed.
- Item 9 standalone Git publication completed on 2026-08-21. The remote
  station failure `No module named monitoring_agent.orchestrator_export_cli`
  was caused by trying to run the wrapper before the new module existed in the
  standalone checkout. Commit
  `f6583d80a77695b3f4a094337251c6835b389b59` was pushed to
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` on
  `master`. It adds `monitoring_agent/orchestrator.py`,
  `monitoring_agent/orchestrator_cli.py`,
  `monitoring_agent/orchestrator_export_cli.py`, updates README, and
  regenerates the 25-file Git manifest with SHA-256
  `37e2967efa4edbf5cfcfdeaa5a9bb8e073ef417fd2499ed058cf7085a8daf61b`.
  Temporary standalone verification compiled the package, loaded wrapper
  help, wrapped a sample stdin audit with `captured_at`, and verified all
  manifest-declared hashes. The supervision station then verified the pull:
  `git rev-parse HEAD` returned
  `f6583d80a77695b3f4a094337251c6835b389b59`,
  `run_monitoring_agent.py --check-config` returned endpoint count 9, env
  contract 2, and mode `test`, and
  `monitoring_agent.orchestrator_export_cli wrap-remote-audit` wrote
  `remote-audit.json` with `event="agent_state_audit"`,
  `audit_contract_version=8`, and
  `captured_at="2026-08-21T05:21:19.603716Z"`.
- Item 9 f6583d80 runtime sample completed on 2026-08-21 after a 180-second
  wait. `MonitoringAgentTest` was `Running`; audit-v8 latest heartbeat was
  `healthy` with nine latest observations and zero latest transport failures.
  Endpoint sequence, retry contract, attempt bounds, timing budget, and
  single-writer history were valid. The current run was open as expected and
  had 9,999 observations. Historical lifecycle artifacts remained visible:
  `unclean_restart_count=3`, `start_while_prior_run_open_count=3`,
  `abandoned_unclosed_run_count=2`, and `cycle_sequence_valid=false`.
  Shadow incidents remained disabled for delivery and shadow-only, but now
  reported `active_state_count=1`, `resolved_state_count=2`, `state_count=3`,
  `outbox_pending_count=11`, and update time
  `2026-08-21T05:28:14.530041+00:00`.
- Current continuous runtime: `0.8.1-test` runs on the separate Windows 11
  supervision center through Scheduled Task `MonitoringAgentTest`. The task
  uses one `AtStartup` trigger, `SYSTEM`, the exact project-local Python 3.14
  virtual environment and working directory, `IgnoreNew`, `StartWhenAvailable`,
  and one-minute failure restarts. It contains no credential, URL, or `.env`
  value on its command line. The complete platform repository remains absent
  from the center.
- Retained 0.7 integrity and four-endpoint configuration history: the verified
  13-file ZIP SHA-256 is
  `0BA56B60FD8F5A229346D565FEA33F58F57F9239FE541F216C07E79E56D7BF20`;
  manifest SHA-256 is
  `39C06473793C92FB281D509C3468493E9562CF9CDB74F27DBEA4D249C4676ACB`.
  Archive and extracted-content verification passed with no real `.env`.
  Configuration migration retained the existing credential, state path, and
  all non-endpoint values while changing only the ordered endpoint set to
  `live`, `ready`, `system_scheduler`, and `system_runtime`.
- Facade/runtime proof: the monitored workstation was restarted through its
  supported boot-created FastAPI/Caddy boundary. The authenticated new System
  Runtime route returned HTTP 200 with the expected schema, runtime status
  `ok`, five expected listeners with none non-OK, and no temporary listener.
  One controlled 0.7 cycle produced four successes, and audit v6 validated
  retained observation-contract-2/set-1 history plus new
  observation-contract-3/set-2 history without rewriting it.
- Supervision restart proof: before reboot, 0.7 closed cleanly with eight
  starts and eight stops. After the 2026-08-06 reboot, the task started one
  logical `SYSTEM` writer. Windows exposes it as a two-process venv
  launcher/interpreter tree; this is not a second writer. The first lifecycle
  write arrived roughly 110 seconds after task launch, so postboot checks must
  require fresh state rather than task state alone.
- Last retained 0.7 aggregate before migration: audit v6 reached 1,389
  complete cycles: 1,313 healthy, 71 partial failure, and 5 unreachable.
  Transport totals were 4,430 success, 12 connection error, 50 timeout, and 68
  schema error. The latest four-observation heartbeat was degraded with two
  failures because the new target runtime schema was incompatible with the
  deployed 0.7 client. Lifecycle was nine starts, eight stops, one active run,
  zero unclean restarts, and zero abandoned runs. Historical concurrent-start
  and process-run-reentry counts remain one each from immutable pre-lock
  history and did not increment.
- Local 0.8.1 candidate: eight authenticated GET-only facade projections now
  cover liveness, readiness, system scheduler, detailed scheduler, runtime,
  database, proxy, and SmartFuelPass health. A ninth direct external-web probe
  runs without the facade bearer, follows no redirect, reads no body, and
  retains no URL or headers. Environment contract 2, observation contract 4 /
  endpoint set 3, and audit contract 7 retain exact compatibility with sets 1
  and 2. The original 0.8.0 ZIP SHA-256 was
  `29BEE64FEE267F1E74BE1AA89CA621E2930262E16C0C662580DA5D2B7EBF8EF0`;
  manifest SHA-256 is
  `282DFDDA162B4D4CB2C3CE656066D47E2B03504F1434277659E20CBCBB173ADF`.
  The original 0.8.0 bundle is superseded and must not be deployed. 0.8.1 adds
  a strict env-v1/contract-3/set-2 bridge before env-v2/contract-4/set-3 while
  preserving the existing credential, state, timing, and endpoint identity.
  Its focused matrix passed 192 tests. ZIP SHA-256 is
  `D17A88A10814D4CC645AD731B5C2B56B3B662E0662547ED9FCEA3443EF876884`;
  manifest SHA-256 is
  `18A3E477E724EEA61F3EFDCBE303BEBE4DC298A4D646D37FE643D6CD9C49CBB1`.
- Target activation proof: the supported 2026-08-06 restart recovered all
  expected services/listeners and scheduler state, activated all eight facade
  paths, and produced repeated complete HTTP-200 route sequences from the
  still-running remote 0.7 observer. The later client audit showed those HTTP
  responses did not constitute schema recovery. Runtime, database, and proxy
  safe payloads are `ok`. The SmartFuelPass application payload was later
  changed on 2026-08-10 to represent the manual Excel import path instead of
  the retired Cloudflare/browser import error.
- Superseded 0.7 remote audit finding: lifecycle remained valid with no
  unclean/abandoned run, but the latest 0.7 heartbeat was degraded and history
  added 68 schema errors because deployed 0.7 expected the former full System
  Runtime schema. Do not restore excluded server fields and do not deploy
  0.8.0.
- Remote bundle and repository status: the transferred 0.8.1 ZIP was later
  revalidated on the supervision center with the reviewed SHA-256. The
  standalone GitHub repository
  `https://github.com/mtravnicekarmex/monitoring-agent-0.8.1.git` was public
  at commit `02a90a4ae887867d20819e4b2b618d86f750c48d`; its original 0.8.1
  manifest SHA-256 matched
  `18A3E477E724EEA61F3EFDCBE303BEBE4DC298A4D646D37FE643D6CD9C49CBB1`.
  On 2026-08-14 the user switched the test iteration workflow from
  per-change ZIP bundles to direct Git pulls. Commit
  `5cfc5916d3e83cdcc1eecd34f3f2719d62ec351c` was pushed to `master` with the
  local item 2-5 candidate source. Commit
  `86ee42b058c74675976904c1e51a2f3677c5f138` was then pushed to `master` with
  item 6 draft/fallback interpretation source and regenerated manifest files.
  Commit `3e7b94e9045527a1254b10066a3a34493577f025` was then pushed to
  `master` with item 7 shadow-pilot comparison source and regenerated
  manifest files. Commit `207fc1d38d066cdc642dc86bc0cc0b2b6c817cfc` was then
  pushed to `master` with item 7 runtime shadow incident persistence, audit
  contract 8, and a 21-file Git manifest SHA-256
  `4011bb7de330b30371199123dca41aabaaddecd267293dadf990c91f57445287`. Commit
  `e23f5f893d76951995a8b6df833e60aadb96a858` was then pushed to `master` with
  the env-v2 external-web URL fix and a 21-file Git manifest SHA-256
  `b15c3d6288352c051a30e5693ea710b19b826d7c62bd6e803be0b79163e7d113`. The
  supervision station pulled and proved
  `e23f5f893d76951995a8b6df833e60aadb96a858`; `--check-config` stayed valid
  with endpoint count 9 / env contract 2 / test mode, foreground `--once`
  created `incident_state.json`, and audit-v8 after Scheduled Task restart
  retained a healthy nine-observation latest heartbeat, zero latest transport
  failures, `shadow_incidents.present=true`, and a running task. The original
  ZIP identity is historical release evidence only until a new bundle is
  explicitly built.
- Follow-up commit `3c6502c74d478a7518d3bbc37f7799951bbbaba4` was then pushed
  to `master` with `monitoring_agent/shadow_pilot_cli.py`,
  transition-record/event JSON parser helpers, README usage, and a 22-file
  Git manifest SHA-256
  `f10e0392b2e294956f522f62df270859fad7c153ba4dee6a7fbac2fbba760c11`. The
  supervision station pulled and verified it on 2026-08-17: `--check-config`
  stayed valid with env contract 2 / nine endpoints / test mode, audit-v8
  latest heartbeat was `healthy`, latest observations were nine with zero
  transport failures, current-run observation count was 315, and
  `shadow_incidents` remained present, `shadow_only`, delivery-disabled, and
  empty of active state/outbox items.
- Item 7 source preflight: `monitoring_agent/shadow_pilot.py` compares
  supplied sanitized monitoring-agent and legacy-alert detection/recovery
  events over one reviewed period. It reports matched detections,
  confirmation delay, recoveries, recovery delay, duplicate counts/rates,
  false positives, false negatives, agent/legacy-only recoveries, and blind
  spots with `mode="shadow_only"`. It does not read `.env`, inspect DBs, poll
  endpoints, call providers, send email, mutate state, control processes, or
  suppress/replace alerts. Focused shadow tests passed with 10 tests; the
  broader monitoring-agent matrix passed with 165 tests.
- Item 7 comparison CLI source: `python -m monitoring_agent.shadow_pilot_cli`
  exports comparable agent events from an explicit `incident_state.json` and
  compares them with supplied sanitized `legacy_alert` event JSON for a
  reviewed start-inclusive/end-exclusive period. It can write requested JSON
  and Markdown review outputs only; it does not read `.env`, inspect
  production DBs/mailboxes, poll endpoints, send email, claim outbox items,
  call providers, mutate state, control processes, remediate, or replace
  alerts. Focused shadow-pilot tests now pass with 13 tests; the
  `tests/test_monitoring_agent*.py` matrix passes with 159 tests.
- Local legacy DB-availability exporter:
  `scripts/export_database_availability_shadow_events.py` produces sanitized
  `legacy_alert` JSON from delivered rows in
  `core/scheduler/data/database_availability.sqlite3`. It maps delivered
  `unavailable`/`recovered` events to `alerted`/`resolved` for
  `endpoint:system_database`, omits raw `reason` text, does not read `.env`,
  does not send email, and does not mutate the SQLite store. Local inspection
  found six delivered historical DB-availability events, all outside the
  current shadow-runtime period; current scheduler logs did not show matching
  alert/error patterns. Exporter/CLI/shadow tests passed with `15 passed`.
- Remote no-event baseline comparison: on 2026-08-17 the supervision station
  ran `shadow_pilot_cli compare` for
  `2026-08-17T07:00:00+00:00 <= event < 2026-08-17T07:35:00+00:00` with
  agent events exported from `incident_state.json` and an explicitly empty
  sanitized `legacy_alert` event file. The generated report timestamp was
  `2026-08-17T07:52:10.639549+00:00`; all detection, recovery, duplicate,
  false-positive, false-negative, and blind-spot counts were zero. This is a
  healthy current-alert baseline proof.
- Remote synthetic comparison mechanics proof: on 2026-08-17 the supervision
  station ran a file-only synthetic comparison for
  `2026-08-17T08:00:00+00:00 <= event < 2026-08-17T09:00:00+00:00`. It
  proved matched detections 1, false positives 1, false negatives 1, matched
  recoveries 1, duplicate counts 0/0, blind spots 0/0/0, and both
  confirmation/recovery delay as agent later by 60 seconds. The report
  timestamp was `2026-08-17T08:07:12.386903+00:00` and retained the safety
  boundary that legacy alerts remain authoritative.
- Runtime shadow source update 2026-08-17:
  `monitoring_agent/runtime_shadow.py` applies deterministic incident
  lifecycle state after each completed polling cycle and persists bounded
  `incident_state.json` in the agent-owned state directory. The runtime
  summary is printed as `shadow_incidents` and audit contract 8 exposes only
  aggregate counts with `mode="shadow_only"` and `delivery_enabled=false`.
  The polling loop does not claim/send outbox items, call providers, mutate
  the target, control processes, remediate, or suppress/replace alerts. Local
  verification passed with `91 passed` for targeted runtime-shadow/agent
  tests and `169 passed` for the broader monitoring-agent matrix. The
  standalone Git commit is
  `207fc1d38d066cdc642dc86bc0cc0b2b6c817cfc`
  (`Wire shadow incident persistence`), manifest SHA-256
  `4011bb7de330b30371199123dca41aabaaddecd267293dadf990c91f57445287`. This
  activation attempt exposed the env-v2 external-web URL source bug described
  above. Follow-up standalone commit
  `e23f5f893d76951995a8b6df833e60aadb96a858`
  (`Load external web URL for env v2`), manifest SHA-256
  `b15c3d6288352c051a30e5693ea710b19b826d7c62bd6e803be0b79163e7d113`, was
  pulled and verified on the supervision station. Foreground `--once`
  completed one nine-observation success cycle and wrote shadow state at
  `2026-08-17T06:57:39.941598+00:00`. After `MonitoringAgentTest` restarted,
  audit-v8 showed the task `Running`, latest heartbeat `healthy`, zero latest
  transport failures, current-run observation count 27, and shadow state
  updated at `2026-08-17T07:00:53.832229+00:00`.
- Test-stage stop authorization: the user accepts a one-time planned
  observation discontinuity and hard termination if no Ctrl+C console is
  available. Preserve state and qualify any resulting abandoned/unclean 0.7
  run as migration evidence. Manual `.env` transfer is allowed without
  displaying its contents.
- Executed stop: the only two Python processes formed the expected Session-0
  launcher/interpreter tree. The elevated fail-closed stop required the old
  `.env`, exact ZIP hash, both process identities, and parent/child relation;
  afterward the exact targets and all Python processes were absent.
- Current remote 0.8.1 proof: the new clean state directory
  `monitoring-agent-state-ops002` is the intentional state baseline to carry
  across later agent versions. Env-v1 `--check-config`, `--once`, and
  `--audit-state` passed with four successes, one complete healthy cycle, and
  clean lifecycle. After the monitored workstation restart activated the
  timezone-aware `scheduler_detail` fix, env-v2 `--once` completed one
  nine-observation cycle with transport status `success`. Audit v7 reported
  endpoint set 3, valid endpoint and cycle order, latest heartbeat `healthy`,
  nine latest observations, zero latest transport failures, valid retry and
  attempt bounds, and clean lifecycle. The two retained env-v2 schema errors
  are historical pre-fix evidence and recovery is proved. After the 2026-08-10
  SmartFuelPass Excel-import change, the 2026-08-14 continuous proof showed
  `system_smartfuelpass` returning HTTP 200 / `success` on attempt 1.
- Continuous Scheduled Task restoration proof: on 2026-08-14 elevated
  registration in
  `C:\Users\tra\PycharmProjects\monitoring-agent-0.8.1-test` succeeded,
  `MonitoringAgentTest` remained `Running`, and `LastTaskResult=267009` /
  `0x41301` indicated a currently running task. After four retained
  startup/recovery degraded cycles, the latest endpoint summary showed all
  nine endpoint keys returned HTTP 200 / `success` on attempt 1. Audit v7
  showed first recovery at cycle 5, latest heartbeat `healthy`, nine latest
  observations, zero latest transport failures, valid retry/attempt bounds,
  valid endpoint/cycle order, clean open continuous lifecycle, and no new
  concurrent-start, run-reentry, unclean, abandoned, incomplete, or overlap
  evidence. Keep legacy alerts authoritative and automatic/production delivery
  disabled.
- Local item 2 proof: `monitoring_agent/incidents.py` implements incident-rule
  version 1 without persistence, outbox, external delivery, `.env` reads,
  network access, target mutation, or legacy-alert replacement. It
  distinguishes endpoint incidents, target-wide facade transport outage,
  observer/facade self-health problems, and supervision-center blind spots;
  defines confirmation and recovery thresholds, deterministic stale checks,
  recurrence cooldown, target-wide endpoint-noise suppression, and
  historical-evidence suppression. `monitoring_agent/README.md` records the
  rule table and lifecycle semantics; `DEC-128` records the
  no-persistence/no-delivery boundary. The next bundle identity must not reuse
  the already verified 0.8.1 hash/version.
- Local item 3 proof: `monitoring_agent/incident_store.py` implements bounded
  local `incident_state.json` persistence for normalized incident states,
  sanitized transition records, report references, and delivery-intent outbox
  items. Environment contract 3 adds explicit local bounds for observation
  records, incident states, transition records, outbox items, delivery
  attempts, retry backoff, and abandoned-claim timeout. The outbox has
  deterministic idempotency keys, pending/in-progress/sent/dead-letter state,
  due-claim state, retry backoff, and abandoned-claim recovery, but no sender
  adapter, recipients, credentials, message body, network access, or delivery
  authorization. `ObserverStore.retain_recent_observations()` keeps whole
  recent cycles and rewrites `observations.jsonl` atomically after each
  runtime cycle. `DEC-129` records the bounded-store contract.
- Local item 4 proof: `monitoring_agent/reporting.py` implements pure report
  and programming-agent prompt renderers over supplied normalized incident
  facts and optional incident-store snapshots. Reports separate verified
  facts, deterministic rule conclusions, historical qualifications/evidence
  gaps, and hypotheses, and always state that delivery is disabled. The prompt
  is explicitly draft-only, bounded, and does not authorize command execution,
  network contact, state mutation, process control, delivery, or legacy-alert
  replacement. Redaction covers likely secret assignments, bearer values, URL
  query/fragment content, Windows user paths, and synthetic private
  identifiers. `DEC-130` records the pure draft/report contract.
- Item 5 delivery proof: `monitoring_agent/delivery.py` implements a
  disabled-by-default test-only adapter over incident outbox items. Disabled
  mode does not claim outbox items or mutate state. Enabled mode is restricted
  to `mode="test"`, `DELIVERY_TEST_RECIPIENT`, an in-memory recipient
  allowlist derived from that same value, supplied report text by
  `report_reference`, and explicit transport object. Sanitized results exclude
  raw recipients, sender, credentials, message bodies, and transport exception
  text. The only operator SMTP backend is `send_email_outlook()` through
  `OutlookEmailTransport`; it mirrors the Office365 STARTTLS alarm-email
  pattern using `O_EMAIL` and `O_APP` for login/default sender, accepts
  `EMAIL`/`APP` only as compatibility fallback, and was verified only with
  fake SMTP. `monitoring_agent/delivery_cli.py` provides optional recipient
  hashing diagnostics, synthetic local outbox preparation, dry-run without
  claim, and confirmed `send-due`; real send requires
  `--confirm SEND_TEST_DELIVERY`, exact `report_reference`,
  `DELIVERY_TEST_RECIPIENT`, `O_EMAIL`, `O_APP`, and a sanitized report file.
  Delivery-test recipient variables use `DELIVERY_TEST_*`, not
  `MONITORING_AGENT_*`, to avoid the strict runtime schema; the polling
  runtime validates only `MONITORING_AGENT_*` keys, so these non-prefixed
  delivery keys may remain in the same local `.env`. On 2026-08-14 the
  supervision station verified Git commit
  `5cfc5916d3e83cdcc1eecd34f3f2719d62ec351c`, `hash-recipient` printed only
  the configured recipient hash, `prepare-synthetic` created one isolated
  `endpoint:system_database` outbox item/report, `dry-run` returned
  `due_count=1`, and the explicitly confirmed `send-due` returned
  `status="sent"`, `action="opened"`, `attempt_count=1`, and no error code.
  A follow-up dry-run for the same `idempotency_key` returned `due_count=0`,
  proving the synthetic item was no longer pending for re-send.
  `DEC-131` records the disabled/test-only delivery boundary; `DEC-133`
  records the controlled send proof and remaining limits.
- Local item 6 proof: `monitoring_agent/interpretation.py` implements
  interpretation contract version 1 over supplied
  `MonitoringReportSnapshot` objects. It invokes only an injected provider,
  only when `InterpretationPolicy(enabled=True, mode="draft")` is supplied,
  and only when the deterministic report snapshot contains at least one
  active confirmed incident. Candidate-only evidence, disabled policy, missing
  provider, provider exception, invalid output, or unsafe provider output all
  fall back to the deterministic report. The policy records provider/model
  names, timeout, cost ceiling, prompt/output bounds, and item-count bounds,
  but all permission-style flags for network, state mutation, process
  control, delivery, and alert suppression must remain false. The module adds
  no `.env` keys, no provider credentials, no network client, no polling-loop
  integration, and no state writes. Results include prompt hash/length and
  sanitized hypotheses/read-only checks/evidence gaps only. `DEC-134` records
  the draft/fallback interpretation boundary.
- Restrictions: no further external delivery without separate approval, no
  automatic delivery, no real interpretation provider execution without
  separate approval, no general process control, no manual jobs,
  application/database writes, or replacement of current alerts. The earlier
  exact 0.7 process-tree hard stop was a one-time authorized test-migration
  exception and is closed. Do not launch foreground continuous mode or `--once`
  while the task is running; `--check-config` and `--audit-state` remain safe
  concurrent commands.
- Open gates: credential rotation, independent observation of the supervision
  center, reporting review UI, real interpretation provider execution,
  production delivery channels, and any legacy alert replacement.
- Updated: 2026-09-09

## PLY-002 - Plynomery long high usage alert timing

- Status: source implemented and locally verified; pending whole-workstation
  restart and post-restart verification.
- Trigger contract: existing `LONG_HIGH_USAGE` remains the plynomery sustained
  high-usage event type. It opens after eight consecutive scores above the
  configured z-score threshold, but the stored event starts at the first
  qualifying score in that run.
- Alert contract: plynomery alert-rule duration is inclusive. A rule with
  `min_duration_minutes=30` matches an event whose stored duration is exactly
  30 minutes.
- Implemented source scope:
  `moduly/mereni/plynomery/plynomery_events.py`,
  `moduly/mereni/plynomery/database/outlier_review_apply.py`, and
  `moduly/mereni/plynomery/alerting/service.py`.
- Verification before restart: new and directly affected plynomery tests
  passed with `14 passed`; broader adjacent regression for plynomery,
  outlier-review, scheduler, dashboard alerting, and API authorization passed
  with `304 passed`; production Python compile passed; `git diff --check`
  passed with line-ending normalization warnings only.
- Not done: no production database row was intentionally changed, no
  historical event backfill was run, no alert email was sent, and no alert
  rule or recipient configuration was changed by this source update.
- Next after restart: verify the full runtime stack, wait for one post-boot
  plynomery quarter-hour pipeline cycle, confirm the loaded source exposes the
  corrected helper behavior, and leave historical backfill/email delivery out
  of scope unless separately approved.
- Updated: 2026-08-11
