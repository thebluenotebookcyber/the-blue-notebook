# Day 06 – Process Lifecycle Monitoring and Live Validation

## Objective

Upgrade RDRS from a one-time process snapshot to polling-based process lifecycle observation. The goal was to identify newly observed and missing process instances while preserving the previous baseline when process collection is incomplete.

## 1. Reviewed the monitoring gap

The Day 05 implementation collected process metadata once at application startup. It did not compare later process states, so it could not observe process changes occurring after the initial snapshot.

I reviewed polling and event-based monitoring, including the trade-off that polling may miss a process that starts and terminates between two collection points.

## 2. Implemented ProcessTracker

Created `app/monitoring/process_tracker.py`.

The tracker builds a process map and compares successive snapshots. It reports:
- `PROCESS_STARTED` when a process identity appears in the current snapshot but not the previous one.
- `PROCESS_MISSING` when a previously observed identity is absent from the current snapshot.

The identity key is `(pid, create_time)`, which helps distinguish process instances when PIDs are reused.

The first complete snapshot establishes the baseline and does not generate lifecycle events.

## 3. Improved process collection reliability

Updated `ProcessMonitor.collect_processes()` to return a structured result containing:
- `processes`
- `skipped_count`
- `is_complete`

The collector counts handled per-process exceptions such as NoSuchProcess, AccessDenied and ZombieProcess.

Updated ProcessTracker so an incomplete snapshot is ignored and does not replace the previous baseline. This prevents a partial collection from being interpreted as evidence that omitted processes disappeared.

The completeness flag means no handled per-process exceptions were caught; it does not guarantee a perfectly atomic operating-system snapshot.

## 4. Integrated polling into the main application

Updated `src/main.py` to initialize ProcessTracker, establish the initial baseline and poll process information at a configured one-second interval.

The main loop uses `time.monotonic()` to measure elapsed time between polling checks. It logs newly observed and missing process records while keeping the existing Watchdog file monitoring, activity detection, entropy analysis and logging.

The polling interval is currently hard-coded at 1.0 second. Making it configurable can be considered in a later improvement.

## 5. Automated testing

Focused tracker test command:

```powershell
python -m pytest tests/test_process_tracker.py -v
```

**Result: 8 passed.**

Full project test command:

```powershell
python -m pytest -v
```

**Result: 28 passed.**

The full suite covered activity detection, entropy, process collection and process tracking.

## 6. Live application validation

Started the application using:

```powershell
python -m src.main
```

The first live startup collected 308 processes and shut down cleanly after approximately 22 seconds.

For the controlled process test, RDRS started with an initial snapshot of 296 processes, marked complete. During observation, it logged newly observed process instances including OpenConsole.exe, powershell.exe, chrome.exe and two python.exe instances. It also logged missing instances, including a previous Chrome PID and the two Python PIDs.

The application then stopped cleanly using Ctrl+C.

This demonstrated that the integrated polling workflow can observe process snapshot differences on the Windows test system. It does not prove that polling will capture every process, particularly short-lived processes between snapshots.

## 7. What I learned

- Polling periodically compares current and previous process snapshots.
- PID alone is not a reliable long-term process-instance identity because it can be reused.
- Creation time adds context when identifying a process instance.
- An incomplete snapshot should not overwrite a valid baseline.
- PROCESS_MISSING is an observation, not proof of termination.
- Polling can miss processes that start and exit between snapshots.
- Event-based Windows telemetry can complement polling.
- Process metadata is useful investigation context but does not establish malicious intent or attribute file changes to a process.

## Current limitations

- Short-lived processes can be missed between polls.
- The polling interval is currently hard-coded.
- Event-based Windows process telemetry is not integrated.
- Process lifecycle events are logged but not persisted to a database.
- The completeness indicator does not guarantee an atomic snapshot.
- Process metadata is not correlated with individual file modifications.

## Day 06 outcome

RDRS now performs polling-based process lifecycle observation using psutil and ProcessTracker. The complete automated test suite passed with **28 tests**, and a controlled live run produced process-start and process-missing log entries.

**The Blue Notebook**

Learn → Understand → Practice → Document → Share.
