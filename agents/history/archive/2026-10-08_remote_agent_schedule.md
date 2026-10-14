# Remote agent quarter-hour schedule

Date: 2026-10-08

## Source and verification

- Published standalone `master` commit:
  `adb2b551a78f309d9ba72cd81a89566e3ac96603`.
- Continuous polling can opt into `hh:00, :15, :30, :45`, one minute before
  the platform quarter-hour job. Startup waits for the next slot; overruns
  skip elapsed slots. The writer lock remains held during waits. Clock
  adjustments are checked every 30 seconds; UTC slots retain Prague minute
  alignment across DST.
- Existing env-v1/v2/v3 profiles remain valid. Optional
  `POLL_ALIGN_QUARTER_HOUR=true` requires interval 900 and jitter 0.
  `--once` remains immediate. Independent incident rules and test delivery
  gates are unchanged; cycle-count confirmation now takes longer in real time.
- Audit v8 includes the alignment flag and evaluates long aligned cycles
  against the next future slot. Retained historical timing evidence is not
  deleted and is evaluated using the currently selected schedule.
- Remote audit capture freshness in the dashboard changes from 15 to 20
  minutes; the summary exposes the alignment flag. API documentation updated.
- 349 monitoring-agent/runtime-delivery/dashboard/API authorization tests
  passed, followed by 25 targeted schedule/freshness tests after adding exact
  20-minute freshness boundary coverage. Manifest integrity and Python syntax
  passed for all 27 declared runtime files. Standalone checkout is clean.
- Git manifest SHA-256:
  `da8e461547984b3fcc8b28f8248674148bf4eeb7a8d07256bc502803d100a4f7`.
  This manifest explicitly uses normalized Git blob bytes (`git-blob`),
  independent of Windows checkout line endings. Original ZIP identity remains
  historical release evidence.

## Activation status

Remote activation has not been performed or verified. No direct remote access
was provided. The existing audit export task is unchanged; its read-only
exports do not execute observation cycles. Local API reload is still pending
after the prior UAC cancellation; the new dashboard threshold takes effect
after reload.

## Operator activation

Use elevated PowerShell on the supervision station, in the existing
`monitoring-agent-0.8.1` checkout. This is a planned stop/start of the existing
continuous task; preserve the real `.env`, state directory, credentials, and
existing task action/principal/settings.

1. Stop the task and verify its Python processes exited:

   ```powershell
   Stop-ScheduledTask -TaskName MonitoringAgentTest
   Start-Sleep -Seconds 5
   $remainingAgentProcesses = @(Get-CimInstance Win32_Process | Where-Object {
       $_.Name -like 'python*.exe' -and
       $_.CommandLine -like '*run_monitoring_agent.py*'
   })
   if ($remainingAgentProcesses.Count -ne 0) {
       throw 'Agent processes are still running; do not continue the update.'
   }
   ```

2. Pull and verify the exact commit:

   ```powershell
   git pull --ff-only
   if ($LASTEXITCODE -ne 0) { throw 'Git update failed.' }
   $updatedAgentCommit = git rev-parse HEAD
   if ($updatedAgentCommit -ne 'adb2b551a78f309d9ba72cd81a89566e3ac96603') {
       throw 'Unexpected agent commit; verify the update before restarting.'
   }
   ```

3. Edit only these non-secret values in the existing `.env`; do not replace it
   with `.env.example` or print its contents:

   ```dotenv
   MONITORING_AGENT_POLL_INTERVAL_SECONDS=900.0
   MONITORING_AGENT_POLL_JITTER_SECONDS=0.0
   POLL_ALIGN_QUARTER_HOUR=true
   ```

4. Validate and restart the existing task:

   ```powershell
   .\.venv\Scripts\python.exe .\run_monitoring_agent.py --check-config
   if ($LASTEXITCODE -ne 0) { throw 'Configuration validation failed.' }
   Start-ScheduledTask -TaskName MonitoringAgentTest
   Get-ScheduledTask -TaskName MonitoringAgentTest | Select-Object TaskName, State
   ```

5. After the next quarter-hour boundary and completed cycle, inspect safe
   audit projections. A startup snapshot may still contain the preceding
   process's heartbeat until the first aligned cycle finishes:

   ```powershell
   $updatedAgentAuditJson = .\.venv\Scripts\python.exe .\run_monitoring_agent.py --audit-state
   if ($LASTEXITCODE -ne 0) { throw 'State audit failed.' }
   $updatedAgentAudit = ($updatedAgentAuditJson -join "`n") | ConvertFrom-Json
   $updatedAgentAudit.configuration | Select-Object poll_interval_seconds, poll_jitter_seconds, poll_align_quarter_hour
   $updatedAgentAudit.latest_heartbeat | Select-Object status, observation_count, transport_failure_count, cycle_started_at, cycle_finished_at
   ```

Expect interval 900, jitter 0, alignment true, nine observations, and a new
cycle starting near `:00`, `:15`, `:30`, or `:45`. Endpoint failures can retain
degraded health. Finishing before the main job is not guaranteed during slow
responses. Do not run `--once` alongside the continuous task.

## Proposed documentation follow-up

Link this entry from SESSION_NOTES and add a durable decision for clock-aligned
quarter-hour agent polling. Record remote activation only after receiving
the station's new-cycle evidence. Existing user-edited baseline documents were
preserved.
